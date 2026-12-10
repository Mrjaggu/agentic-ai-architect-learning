"""Crash-after-commit lab: one banking request, two branches, one durable action.

Request: "Raise a dispute for this card charge and tell me when my loan EMI is due."

- The EMI lookup is read-only: it can simply be retried.
- Raising a dispute changes state at an external provider: it must happen exactly once.

The default run kills the worker process after the mock dispute API commits but before
the workflow saves the result, then resumes on a second worker and proves from the
action record and the trace that exactly one dispute exists.

    python3 labs/dispute-workflow.py              # safe design: intent, idempotency key, reconcile
    python3 labs/dispute-workflow.py --naive      # retry the write blindly: creates a duplicate
    python3 labs/dispute-workflow.py --no-lookup  # provider can't be queried: route to review

Standard library only. All data is synthetic. State lives in a temporary SQLite file.
"""
import argparse
import json
import os
import sqlite3
import subprocess
import sys
import tempfile

WORKFLOW_ID = "wf-7f3a"
CHARGE_ID = "chg-55120"
REQUEST = "Raise a dispute for this card charge and tell me when my loan EMI is due."
REGISTRY_VERSION = "registry@v14"
KILL_EXIT_CODE = 137

SCHEMA = """
CREATE TABLE IF NOT EXISTS branch (workflow_id TEXT, name TEXT, state TEXT, result TEXT, attempt INTEGER,
                                   PRIMARY KEY (workflow_id, name));
CREATE TABLE IF NOT EXISTS action (action_id TEXT PRIMARY KEY, workflow_id TEXT, kind TEXT, idem_key TEXT,
                                   state TEXT, receipt TEXT, approved_by TEXT, tool_version TEXT);
CREATE TABLE IF NOT EXISTS audit (seq INTEGER PRIMARY KEY AUTOINCREMENT, workflow_id TEXT, action_id TEXT,
                                  event TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS span (seq INTEGER PRIMARY KEY AUTOINCREMENT, trace_id TEXT, span_id TEXT,
                                 parent TEXT, name TEXT, attrs TEXT, link TEXT);
-- The provider's own system of record. In real life this is another company's database.
CREATE TABLE IF NOT EXISTS provider_dispute (dispute_id TEXT PRIMARY KEY, charge_id TEXT, idem_key TEXT);
"""


def connect(path):
    db = sqlite3.connect(path, isolation_level=None)  # autocommit: every write is durable at once
    db.executescript(SCHEMA)
    return db


class Tracer:
    """A tiny OpenTelemetry-shaped tracer: trace and span IDs, parent-child, and span links."""

    def __init__(self, db, trace_id):
        self.db, self.trace_id, self.n = db, trace_id, 0

    def span(self, name, parent=None, link=None, **attrs):
        self.n += 1
        span_id = f"{self.trace_id}.s{self.n}"
        self.db.execute("INSERT INTO span (trace_id, span_id, parent, name, attrs, link) VALUES (?,?,?,?,?,?)",
                        (self.trace_id, span_id, parent, name, json.dumps(attrs, sort_keys=True), link))
        return span_id


def audit(db, action_id, event, **detail):
    db.execute("INSERT INTO audit (workflow_id, action_id, event, detail) VALUES (?,?,?,?)",
               (WORKFLOW_ID, action_id, event, json.dumps(detail, sort_keys=True)))


# ---- the mock dispute provider -------------------------------------------------------------
def provider_create(db, charge_id, idem_key, honour_idempotency):
    if honour_idempotency:
        row = db.execute("SELECT dispute_id FROM provider_dispute WHERE idem_key=?", (idem_key,)).fetchone()
        if row:
            return row[0]  # same key, same dispute: the provider deduplicates
    n = db.execute("SELECT COUNT(*) FROM provider_dispute").fetchone()[0] + 1
    dispute_id = f"dsp-{9000 + n}"
    db.execute("INSERT INTO provider_dispute VALUES (?,?,?)", (dispute_id, charge_id, idem_key))
    return dispute_id  # committed at the provider before the caller hears back


def provider_lookup(db, idem_key):
    row = db.execute("SELECT dispute_id FROM provider_dispute WHERE idem_key=?", (idem_key,)).fetchone()
    return row[0] if row else None


