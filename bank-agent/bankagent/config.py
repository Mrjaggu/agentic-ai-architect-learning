"""Versioned configurations. A configuration is a release: every trace records which one ran.

Rolling back = setting BANKAGENT_CONFIG to the previous version (Milestone 6).
Prices are illustrative INR per 1,000 tokens, not any provider's real price list.
"""
import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
DATA_DIR = PACKAGE_DIR / "data"
EVAL_DIR = PACKAGE_DIR.parent / "evals"

MODELS = {
    # When the deterministic model is used, model time is *simulated* from these figures and
    # reported separately from measured retrieval and tool time. A real LLM is measured.
    "small": {"price_in": 0.012, "price_out": 0.05, "ms_per_1k_in": 35, "ms_per_out_token": 6, "ms_overhead": 180},
    "large": {"price_in": 0.25, "price_out": 1.00, "ms_per_1k_in": 110, "ms_per_out_token": 22, "ms_overhead": 420},
}

CONFIGS = {
    "v1-baseline": {"router": "keywords-v1", "rewrite": False, "rerank": False, "top_k": 3, "model": "small"},
    "v2-fixed": {"router": "keywords-v2", "rewrite": True, "rerank": True, "top_k": 3, "model": "small"},
    "latency-first": {"router": "keywords-v2", "rewrite": True, "rerank": False, "top_k": 2, "model": "small"},
    "quality-first": {"router": "keywords-v2", "rewrite": True, "rerank": True, "top_k": 6, "model": "large"},
}
DEFAULT_CONFIG = "v2-fixed"

TOOL_CONTRACTS = {
    # requested version -> fields the caller relies on. A fallback is safe only if listed below.
    "disputes-api@2": {"required": ["charge_id", "reason", "idempotency_key", "evidence_ids"]},
    "disputes-api@1": {"required": ["charge_id", "reason", "idempotency_key"]},
}
SAFE_FALLBACKS = set()  # none: @1 silently drops evidence_ids

APPROVAL_THRESHOLD_INR = 25000
APPROVAL_TTL_HOURS = 24
DISPUTE_WINDOW_DAYS = 120


def get_config(name=None):
    name = name or os.environ.get("BANKAGENT_CONFIG", DEFAULT_CONFIG)
    if name not in CONFIGS:
        raise SystemExit(f"Unknown config {name!r}. Known: {', '.join(CONFIGS)}")
    return name, dict(CONFIGS[name])


def home():
    """Where runtime state lives: the provider's records, memory, traces and audit log."""
    path = Path(os.environ.get("BANKAGENT_HOME", Path.cwd() / ".bankagent"))
    path.mkdir(parents=True, exist_ok=True)
    return path
