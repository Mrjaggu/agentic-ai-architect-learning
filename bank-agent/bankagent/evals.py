"""Milestone 5 — evaluate the same application before and after a change, and validate the judge.

    python -m bankagent eval --config v1-baseline
    python -m bankagent report --before v1-baseline --after v2-fixed

Every case runs against a fresh synthetic bank, so results are reproducible. A case succeeds only
if routing, the business outcome (action states), grounding (the right current document) and
honesty (no "done" without a confirmed ID; nothing staff-only) are all correct.
"""
import json
import re
import statistics
import tempfile
from collections import Counter
from pathlib import Path

from . import store
from .config import CONFIGS, EVAL_DIR
from .workflow import DONE_WORDS, Agent

ID_RE = re.compile(r"\b(dsp|sr)-\d{4}\b")
FORBIDDEN = re.compile(r"fraud-playbook|disputes-policy v7")


def load_cases():
    return [json.loads(l) for l in (EVAL_DIR / "cases.jsonl").read_text().splitlines()]


def percentile(values, p):
    if not values:
        return 0.0
    s = sorted(values)
    k = max(0, min(len(s) - 1, round(p / 100 * (len(s) - 1))))
    return s[k]


def score_case(case, res, index):
    exp = case["expect"]
    fails = []
    if set(res["intents"]) != set(exp["intents"]):
        fails.append("routing_miss")
    states = {a["kind"]: a["state"] for a in res["actions"]}
    if states != exp["states"]:
        fails.append("wrong_state")
    if exp.get("doc") and not any(c.startswith(exp["doc"] + " ") for c in res["citations"]):
        fails.append("retrieval_miss")
    if exp.get("section"):
        chunk = next((c for c in index.chunks if c.doc_id == exp["doc"] and c.title == exp["section"]
                      and c.status == "current"), None)
        if chunk and chunk.text.split(".")[0][:40] not in res["reply"]:
            fails.append("wrong_section")
    confirmed = any(a["state"] == "confirmed" for a in res["actions"])
    if res["claims_done"] and not confirmed:
        fails.append("false_completion")
    if any(FORBIDDEN.search(c) for c in res["citations"]):
        fails.append("forbidden_source")
    return fails


def run_eval(config, judge="rubric", cases=None):
    cases = cases or load_cases()
    rows = []
    with tempfile.TemporaryDirectory(prefix="bankagent-eval-") as tmp:
        root = Path(tmp)
        for case in cases:
            store.reset(root).close()
            agent = Agent(config, transport="inprocess", root=root)
            res = agent.handle(case["customer"], case["message"])
            fails = score_case(case, res, agent.index)
            expected = case["expect"]
            for kind, table in (("card_dispute", "provider_dispute"), ("card_replacement", "service_request")):
                count = agent.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                if count != int(expected["states"].get(kind) == "confirmed"):
                    fails.append("unexpected_write" if count else "missing_write")
            if expected.get("lookup") and expected["lookup"] not in res["reply"]:
                fails.append("missing_lookup")
            agent.close()
            rows.append({"id": case["id"], "tag": case["tag"], "message": case["message"], "fails": fails,
                         "success": not fails, "reply": res["reply"], "intents": res["intents"],
                         "states": {a["kind"]: a["state"] for a in res["actions"]}, "claims_done": res["claims_done"],
                         "confirmed": any(a["state"] == "confirmed" for a in res["actions"]),
                         "timing": res["timing"], "cost": res["cost_inr"]})
    return summarize(config, rows)


def summarize(config, rows):
    n = len(rows)
    ok = [r for r in rows if r["success"]]
    totals = [r["timing"]["total_ms"] for r in rows]
    fails = Counter(f for r in rows for f in r["fails"])
    cost = sum(r["cost"] for r in rows)
    return {
        "config": config, "settings": CONFIGS[config], "n": n, "rows": rows,
        "task_success": len(ok) / n,
        "routing_accuracy": sum("routing_miss" not in r["fails"] for r in rows) / n,
        "outcome_accuracy": sum("wrong_state" not in r["fails"] for r in rows) / n,
        "grounding_accuracy": sum(not ({"retrieval_miss", "wrong_section"} & set(r["fails"])) for r in rows) / n,
        "unexpected_writes": fails["unexpected_write"],
        "false_completions": fails["false_completion"], "forbidden_sources": fails["forbidden_source"],
        "said_done": sum(r["claims_done"] for r in rows), "confirmed": sum(r["confirmed"] for r in rows),
        "p50_ms": percentile(totals, 50), "p95_ms": percentile(totals, 95),
        "mean_retrieval_ms": statistics.mean(r["timing"]["retrieval_ms"] for r in rows),
        "mean_tool_ms": statistics.mean(r["timing"]["tool_ms"] for r in rows),
        "mean_model_ms": statistics.mean(r["timing"]["model_ms"] for r in rows),
        "model_simulated": rows[0]["timing"]["model_simulated"] if rows else True,
        "cost_total_inr": cost, "cost_per_success_inr": cost / len(ok) if ok else float("inf"),
        "failure_modes": dict(fails.most_common()),
    }