# ---- the workflow ----------------------------------------------------------------------------
def run_worker(path, attempt, mode, crash_after_commit):
    db = connect(path)
    tracer = Tracer(db, f"trace-{attempt}")
    link = "trace-1.s1" if attempt > 1 else None  # a resumed run starts a new trace and links back
    root = tracer.span("workflow.run", link=link, workflow_id=WORKFLOW_ID, attempt=attempt, request=REQUEST)

    if attempt == 1:
        tracer.span("agent.route", parent=root, registry_version=REGISTRY_VERSION,
                    shortlist=["card_dispute", "fraud_case", "loan_emi"], selected=["card_dispute", "loan_emi"],
                    reason_code="two_independent_intents")

    # Branch 1: read-only EMI lookup. Safe to retry; skipped if already done.
    emi = db.execute("SELECT state FROM branch WHERE workflow_id=? AND name='emi'", (WORKFLOW_ID,)).fetchone()
    if emi and emi[0] == "done":
        tracer.span("branch.emi.skip", parent=root, reason="already_completed")
    else:
        tracer.span("tool.loan_emi_lookup", parent=root, tool_version="loans-api@3.2", outcome="ok")
        db.execute("INSERT OR REPLACE INTO branch VALUES (?,?,?,?,?)",
                   (WORKFLOW_ID, "emi", "done", json.dumps({"emi_due": "2026-12-15", "amount_inr": 18450}), attempt))

    # Branch 2: the dispute. One logical action, any number of attempts.
    action_id = f"act-{WORKFLOW_ID}-dispute"
    idem_key = f"{WORKFLOW_ID}:dispute:{CHARGE_ID}"
    row = db.execute("SELECT state, receipt FROM action WHERE action_id=?", (action_id,)).fetchone()

    if mode == "naive":
        # The tempting design: no intent record, so a resumed worker can't know a write happened.
        if row and row[0] == "confirmed":
            tracer.span("action.dispute.skip", parent=root, reason="already_confirmed")
        else:
            span = tracer.span("tool.create_dispute", parent=root, attempt=attempt, idempotency_key=None)
            dispute_id = provider_create(db, CHARGE_ID, f"naive-{attempt}", honour_idempotency=False)
            if crash_after_commit:
                os._exit(KILL_EXIT_CODE)
            db.execute("INSERT OR REPLACE INTO action VALUES (?,?,?,?,?,?,?,?)",
                       (action_id, WORKFLOW_ID, "card_dispute", None, "confirmed", dispute_id, "customer", "disputes-api@1.8"))
            tracer.span("tool.create_dispute.result", parent=span, receipt=dispute_id)
        return

    if row is None:
        # 1. Approval and intent are durable BEFORE the external call.
        audit(db, action_id, "approval", approved_by="customer (in-app confirmation)", scope="dispute chg-55120")
        db.execute("INSERT INTO action VALUES (?,?,?,?,?,?,?,?)",
                   (action_id, WORKFLOW_ID, "card_dispute", idem_key, "intended", None, "customer", "disputes-api@1.8"))
        audit(db, action_id, "intent_recorded", idempotency_key=idem_key)
        row = ("intended", None)

    state = row[0]
    if state == "confirmed":
        tracer.span("action.dispute.skip", parent=root, reason="already_confirmed", receipt=row[1])
        return

    if attempt > 1 and state in ("intended", "attempting"):
        # 2. An earlier attempt may or may not have reached the provider: the outcome is unknown.
        db.execute("UPDATE action SET state='unknown' WHERE action_id=?", (action_id,))
        audit(db, action_id, "outcome_unknown", previous_state=state, resumed_attempt=attempt)
        span = tracer.span("action.dispute.reconcile", parent=root, action_id=action_id, idempotency_key=idem_key)
        if mode == "no-lookup":
            db.execute("UPDATE action SET state='review' WHERE action_id=?", (action_id,))
            audit(db, action_id, "routed_to_review", reason="provider has no lookup; outcome cannot be established")
            tracer.span("action.dispute.review", parent=span, queue="disputes-ops")
            return
        found = provider_lookup(db, idem_key)
        if found:
            db.execute("UPDATE action SET state='confirmed', receipt=? WHERE action_id=?", (found, action_id))
            audit(db, action_id, "confirmed_by_reconciliation", receipt=found)
            tracer.span("action.dispute.reconciled", parent=span, receipt=found, write_retried=False)
            return
        tracer.span("action.dispute.reconciled", parent=span, receipt=None, write_retried=True)

    # 3. Attempt the write with the action's idempotency key.
    db.execute("UPDATE action SET state='attempting' WHERE action_id=?", (action_id,))
    span = tracer.span("tool.create_dispute", parent=root, action_id=action_id, attempt=attempt,
                       idempotency_key=idem_key, tool_version="disputes-api@1.8", policy_decision="allow")
    dispute_id = provider_create(db, CHARGE_ID, idem_key, honour_idempotency=True)
    if crash_after_commit:
        os._exit(KILL_EXIT_CODE)  # the worker dies: the provider committed, the workflow never heard
    db.execute("UPDATE action SET state='confirmed', receipt=? WHERE action_id=?", (dispute_id, action_id))
    audit(db, action_id, "confirmed", receipt=dispute_id)
    tracer.span("tool.create_dispute.result", parent=span, receipt=dispute_id)


