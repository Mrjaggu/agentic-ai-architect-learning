"""Milestone 5 experiment — a latency-first and a quality-first configuration on the same cases,
with the time split into retrieval, tools and model, so you can see where the budget actually goes.

    python experiments/latency_vs_quality.py
    python experiments/latency_vs_quality.py latency-first quality-first v2-fixed

With the default deterministic model, model time is simulated from the per-token figures in
bankagent/config.py and labelled as such; retrieval and tool time are measured. Point
BANKAGENT_LLM_* at a real endpoint to measure model time too.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bankagent.config import CONFIGS  # noqa: E402
from bankagent.evals import run_eval  # noqa: E402


def main(names):
    results = [run_eval(n) for n in names]
    sim = results[0]["model_simulated"]
    print(f"{len(results[0]['rows'])} cases; model time {'SIMULATED' if sim else 'measured'}\n")
    head = f"{'':<34}" + "".join(f"{n:>16}" for n in names)
    print(head)
    def row(label, f):
        print(f"{label:<34}" + "".join(f"{f(r):>16}" for r in results))
    row("router / rerank / top_k / model", lambda r: f"{'v2' if r['settings']['router'].endswith('v2') else 'v1'}/"
        f"{'y' if r['settings']['rerank'] else 'n'}/{r['settings']['top_k']}/{r['settings']['model']}")
    row("task success", lambda r: f"{r['task_success']:.0%}")
    row("grounding accuracy", lambda r: f"{r['grounding_accuracy']:.0%}")
    row("p50 latency (ms)", lambda r: f"{r['p50_ms']:.0f}")
    row("p95 latency (ms)", lambda r: f"{r['p95_ms']:.0f}")
    row("  mean retrieval ms", lambda r: f"{r['mean_retrieval_ms']:.2f}")
    row("  mean tool ms", lambda r: f"{r['mean_tool_ms']:.2f}")
    row("  mean model ms", lambda r: f"{r['mean_model_ms']:.0f}")
    row("cost per successful task (INR)", lambda r: f"{r['cost_per_success_inr']:.4f}")
    best = max(results, key=lambda r: (round(r["task_success"], 3), -r["p95_ms"]))
    print(f"\nOn this case set, {best['config']} gives the best quality at the lowest p95. Model time dominates the "
          "budget, so retrieval tuning is nearly free in latency while the model tier is the expensive lever. "
          "Ask whether the extra quality, if any, is worth the extra p95 and cost — per intent, not on average.")


if __name__ == "__main__":
    main(sys.argv[1:] or ["latency-first", "v2-fixed", "quality-first"])