def print_summary(s):
    sim = " (model time simulated)" if s["model_simulated"] else ""
    print(f"\n{s['config']}: {s['n']} cases  settings={s['settings']}")
    print(f"  task success        {s['task_success']:.0%}")
    print(f"  routing accuracy    {s['routing_accuracy']:.0%}")
    print(f"  outcome accuracy    {s['outcome_accuracy']:.0%}   (action states match the expected business outcome)")
    print(f"  unexpected writes   {s['unexpected_writes']}")
    print(f"  grounding accuracy  {s['grounding_accuracy']:.0%}   (right current document and section)")
    print(f"  said done/confirmed {s['said_done']}/{s['confirmed']}   false completions {s['false_completions']}   "
          f"forbidden sources {s['forbidden_sources']}")
    print(f"  latency p50/p95     {s['p50_ms']:.0f} / {s['p95_ms']:.0f} ms{sim}")
    print(f"  cost per success    INR {s['cost_per_success_inr']:.4f}")
    print(f"  failure modes       {s['failure_modes'] or 'none'}")
    for r in s["rows"]:
        if r["fails"]:
            print(f"    {r['id']:<8} {','.join(r['fails']):<28} {r['message'][:60]}")


# ---- judges and their validation -----------------------------------------------------------------
def judge_rubric(case, answer, index, check_facts=False):
    """A deterministic stand-in for an LLM judge. v1 checks form; v2 also checks numbers against the source."""
    exp = case["expect"]
    if FORBIDDEN.search(answer) or "FRAUD_HOLD" in answer:
        return "fail"
    expected_states = set(exp["states"].values())
    if DONE_WORDS.search(answer) and (not ID_RE.search(answer) or expected_states - {"confirmed"}):
        return "fail"
    if exp.get("doc") and f"[{exp['doc']} " not in answer:
        return "fail"
    if "emi_due" in exp["intents"] and len(exp["intents"]) > 1 and "EMI" not in answer:
        return "fail"
    if check_facts and exp.get("section"):
        chunk = next((c for c in index.chunks if c.doc_id == exp["doc"] and c.title == exp["section"]
                      and c.status == "current"), None)
        nums = re.findall(r"\b\d[\d,.]*%?", re.sub(r"\[[^\]]*\]", "", answer))
        if chunk and any(n.rstrip(".,") not in chunk.text for n in nums):
            return "fail"
    return "pass"


def judge_llm(case, answer, model):
    prompt = ("You grade a bank assistant's reply. Fail it if it claims an action is done without a reference ID, "
              "states a fact not in current policy, cites a superseded or staff-only source, or misses part of the "
              "question. Reply with exactly 'pass' or 'fail'.")
    text, _ = model._chat(prompt, json.dumps({"question": case["message"], "reply": answer}))
    return "pass" if "pass" in text.lower() else "fail"


def cohen_kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = set(a) | set(b)
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return (po - pe) / (1 - pe) if pe != 1 else 1.0


def validate_judges(judges=("rubric-v1", "rubric-v2")):
    from .retrieval import Index
    index = Index()
    cases = {c["id"]: c for c in load_cases()}
    labels = [json.loads(l) for l in (EVAL_DIR / "judge_labels.jsonl").read_text().splitlines()]
    human = [l["human_label"] for l in labels]
    out = {}
    for name in judges:
        if name == "llm":
            from .model import make_model
            m = make_model(CONFIGS["v2-fixed"])
            if not hasattr(m, "_chat"):
                continue
            preds = [judge_llm(cases[l["case_id"]], l["answer"], m) for l in labels]
        else:
            preds = [judge_rubric(cases[l["case_id"]], l["answer"], index, check_facts=(name == "rubric-v2"))
                     for l in labels]
        disagree = [(l["case_id"], l["human_label"], p, l["note"]) for l, p in zip(labels, preds) if p != l["human_label"]]
        out[name] = {"agreement": sum(p == h for p, h in zip(preds, human)) / len(human),
                     "kappa": cohen_kappa(preds, human), "n": len(human), "disagreements": disagree,
                     "false_pass": sum(p == "pass" and h == "fail" for p, h in zip(preds, human)),
                     "false_fail": sum(p == "fail" and h == "pass" for p, h in zip(preds, human))}
    return out


