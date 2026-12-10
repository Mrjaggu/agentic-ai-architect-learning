"""Milestone 1 / 5 exercise — a hand-written routing prompt versus a programmatically optimised one,
scored on the same held-out messages (evals/routing.jsonl: 28 train, 28 held-out).

    python experiments/prompt_vs_dspy.py            # offline: hand-written rules vs a router learned from train
    pip install -r requirements-extras.txt          # then, with an OpenAI-compatible endpoint:
    BANKAGENT_LLM_BASE_URL=... BANKAGENT_LLM_MODEL=... BANKAGENT_LLM_API_KEY=... \
        python experiments/prompt_vs_dspy.py --dspy

The question is the same in both modes: does optimising against labelled examples beat the prompt
you wrote by hand — on messages it never saw? Offline mode demonstrates the method with a tiny
learned classifier; it is not DSPy. The --dspy mode runs DSPy's BootstrapFewShot for real.
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bankagent.model import ROUTING_PROMPT, keyword_route  # noqa: E402

INTENTS = ["emi_due", "raise_dispute", "card_replacement", "policy_question", "unsupported", "clarify"]


def load():
    rows = [json.loads(l) for l in (ROOT / "evals" / "routing.jsonl").read_text().splitlines()]
    return [r for r in rows if r["split"] == "train"], [r for r in rows if r["split"] == "heldout"]


def words(t):
    return re.findall(r"[a-z]+", t.lower())


class LearnedRouter:
    """Multinomial naive Bayes over words and word pairs, fitted on the train split only."""

    def fit(self, rows):
        self.counts, self.totals, self.prior, self.vocab = defaultdict(Counter), Counter(), Counter(), set()
        for r in rows:
            feats = self.feats(r["message"])
            self.counts[r["intent"]].update(feats)
            self.totals[r["intent"]] += len(feats)
            self.prior[r["intent"]] += 1
            self.vocab.update(feats)
        return self

    @staticmethod
    def feats(t):
        w = words(t)
        return w + [a + "_" + b for a, b in zip(w, w[1:])]

    def predict(self, message):
        best, best_s = None, -1e9
        n = sum(self.prior.values())
        for intent in self.prior:
            s = math.log(self.prior[intent] / n)
            for f in self.feats(message):
                s += math.log((self.counts[intent][f] + 1) / (self.totals[intent] + len(self.vocab)))
            if s > best_s:
                best, best_s = intent, s
        return best


def accuracy(predict, rows):
    wrong = [(r["message"], r["intent"], predict(r["message"])) for r in rows if predict(r["message"]) != r["intent"]]
    return 1 - len(wrong) / len(rows), wrong


def offline():
    train, held = load()
    first = lambda version: (lambda m: keyword_route(m, version).intents[0])
    learned = LearnedRouter().fit(train)
    print(f"held-out messages: {len(held)} (the learned router saw only the {len(train)} train messages)\n")
    for name, fn in [("hand-written rules v1", first("keywords-v1")),
                     ("hand-written rules v2 (after error analysis)", first("keywords-v2")),
                     ("learned from train split", learned.predict)]:
        acc, wrong = accuracy(fn, held)
        print(f"  {name:<46} {acc:.0%}")
        for m, exp, got in wrong[:4]:
            print(f"      miss: {m!r:<46} expected {exp:<17} got {got}")
    print("\nThe offline 'optimiser' is a demonstration of the method, not DSPy. Run --dspy with an LLM endpoint\n"
          "to compare a hand-written prompt with DSPy's BootstrapFewShot on the same held-out set.")


def run_dspy(lm=None):
    import dspy
    from typing import Literal
    from dspy.teleprompt import BootstrapFewShot

    if lm is None:
        lm = dspy.LM(model="openai/" + os.environ["BANKAGENT_LLM_MODEL"], api_base=os.environ["BANKAGENT_LLM_BASE_URL"],
                     api_key=os.environ.get("BANKAGENT_LLM_API_KEY", ""), temperature=0)
    dspy.configure(lm=lm)

    class RouteMessage(dspy.Signature):
        __doc__ = ROUTING_PROMPT.split("Return JSON only")[0] + "Choose the single best intent."
        message: str = dspy.InputField()
        intent: Literal["emi_due", "raise_dispute", "card_replacement", "policy_question", "unsupported", "clarify"] = dspy.OutputField()

    train, held = load()
    to_ex = lambda rows: [dspy.Example(message=r["message"], intent=r["intent"]).with_inputs("message") for r in rows]
    trainset, heldset = to_ex(train), to_ex(held)
    metric = lambda ex, pred, trace=None: ex.intent == pred.intent
    hand = dspy.Predict(RouteMessage)
    optimised = BootstrapFewShot(metric=metric, max_bootstrapped_demos=4, max_labeled_demos=8).compile(
        dspy.Predict(RouteMessage), trainset=trainset)
    for name, prog in [("hand-written prompt (dspy.Predict)", hand), ("BootstrapFewShot-optimised", optimised)]:
        correct = sum(metric(ex, prog(message=ex.message)) for ex in heldset)
        print(f"  {name:<40} {correct / len(heldset):.0%} on {len(heldset)} held-out messages")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dspy", action="store_true", help="run DSPy against BANKAGENT_LLM_* (optional extra)")
    a = ap.parse_args()
    run_dspy() if a.dspy else offline()
