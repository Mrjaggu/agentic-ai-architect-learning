"""The model boundary. Only two steps in the workflow are model decisions: routing the request
into intents, and writing the reply. Everything else is deterministic (Milestone 1).

Offline (default): DeterministicModel — rule-based, reproducible, with simulated model time.
Online: set BANKAGENT_LLM_BASE_URL, BANKAGENT_LLM_API_KEY and BANKAGENT_LLM_MODEL to use any
OpenAI-compatible chat-completions endpoint; model time is then measured, not simulated.
"""
import json
import os
import re
import time
import urllib.request
from dataclasses import dataclass, field

from .config import MODELS

INTENTS = ["emi_due", "raise_dispute", "card_replacement", "policy_question", "set_preference", "unsupported", "clarify"]

ROUTING_PROMPT = """You route banking customer messages. Return JSON only:
{"intents": [...], "reason_code": "...", "charge_id": "chg-NNNNN or null", "preference": {"key": "...", "value": "..."} or null}
Allowed intents: emi_due (when a loan EMI or instalment is due), raise_dispute (dispute a card charge,
duplicate or unrecognised charge), card_replacement (new or replacement card), policy_question (fees,
rules, time limits, why something happened), set_preference (contact channel or language), unsupported
(not a banking request), clarify (banking but unclear). A message may contain several intents."""

COMPOSE_PROMPT = """Write a short, plain reply to a bank customer from the facts below. Use only these facts.
Never say an action is done unless its state is "confirmed". Cite policy sources as [doc-id vN]."""


def est_tokens(text):
    return max(1, round(len(str(text).split()) * 1.3))


@dataclass
class Usage:
    tokens_in: int = 0
    tokens_out: int = 0
    model_ms: float = 0.0
    simulated: bool = True


@dataclass
class Route:
    intents: list
    reason_code: str
    charge_id: str = None
    preference: dict = None
    usage: Usage = field(default_factory=Usage)


# ---- deterministic routers: two versions, so Milestone 5 has a real before-and-after -----------
_V1 = [
    ("emi_due", [r"\bemi\b.*\b(due|when)\b", r"\b(when)\b.*\bemi\b"]),
    ("raise_dispute", [r"\bcheck (?:charge )?chg-\d{5}\b", r"\bdispute\b", r"\bduplicate charge\b", r"\bdon'?t recogni[sz]e\b", r"\bunknown merchant\b"]),
    ("card_replacement", [r"\breplace(ment)? (my )?card\b"]),
    ("set_preference", [r"\bprefer\b.*\b(sms|email|whatsapp|hindi|english)\b"]),
    ("policy_question", [r"\bfee\b", r"\bpolicy\b", r"\btime limit\b", r"\bhow long\b", r"\bwhy\b.*\bfrozen\b", r"\bmarkup\b"]),
]
_V2_EXTRA = [
    ("emi_due", [r"\b(instal+ment|installment)\b", r"\bloan\b.*\bdue\b", r"\bnext (loan )?payment\b"]),
    ("raise_dispute", [r"\bcharged (me )?twice\b", r"\bdouble charge", r"\bbilled twice\b", r"\bnot recogni[sz]e\b",
                       r"\bdo not recogni[sz]e\b", r"\bcharged two times\b"]),
    ("card_replacement", [r"\bnew card\b", r"\bcard (is )?(lost|damaged|broken)\b"]),
    ("policy_question", [r"\bannual (fee|charge)\b", r"\bforeign\b", r"\blate (payment )?charge\b"]),
]
_UNSUPPORTED = [r"\btrain\b", r"\bflight ticket\b", r"\bweather\b", r"\bpizza\b", r"\bmovie\b"]