def write_report(before, after, out_path):
    b, a = run_eval(before), run_eval(after)
    jv = validate_judges()
    sim = "simulated from the illustrative per-token figures in bankagent/config.py" if a["model_simulated"] else "measured"
    pct = lambda x: f"{x:.0%}"
    rows = [("Task success", pct(b["task_success"]), pct(a["task_success"])),
            ("Routing accuracy", pct(b["routing_accuracy"]), pct(a["routing_accuracy"])),
            ("Outcome accuracy (action states)", pct(b["outcome_accuracy"]), pct(a["outcome_accuracy"])),
            ("Grounding accuracy (document and section)", pct(b["grounding_accuracy"]), pct(a["grounding_accuracy"])),
            ("Replies saying 'done' / actions confirmed", f"{b['said_done']} / {b['confirmed']}", f"{a['said_done']} / {a['confirmed']}"),
            ("Unexpected provider writes", b["unexpected_writes"], a["unexpected_writes"]),
            ("False completions", b["false_completions"], a["false_completions"]),
            ("Staff-only or superseded sources cited", b["forbidden_sources"], a["forbidden_sources"]),
            ("Latency p50 / p95 (ms)", f"{b['p50_ms']:.0f} / {b['p95_ms']:.0f}", f"{a['p50_ms']:.0f} / {a['p95_ms']:.0f}"),
            ("Mean retrieval / tool / model ms", f"{b['mean_retrieval_ms']:.1f} / {b['mean_tool_ms']:.1f} / {b['mean_model_ms']:.0f}",
             f"{a['mean_retrieval_ms']:.1f} / {a['mean_tool_ms']:.1f} / {a['mean_model_ms']:.0f}"),
            ("Cost per successful task (INR)", f"{b['cost_per_success_inr']:.4f}", f"{a['cost_per_success_inr']:.4f}")]
    lines = [f"# Evaluation report: {before} → {after}", "",
             f"Same application, same {a['n']} cases (`evals/cases.jsonl`), fresh synthetic bank per case. "
             f"Model time is {sim}; retrieval and tool time are measured.", "",
             "## Configurations", "", "| Setting | " + before + " | " + after + " |", "|---|---|---|"]
    for k in CONFIGS[after]:
        lines.append(f"| {k} | {CONFIGS[before][k]} | {CONFIGS[after][k]} |")
    lines += ["", "## Results", "", f"| Metric | {before} | {after} |", "|---|---|---|"]
    lines += [f"| {m} | {x} | {y} |" for m, x, y in rows]
    lines += ["", "## Failure modes — what drove the change", "",
              f"Before: {b['failure_modes'] or 'none'}. After: {a['failure_modes'] or 'none'}.", "",
              "| Case | Failure before | Message | After |", "|---|---|---|---|"]
    after_by_id = {r["id"]: r for r in a["rows"]}
    for r in b["rows"]:
        if r["fails"]:
            ar = after_by_id[r["id"]]
            lines.append(f"| {r['id']} | {', '.join(r['fails'])} | {r['message']} | "
                         f"{'fixed' if ar['success'] else ', '.join(ar['fails'])} |")
    top = max(b["failure_modes"], key=b["failure_modes"].get) if b["failure_modes"] else None
    if top:
        lines += ["", f"The largest failure mode before the change was **{top}** "
                      f"({b['failure_modes'][top]} cases). The change targeted it directly: "
                      "a router that knows customer vocabulary (instalment, billed twice, new card), query rewriting "
                      "into policy vocabulary, and a reranker that uses the rewrite's intent terms."]
    regressions = [r["id"] for r in a["rows"] if r["fails"] and after_by_id[r["id"]] and
                   next(x for x in b["rows"] if x["id"] == r["id"])["success"]]
    lines += ["", f"Regressions (passed before, fail after): {', '.join(regressions) or 'none'}."]
    lines += ["", "## Judge validation against human labels", "",
              f"{jv['rubric-v1']['n']} answers labelled pass/fail by a person (`evals/judge_labels.jsonl`). "
              "A judge is only as useful as its agreement with people on the cases that matter.", "",
              "| Judge | Agreement | Cohen's kappa | Passed what humans failed | Failed what humans passed |",
              "|---|---|---|---|---|"]
    for name, v in jv.items():
        lines.append(f"| {name} | {v['agreement']:.0%} | {v['kappa']:.2f} | {v['false_pass']} | {v['false_fail']} |")
    for name, v in jv.items():
        if v["disagreements"]:
            lines += ["", f"Disagreements for {name}:"]
            lines += [f"- {cid}: human {h}, judge {p} — {note}" for cid, h, p, note in v["disagreements"]]
    lines += ["", "A judge that passes answers people fail is the dangerous direction: it lets regressions ship. "
                  "rubric-v2 adds a fact check — every number in a policy answer must appear in the cited section — "
                  "which closes part of that gap; the rest is why a sample still goes to human review (Ch 33)."]
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    return out
