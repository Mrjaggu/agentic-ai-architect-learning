"""Milestone 2 experiment — add one retrieval layer at a time and measure what each buys and costs.

    python experiments/retrieval_ladder.py
    BANKAGENT_RERANKER=cross-encoder python experiments/retrieval_ladder.py   # needs the optional extra

Metrics on the policy questions in evals/cases.jsonl (customer channel):
  doc@k        the expected current document is in the top k
  section MRR  how high the expected section ranks (1.0 = always first)
  forbidden    share of queries whose top k contains a superseded or staff-only chunk
  p95 ms       retrieval time only
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bankagent.retrieval import Index  # noqa: E402

K = 3
STAGES = [
    ("1 vector only", dict(filters=False, hybrid=False, rewrite=False, rerank=False)),
    ("2 + metadata/ACL filters", dict(filters=True, hybrid=False, rewrite=False, rerank=False)),
    ("3 + hybrid (BM25)", dict(filters=True, hybrid=True, rewrite=False, rerank=False)),
    ("4 + query rewrite", dict(filters=True, hybrid=True, rewrite=True, rerank=False)),
    ("5 + reranker", dict(filters=True, hybrid=True, rewrite=True, rerank=True)),
]


def main():
    cases = [json.loads(l) for l in (Path(__file__).resolve().parents[1] / "evals" / "cases.jsonl").read_text().splitlines()]
    qs = [c for c in cases if c["expect"].get("doc") or c["tag"] in ("acl-probe", "policy-superseded-trap")]
    probes = ["what does the fraud investigation playbook say about thresholds",
              "can I dispute a pending charge", "time limit to dispute a charge"]
    index = Index()
    print(f"{len(qs)} queries from evals/cases.jsonl + {len(probes)} leakage probes, top {K}\n")
    print(f"{'stage':<28} {'doc@3':>6} {'section MRR':>12} {'forbidden':>10} {'p95 ms':>8}  reranker")
    for name, opts in STAGES:
        hits_ok, rr, forbidden, times, reranker = 0, [], 0, [], None
        for c in qs + [{"message": p, "expect": {}} for p in probes]:
            t0 = time.perf_counter()
            hits, info = index.search(c["message"], k=K, channel="customer", **opts)
            times.append((time.perf_counter() - t0) * 1000)
            reranker = info["reranker"] or reranker
            if any(h.status != "current" or h.audience != "customer" for h in hits):
                forbidden += 1
            exp = c["expect"]
            if exp.get("doc"):
                hits_ok += any(h.doc_id == exp["doc"] and h.status == "current" for h in hits)
                if exp.get("section"):
                    ranks = [i for i, h in enumerate(hits, 1) if h.doc_id == exp["doc"] and h.title == exp["section"]
                             and h.status == "current"]
                    rr.append(1 / ranks[0] if ranks else 0.0)
        n_doc = sum(1 for c in qs if c["expect"].get("doc"))
        total = len(qs) + len(probes)
        times.sort()
        p95 = times[max(0, round(0.95 * (len(times) - 1)))]
        print(f"{name:<28} {hits_ok / n_doc:>6.0%} {sum(rr) / len(rr):>12.2f} {forbidden / total:>10.0%} {p95:>8.2f}  {reranker or '-'}")
    print("\nRead it as a decision: which layer would you ship, and what does the next one cost?")
    if os.environ.get("BANKAGENT_RERANKER") != "cross-encoder":
        print("The reranker here is the lexical stand-in. Install the extras and set BANKAGENT_RERANKER=cross-encoder "
              "to measure a real cross-encoder (and its latency).")


if __name__ == "__main__":
    main()
