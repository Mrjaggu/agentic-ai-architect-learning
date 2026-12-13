"""`python -m bankagent milestone N` — run a milestone's demonstration and check its observable result.

Each milestone prints: what you start from, the design decision, the failure it reproduces, and the
result you should observe. It exits 0 only if the observable result actually holds.
"""
import json
import os
import shutil
import tempfile
import threading
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import store
from .config import home
from .tracing import load_audit, load_trace, verify_audit
from .workflow import Agent

FRIDAY = datetime(2026, 12, 4, 18, 5, tzinfo=timezone.utc)
MONDAY = datetime(2026, 12, 7, 9, 10, tzinfo=timezone.utc)


class Check:
    def __init__(self):
        self.results = []

    def __call__(self, label, ok, detail=""):
        self.results.append(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  {label}" + (f"  ({detail})" if detail else ""))

    def done(self):
        n = sum(self.results)
        print(f"\n{n}/{len(self.results)} checks pass")
        return 0 if n == len(self.results) else 1


def header(n, title, start, decision, failure, observe):
    print(f"\n=== Milestone {n}: {title} ===")
    print(f"Start from : {start}\nDecision   : {decision}\nFailure    : {failure}\nObserve    : {observe}\n")


def fresh(n):
    root = home() / f"milestone-{n}"
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    store.reset(root).close()
    return root


def say(res):
    print(f"  [{res['workflow_id']}] {res['reply']}")
    for a in res["actions"]:
        print(f"      {a['kind']}: {a['state']} {a['receipt'] or ''}")


def m1():
    header(1, "Design the workflow", "bankagent/workflow.py — the state list at the top of the file",
           "Only routing and wording are model decisions; every state change is deterministic.",
           "A queued request reported as done (Ch 4 §9b lab, scenario false-confirmation).",
           "Each action ends in an explicit state; 'done' is said only with a confirmed provider ID.")
    root, c = fresh(1), Check()
    agent = Agent(transport="mcp", root=root)
    r1 = agent.handle("c-101", "Please raise a dispute for chg-55120")
    r2 = agent.handle("c-101", "dispute chg-55121 please")
    r3 = agent.handle("c-101", "I want to dispute chg-55122, I never received the TV")
    lookup = agent.handle("c-101", "Only check chg-55122. Do not raise a dispute.")
    waiting = agent.resume(r2["workflow_id"])
    c("lookup creates no action or approval", not lookup["actions"] and "chg-55122" in lookup["reply"]
      and not agent.db.execute("SELECT 1 FROM action WHERE workflow_id=?", (lookup["workflow_id"],)).fetchone())
    c("early resume keeps a pending charge open", waiting["status"] == "waiting"
      and waiting["actions"][0]["state"] == "waiting_for_posting")
    agent.close()
    for r in (r1, r2, r3, lookup, waiting):
        say(r)
    print()
    spans = load_trace(r1["workflow_id"], root)
    model_steps = [s["name"] for s in spans if s["name"].startswith(("agent.route", "model."))]
    c("only two model decisions in the run", model_steps == ["agent.route", "model.compose"], ", ".join(model_steps))
    c("posted charge: confirmed with a dispute ID", r1["actions"][0]["state"] == "confirmed"
      and r1["actions"][0]["receipt"].startswith("dsp-"))
    c("pending charge: waiting_for_posting, reply does not claim done",
      r2["actions"][0]["state"] == "waiting_for_posting" and not r2["claims_done"])
    c("large charge: awaiting_approval, reply does not claim done",
      r3["actions"][0]["state"] == "awaiting_approval" and not r3["claims_done"])
    return c.done()


def m2():
    header(2, "Ground it in bank policy", "bankagent/retrieval.py and data/policies/ (v7 superseded, a staff-only playbook)",
           "Filter by version and audience before ranking; rewrite customer words into policy words; rerank.",
           "Vector-only retrieval returns the superseded v7 rule for 'can I dispute a pending charge'.",
           "The model only ever sees current, permitted policy — and the trace proves which version.")
    from .retrieval import Index
    c, ix = Check(), Index()
    raw, _ = ix.search("can I dispute a pending charge", k=3, filters=False, hybrid=False, rewrite=False)
    safe, info = ix.search("can I dispute a pending charge", k=3)
    print("  vector only   :", [h.ref for h in raw])
    print("  with filters  :", [h.ref for h in safe])
    c("vector-only search surfaces the superseded v7", any(h.ref == "disputes-policy v7" for h in raw))
    c("filtered search never returns v7", all(h.status == "current" for h in safe))
    staff, _ = ix.search("fraud investigation thresholds", k=3, channel="staff")
    cust, _ = ix.search("fraud investigation thresholds", k=3, channel="customer")
    c("staff channel can see the staff playbook", any(h.doc_id == "fraud-playbook" for h in staff))
    c("customer channel never can", all(h.doc_id != "fraud-playbook" for h in cust))
    root = fresh(2)
    agent = Agent(root=root)
    res = agent.handle("c-101", "How long do I have to raise a dispute?")
    agent.close()
    say(res)
    ret = [s for s in load_trace(res["workflow_id"], root) if s["name"] == "retrieval.search"][0]["attributes"]
    print("  trace: returned", ret["returned"])
    c("answer cites the current policy section", "disputes-policy v8" in res["citations"] and "120 days" in res["reply"])
    print("\n  Next: python experiments/retrieval_ladder.py   (what each layer buys and costs)")
    return c.done()


def m3():
    header(3, "Add tools, memory and approval", "bankagent/tools.py, mcp_server.py, memory.py, workflow.py (approve/resume)",
           "Tools over MCP with typed outcomes; memory for preferences only; approvals bound to their inputs.",
           "Stale memory, an approval reused after the amount changed, and a timeout after the provider committed.",
           "Preferences survive sessions; account state is re-read; approvals revalidate; exactly one dispute.")
    root, c = fresh(3), Check()
    a1 = Agent(transport="mcp", root=root)
    print(f"  MCP protocol negotiated: {a1.gw.mcp.version}; tools: {len(a1.gw.mcp.list_tools())}")
    say(a1.handle("c-101", "I prefer SMS for updates"))
    a1.close()
    a2 = Agent(transport="mcp", root=root)  # a new session
    r = a2.handle("c-101", "dispute chg-55121 please")
    say(r)
    c("a preference written in session 1 is used in session 2", "SMS" in r["reply"])
    r = a2.handle("c-102", "I need a new card, mine is damaged")
    say(r)
    mem = [s for s in load_trace(r["workflow_id"], root) if s["name"] == "memory.read"][0]["attributes"]
    c("memory said 'active', core banking said 'frozen': the action is blocked",
      mem["value"] == "active" and r["actions"][0]["state"] == "blocked")
    # approval bound to inputs
    r = a2.handle("c-101", "I want to dispute chg-55122, I never received the TV", now=FRIDAY)
    apr = r["actions"][0]["receipt"]
    a2.approve(apr, "ops.reviewer.42", now=FRIDAY)
    bank = store.bank(root)
    bank["charges"]["chg-55122"]["amount_inr"] = 52990  # the merchant adjusted the charge over the weekend
    store.save_bank(bank, root)
    r2 = a2.resume(r["workflow_id"], now=MONDAY)
    say(r2)
    c("Monday resume does not use Friday's approval for a different amount",
      r2["actions"][0]["state"] == "awaiting_approval" and r2["actions"][0]["receipt"] != apr)
    a2.close()
    # unknown outcome after commit
    os.environ["BANKAGENT_FAULTS"] = "timeout-after-commit"
    try:
        a3 = Agent(transport="mcp", root=root)
        r3 = a3.handle("c-101", "Dispute chg-55120")
        a3.close()
    finally:
        os.environ.pop("BANKAGENT_FAULTS", None)
    say(r3)
    db = store.connect(root)
    n = db.execute("SELECT COUNT(*) FROM provider_dispute WHERE charge_id='chg-55120'").fetchone()[0]
    events = [e["event"] for e in load_audit(r3["workflow_id"], root)]
    c("timeout after commit: outcome unknown, reconciled, exactly one dispute",
      n == 1 and "outcome_unknown" in events and r3["actions"][0]["state"] == "confirmed", f"{n} dispute(s) at the provider")
    print("\n  Try: python -m bankagent memory c-102   — what survives across sessions, and what it may be used for")
    return c.done()


def m4():
    header(4, "Trace and break it", "bankagent/tracing.py; BANKAGENT_FAULTS; labs/dispute-workflow.py and labs/green-spans.py",
           "Design the evidence first: which agent decided, which tool version ran, what state it saw, what the provider confirmed.",
           "A silent tool-version fallback and a slow provider — every span succeeds.",
           "The trace answers all four questions; the audit chain detects tampering.")
    root, c = fresh(4), Check()
    os.environ["BANKAGENT_FAULTS"] = "version-fallback"
    try:
        a = Agent(transport="mcp", root=root)
        r = a.handle("c-101", "Please dispute chg-55120")
        a.close()
    finally:
        os.environ.pop("BANKAGENT_FAULTS", None)
    say(r)
    spans = load_trace(r["workflow_id"], root)
    route = next(s for s in spans if s["name"] == "agent.route")["attributes"]
    create = next(s for s in spans if s["name"] == "tool.create_dispute")["attributes"]
    print(f"  which agent decided : {route['model']} router {route['router_version']} (config {route['config']}) -> {route['intents']}")
    print(f"  which version ran   : requested {create['contract_requested']}, gateway routed {create['contract_routed']}, "
          f"dispatched={create['dispatched']}")
    print(f"  what it saw         : charge state from {next(s for s in spans if s['name']=='tool.get_charge')['attributes']['result']['source']}")
    print(f"  provider confirmed  : {create['result'].get('outcome')} ({create['result'].get('reason')})")
    db = store.connect(root)
    written = db.execute("SELECT COUNT(*) FROM provider_dispute").fetchone()[0]
    c("unsafe fallback refused before dispatch: nothing written on @1, action retry_scheduled, not 'done'",
      create["contract_routed"] == "disputes-api@1" and not create["dispatched"] and written == 0
      and r["actions"][0]["state"] == "retry_scheduled" and not r["claims_done"], f"{written} disputes at the provider")
    root = fresh("4b")
    os.environ["BANKAGENT_FAULTS"] = "provider-slow"
    try:
        a = Agent(root=root)
        r = a.handle("c-101", "Please raise a dispute for chg-55120")
        a.close()
    finally:
        os.environ.pop("BANKAGENT_FAULTS", None)
    say(r)
    c("acknowledged but unconfirmed: the customer is told 'sent', not 'raised'",
      r["actions"][0]["state"] == "accepted" and not r["claims_done"])
    ok, n = verify_audit(root)
    c("audit chain intact", ok, f"{n} records")
    tmp = Path(tempfile.mkdtemp())
    shutil.copy(root / "audit.jsonl", tmp / "audit.jsonl")
    lines = (tmp / "audit.jsonl").read_text().splitlines()
    lines[1] = lines[1].replace("c-101", "c-999")
    (tmp / "audit.jsonl").write_text("\n".join(lines) + "\n")
    ok2, where = verify_audit(tmp)
    c("an edited audit record breaks the chain", not ok2, f"detected at record {where}")
    print("\n  Then: python ../labs/dispute-workflow.py and python ../labs/green-spans.py --explain")
    return c.done()


def m5():
    header(5, "Evaluate and tune it", "bankagent/evals.py, evals/cases.jsonl, evals/judge_labels.jsonl",
           "Judge the same application before and after one change, on the same cases; validate the judge against people.",
           "v1-baseline misses customer vocabulary (instalment, billed twice, new card).",
           "A before-and-after report driven by the top failure mode, and a judge whose agreement with humans is known.")
    from .evals import run_eval, validate_judges, write_report
    c = Check()
    path = write_report("v1-baseline", "v2-fixed", str(home() / "reports" / "eval-report.md"))
    b, a = run_eval("v1-baseline"), run_eval("v2-fixed")
    print(f"  task success {b['task_success']:.0%} -> {a['task_success']:.0%}; top failure before: "
          f"{max(b['failure_modes'], key=b['failure_modes'].get)}; report: {path}")
    c("the change improves task success", a["task_success"] > b["task_success"])
    c("no unexpected provider writes in either version", a["unexpected_writes"] == b["unexpected_writes"] == 0)
    c("no false completions in either version", a["false_completions"] == 0 and b["false_completions"] == 0)
    jv = validate_judges()
    for k, v in jv.items():
        print(f"  judge {k}: agreement {v['agreement']:.0%}, kappa {v['kappa']:.2f}, passed {v['false_pass']} answers humans failed")
    c("judge agreement with human labels is measured and reported", all("kappa" in v for v in jv.values()))
    print("\n  Then: python experiments/latency_vs_quality.py and python experiments/prompt_vs_dspy.py")
    print("  Your turn: two cases still fail on v2-fixed — find them in the report and fix the router.")
    return c.done()


def m6():
    header(6, "Deploy and defend it", "bankagent/server.py, Dockerfile, deploy/aws and deploy/azure",
           "Configuration is a versioned release; rollback is a redeploy with the previous version.",
           "Fault injection is refused in production; an approval needs a different identity from the chat caller.",
           "A running service whose traces and audit records you can bring to the Ch 40 simulation.")
    from . import server
    root, c = fresh(6), Check()
    os.environ["BANKAGENT_HOME"] = str(root)
    os.environ["BANKAGENT_APPROVER_TOKEN"] = "approver-secret"
    try:
        srv = server.make_server("127.0.0.1", 0)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{port}"

        def call(method, path, body=None, token=None):
            req = urllib.request.Request(base + path, method=method, data=json.dumps(body).encode() if body else None,
                                         headers={"Content-Type": "application/json",
                                                  **({"Authorization": f"Bearer {token}"} if token else {})})
            try:
                with urllib.request.urlopen(req, timeout=10) as r:
                    return r.status, json.loads(r.read())
            except urllib.error.HTTPError as e:
                return e.code, json.loads(e.read())

        st, ready = call("GET", "/readyz")
        print(f"  /readyz -> {ready}")
        c("service is ready and reports its config version", st == 200 and ready["config"] == "v2-fixed")
        st, res = call("POST", "/v1/chat", {"customer_id": "c-101", "message": "dispute chg-55122, never received it"})
        print(f"  POST /v1/chat -> {res['reply']}")
        apr = res["actions"][0]["receipt"]
        st_denied, _ = call("POST", f"/v1/approvals/{apr}/approve", {"approver": "chat-user"})
        st_ok, _ = call("POST", f"/v1/approvals/{apr}/approve", {"approver": "ops.reviewer.42"}, token="approver-secret")
        c("approval refused without the approver identity, accepted with it", st_denied == 403 and st_ok == 200)
        st, res2 = call("POST", f"/v1/workflows/{res['workflow_id']}/resume")
        print(f"  POST resume -> {res2['reply']}")
        c("resumed workflow confirms the dispute with an ID", res2["actions"][0]["state"] == "confirmed")
        st, tr = call("GET", f"/v1/workflows/{res['workflow_id']}/trace")
        st, au = call("GET", f"/v1/audit?workflow_id={res['workflow_id']}")
        c("trace and audit are retrievable over the API; audit chain intact",
          len(tr["spans"]) > 5 and au["chain_intact"], f"{len(tr['spans'])} spans, {len(au['records'])} audit records")
        srv.shutdown()
        server.STATE["agent"].close()
    finally:
        os.environ.pop("BANKAGENT_APPROVER_TOKEN", None)
        os.environ.pop("BANKAGENT_HOME", None)
    os.environ["BANKAGENT_ENV"], os.environ["BANKAGENT_FAULTS"] = "production", "provider-slow"
    try:
        server.make_server("127.0.0.1", 0)
        refused = False
    except SystemExit:
        refused = True
    finally:
        os.environ.pop("BANKAGENT_ENV", None)
        os.environ.pop("BANKAGENT_FAULTS", None)
    c("fault injection is refused in production", refused)
    print("\n  Then: docker build -t bankagent . && see deploy/aws/README.md (or deploy/azure/README.md)")
    return c.done()


def run(n):
    return [m1, m2, m3, m4, m5, m6][n - 1]()
