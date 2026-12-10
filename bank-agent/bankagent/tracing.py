"""Milestone 4 — evidence designed before the graph (Ch 16 §5b).

Two records with different jobs:
  traces.jsonl  debug spans, OpenTelemetry-shaped (trace_id, span_id, parent, name, attributes).
                In production these are sampled and expire.
  audit.jsonl   the durable business record: approvals, intents, outcomes, receipts. Never sampled.
                Each line carries the hash of the previous line, so an edit breaks the chain.
"""
import hashlib
import json
import time
from datetime import datetime, timezone

from .config import home


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Tracer:
    def __init__(self, trace_id, root=None, link=None):
        self.trace_id, self.root, self.n = trace_id, root or home(), 0
        self.root_span = self.span("workflow.run", link=link)

    def span(self, name, parent=None, link=None, **attrs):
        self.n += 1
        span_id = f"{self.trace_id}.s{self.n}"
        rec = {"trace_id": self.trace_id, "span_id": span_id, "parent": parent if parent or self.n == 1 else
               self.trace_id + ".s1", "name": name, "time": _now(), "attributes": attrs}
        if link:
            rec["links"] = [link]
        with open(self.root / "traces.jsonl", "a") as f:
            f.write(json.dumps(rec, default=str) + "\n")
        return span_id

    class _Timer:
        def __enter__(self):
            self.t0 = time.perf_counter()
            return self

        def __exit__(self, *exc):
            self.ms = round((time.perf_counter() - self.t0) * 1000, 2)

    def timer(self):
        return self._Timer()


def audit(event, root=None, **detail):
    path = (root or home()) / "audit.jsonl"
    prev = "genesis"
    if path.exists():
        lines = path.read_text().splitlines()
        if lines:
            prev = json.loads(lines[-1])["hash"]
    rec = {"time": _now(), "event": event, **detail, "prev": prev}
    rec["hash"] = hashlib.sha256(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()[:16]
    with open(path, "a") as f:
        f.write(json.dumps(rec, default=str) + "\n")
    return rec["hash"]


def verify_audit(root=None):
    path = (root or home()) / "audit.jsonl"
    prev = "genesis"
    if not path.exists():
        return True, 0
    lines = path.read_text().splitlines()
    for n, line in enumerate(lines, 1):
        rec = json.loads(line)
        h = rec.pop("hash")
        if rec["prev"] != prev or hashlib.sha256(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()[:16] != h:
            return False, n
        prev = h
    return True, len(lines)


def load_trace(workflow_id, root=None):
    path = (root or home()) / "traces.jsonl"
    if not path.exists():
        return []
    spans = [json.loads(l) for l in path.read_text().splitlines()]
    return [s for s in spans if s["trace_id"].split(".r")[0] == workflow_id]


def load_audit(workflow_id=None, root=None):
    path = (root or home()) / "audit.jsonl"
    if not path.exists():
        return []
    recs = [json.loads(l) for l in path.read_text().splitlines()]
    return [r for r in recs if workflow_id is None or r.get("workflow_id") == workflow_id]