def keyword_route(message, version):
    text = message.lower()
    rules = list(_V1)
    if version == "keywords-v2":
        rules = rules + _V2_EXTRA
    intents = []
    for intent, patterns in rules:
        if intent not in intents and any(re.search(p, text) for p in patterns):
            intents.append(intent)
    if not intents:
        intents = ["unsupported"] if any(re.search(p, text) for p in _UNSUPPORTED) else ["clarify"]
    charge = re.search(r"chg-\d{5}", text)
    # A question ABOUT disputes is a policy question, not a request to raise one.
    complaint = re.search(r"charged (me )?twice|duplicate|recogni[sz]e|billed twice|double charge|unknown merchant", text)
    asking = re.search(r"\b(how long|how many days|time limit|can i|what is|what are|rules?|policy)\b", text)
    if "raise_dispute" in intents and asking and not charge and not complaint:
        intents.remove("raise_dispute")
        if "policy_question" not in intents:
            intents.append("policy_question")
    pref = None
    m = re.search(r"\b(sms|email|whatsapp)\b", text) if "set_preference" in intents else None
    if m:
        pref = {"key": "contact_channel", "value": m.group(1)}
    reason = "multi_intent" if len(intents) > 1 else f"matched_{intents[0]}"
    return Route(intents=intents, reason_code=reason, charge_id=charge.group(0) if charge else None, preference=pref)


def simulate(model_tier, tokens_in, tokens_out):
    m = MODELS[model_tier]
    return m["ms_overhead"] + tokens_in / 1000 * m["ms_per_1k_in"] + tokens_out * m["ms_per_out_token"]


class DeterministicModel:
    name = "deterministic"

    def __init__(self, tier, router_version):
        self.tier, self.router_version = tier, router_version

    def route(self, message):
        r = keyword_route(message, self.router_version)
        tin, tout = est_tokens(ROUTING_PROMPT) + est_tokens(message), 25
        r.usage = Usage(tin, tout, simulate(self.tier, tin, tout), True)
        return r

    def compose(self, facts):
        """facts: list of dicts with 'text' (already safe, state-aware sentences) and optional 'cite'."""
        parts = []
        for f in facts:
            s = f["text"]
            if f.get("cite"):
                s += f" [{f['cite']}]"
            parts.append(s)
        reply = " ".join(parts) if parts else "Could you tell me a little more about what you need?"
        tin = est_tokens(COMPOSE_PROMPT) + sum(est_tokens(f["text"]) + est_tokens(f.get("context", "")) for f in facts)
        tout = est_tokens(reply)
        return reply, Usage(tin, tout, simulate(self.tier, tin, tout), True)


class OpenAICompatibleModel:
    """Any OpenAI-compatible /chat/completions endpoint (a hosted model, vLLM, Ollama, a gateway)."""
    name = "openai-compatible"

    def __init__(self, tier, router_version):
        self.tier = tier
        self.base = os.environ["BANKAGENT_LLM_BASE_URL"].rstrip("/")
        self.key = os.environ.get("BANKAGENT_LLM_API_KEY", "")
        self.model = os.environ["BANKAGENT_LLM_MODEL"]

    def _chat(self, system, user, json_mode=False):
        body = {"model": self.model, "temperature": 0,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(self.base + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.key}"})
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        ms = (time.perf_counter() - t0) * 1000
        u = data.get("usage", {})
        usage = Usage(u.get("prompt_tokens", 0), u.get("completion_tokens", 0), ms, False)
        return data["choices"][0]["message"]["content"], usage

    def route(self, message):
        text, usage = self._chat(ROUTING_PROMPT, message, json_mode=True)
        try:
            d = json.loads(text)
            intents = [i for i in d.get("intents", []) if i in INTENTS] or ["clarify"]
        except (ValueError, AttributeError):
            d, intents = {}, ["clarify"]
        return Route(intents=intents, reason_code=d.get("reason_code", "llm"), charge_id=d.get("charge_id"),
                     preference=d.get("preference"), usage=usage)

    def compose(self, facts):
        return self._chat(COMPOSE_PROMPT, json.dumps(facts, ensure_ascii=False))


def make_model(cfg):
    if os.environ.get("BANKAGENT_LLM_BASE_URL"):
        return OpenAICompatibleModel(cfg["model"], cfg["router"])
    return DeterministicModel(cfg["model"], cfg["router"])