def report(path, mode):
    db = connect(path)
    print("TRACE")
    for trace_id, span_id, parent, name, attrs, link in db.execute(
            "SELECT trace_id, span_id, parent, name, attrs, link FROM span ORDER BY seq"):
        indent = "  " if parent is None else "    "
        extra = f"  link->{link}" if link else ""
        shown = {k: v for k, v in json.loads(attrs).items() if k not in ("request",)}
        print(f"{indent}{span_id:<11} {name:<28}{extra} {json.dumps(shown, sort_keys=True)}")
    print("ACTION RECORD")
    for r in db.execute("SELECT action_id, state, receipt, idem_key FROM action"):
        print(f"  {r[0]}  state={r[1]}  receipt={r[2]}  idempotency_key={r[3]}")
    print("AUDIT")
    for event, detail in db.execute("SELECT event, detail FROM audit ORDER BY seq"):
        print(f"  {event:<28} {detail}")

    disputes = db.execute("SELECT COUNT(*) FROM provider_dispute WHERE charge_id=?", (CHARGE_ID,)).fetchone()[0]
    emi = db.execute("SELECT state, attempt FROM branch WHERE workflow_id=? AND name='emi'", (WORKFLOW_ID,)).fetchone()
    action_state = (db.execute("SELECT state FROM action").fetchone() or ("missing",))[0]
    print("ACCEPTANCE TEST")
    checks = [
        ("disputes at the provider for chg-55120 == 1", disputes == 1, f"found {disputes}"),
        ("EMI branch completed once, in attempt 1", bool(emi) and emi == ("done", 1),
         f"state={emi[0]} attempt={emi[1]}" if emi else "missing"),
        ("dispute action resolved (confirmed or in review)", action_state in ("confirmed", "review"), f"state={action_state}"),
    ]
    for label, ok, detail in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {label:<50} ({detail})")
    return all(ok for _, ok, _ in checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--naive", action="store_true", help="no intent record or idempotency: retry the write blindly")
    group.add_argument("--no-lookup", action="store_true", help="the provider can't be queried: route unknown outcomes to review")
    parser.add_argument("--worker", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--db", help=argparse.SUPPRESS)
    parser.add_argument("--crash", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    mode = "naive" if args.naive else "no-lookup" if args.no_lookup else "safe"

    if args.worker:  # child process: one worker attempt
        run_worker(args.db, args.worker, mode, args.crash)
        return

    path = os.path.join(tempfile.mkdtemp(prefix="dispute-lab-"), "workflow.db")
    flags = ["--naive"] if args.naive else ["--no-lookup"] if args.no_lookup else []
    me = [sys.executable, os.path.abspath(__file__), "--db", path] + flags
    first = subprocess.run(me + ["--worker", "1", "--crash"])
    print(f"worker 1 exited with code {first.returncode} after the provider committed (killed before saving)")
    second = subprocess.run(me + ["--worker", "2"])
    print(f"worker 2 resumed the workflow and exited with code {second.returncode}\n")
    ok = report(path, mode)
    if not ok:
        verdict = "the workflow is not safe to resume"
    elif mode == "no-lookup":
        verdict = "no duplicate dispute; the unknown outcome is with a person, not retried"
    else:
        verdict = "exactly one dispute, EMI branch independent"
    print("\nRESULT:", verdict)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
