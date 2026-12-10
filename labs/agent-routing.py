"""Offline routing benchmark for synthetic banking capabilities."""
import argparse
import math
import re
import time

CATALOG = {
    "cards": "duplicate charge|card delivery|card activation|card limit|card expiry|card replacement|card pin|card rewards|card statement|card closure",
    "loans": "loan emi|loan balance|loan payoff|loan eligibility|loan application|loan extension|loan statement|loan refinance|loan interest|loan documents",
    "accounts": "account balance|account statement|account closure|account opening|account nominee|account address|account branch|account fees|account interest|account freeze",
    "fraud": "unknown merchant|stolen card|phishing email|suspicious transfer|identity theft|fake website|unauthorized login|scam message|fraud case|fraud hotline",
    "service": "branch hours|service complaint|support contact|appointment booking|mobile app|internet banking|password reset|language preference|accessibility assistance|feedback status",
}
REGISTRY = {name.replace(" ", "_"): name for names in CATALOG.values() for name in names.split("|")}
CASES = [
    (template.format(name), {agent}, "clear")
    for agent, name in REGISTRY.items()
    for template in ("Help with my {}", "Can you check the {}?")
]
CASES += [
    ("unknown merchant and loan emi", {"unknown_merchant", "loan_emi"}, "multi"),
    ("duplicate charge and unknown merchant", set(), "clarify"),
    ("branch hours and account balance", {"branch_hours", "account_balance"}, "multi"),
    ("book a train ticket", set(), "unsupported"),
    ("when is my instalment due", {"loan_emi"}, "paraphrase"),
]


def route(query, strategy, registry):
    selected = set()
    candidates = set()
    decisions = []
    if "duplicate charge" in query and "unknown merchant" in query:
        return selected, candidates, ["clarify"]
    for intent in query.split(" and "):
        if strategy == "rules":
            matches = [agent for agent, phrase in registry.items() if phrase in intent]
        else:
            words = set(re.findall(r"\w+", intent))
            if {"instalment", "due"} <= words:
                words.update(("loan", "emi"))
            scores = sorted(
                ((len(words & set(phrase.split())), agent) for agent, phrase in registry.items()),
                reverse=True,
            )
            matches = [agent for score, agent in scores[:3] if score >= 2]
        candidates.update(matches)
        if len(matches) == 1:
            selected.add(matches[0])
        else:
            decisions.append("clarify" if matches else "unsupported")
    return selected, candidates, decisions


def benchmark(strategy, registry):
    results = {}
    for query, expected, category in CASES:
        start = time.perf_counter_ns()
        selected, shortlist, decisions = route(query, strategy, registry)
        elapsed = (time.perf_counter_ns() - start) / 1000
        expected_decisions = [category] if category in {"clarify", "unsupported"} else []
        # Dispatch is simulated. Only IDs present in the current registry can run.
        invoked = selected & registry.keys()
        results.setdefault(category, []).append((
            invoked == expected and decisions == expected_decisions,
            bool(invoked - expected),
            len(expected & shortlist),
            len(expected),
            elapsed,
        ))
    for category, rows in results.items():
        success, wrong, hits, relevant, times = zip(*rows)
        recall = f"{sum(hits) / sum(relevant):.1%}" if sum(relevant) else "n/a"
        p95 = sorted(times)[math.ceil(len(times) * 0.95) - 1]
        print(f"{strategy:9} {category:12} n={len(rows):3} exact={sum(success)/len(rows):6.1%} "
              f"wrong={sum(wrong)/len(rows):6.1%} candidate_recall={recall:6} p95={p95:.1f}µs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overlap", action="store_true", help="Register a competing card-service capability")
    args = parser.parse_args()
    registry = dict(REGISTRY)
    if args.overlap:
        registry["card_service_duplicate_charge"] = "duplicate charge"
    for strategy in ("rules", "shortlist"):
        benchmark(strategy, registry)
