"""Command line for the Enterprise Banking Agent.

    python -m bankagent reset                         # fresh synthetic bank, memory and logs
    python -m bankagent run "When is my EMI due?" --customer c-101
    python -m bankagent approve apr-0100 --approver ops.reviewer.42
    python -m bankagent resume wf-0003
    python -m bankagent trace wf-0003                 # the spans, as a tree
    python -m bankagent audit [--verify]              # the durable business record
    python -m bankagent memory c-102                  # what survives across sessions
    python -m bankagent tools                         # list tools over MCP
    python -m bankagent milestone 1..6                # each milestone's observable result
    python -m bankagent eval --config v2-fixed        # Milestone 5
    python -m bankagent report --before v1-baseline --after v2-fixed
    python -m bankagent serve --port 8080             # Milestone 6
"""
import argparse
import json
import sys
from datetime import datetime

from . import store
from .config import CONFIGS, home


def show_result(r):
    print(f"\n[{r['workflow_id']}] config={r['config']} intents={r['intents']} status={r['status']}")
    print(f"  reply   : {r['reply']}")
    for a in r["actions"]:
        print(f"  action  : {a['kind']:<16} state={a['state']:<20} receipt={a['receipt']}")
    t = r["timing"]
    sim = " (simulated)" if t["model_simulated"] else ""
    print(f"  timing  : total {t['total_ms']} ms = retrieval {t['retrieval_ms']} + tools {t['tool_ms']} "
          f"+ model {t['model_ms']}{sim} + orchestration")
    print(f"  cost    : INR {r['cost_inr']}  tokens in/out {r['tokens']['in']}/{r['tokens']['out']}")


def show_trace(workflow_id):
    from .tracing import load_trace
    for s in load_trace(workflow_id):
        indent = "" if s["parent"] is None else "  "
        link = f"  link->{s['links'][0]}" if s.get("links") else ""
        attrs = {k: v for k, v in s["attributes"].items() if k not in ("result", "context_items")}
        res = s["attributes"].get("result")
        extra = f"  result={json.dumps(res)[:160]}" if res else ""
        print(f"{indent}{s['span_id']:<14} {s['name']:<26}{link} {json.dumps(attrs, default=str)[:220]}{extra}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="bankagent", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("reset")
    r = sub.add_parser("run"); r.add_argument("message"); r.add_argument("--customer", default="c-101")
    r.add_argument("--channel", default="customer"); r.add_argument("--config"); r.add_argument("--transport", default="mcp")
    r.add_argument("--trace", action="store_true")
    a = sub.add_parser("approve"); a.add_argument("approval_id"); a.add_argument("--approver", default="ops.reviewer.42")
    a.add_argument("--at", help="ISO time of approval (to simulate Friday)")
    rs = sub.add_parser("resume"); rs.add_argument("workflow_id"); rs.add_argument("--at", help="ISO time of resume")
    rs.add_argument("--config")
    t = sub.add_parser("trace"); t.add_argument("workflow_id")
    au = sub.add_parser("audit"); au.add_argument("--verify", action="store_true"); au.add_argument("--workflow")
    m = sub.add_parser("memory"); m.add_argument("customer")
    sub.add_parser("tools")
    ms = sub.add_parser("milestone"); ms.add_argument("n", type=int, choices=range(1, 7))
    e = sub.add_parser("eval"); e.add_argument("--config", default="v2-fixed"); e.add_argument("--judge", default="rubric")
    rp = sub.add_parser("report"); rp.add_argument("--before", default="v1-baseline"); rp.add_argument("--after", default="v2-fixed")
    rp.add_argument("--out", default="reports/eval-report.md")
    sv = sub.add_parser("serve"); sv.add_argument("--port", type=int, default=8080); sv.add_argument("--host", default="0.0.0.0")
    args = p.parse_args(argv)

    if args.cmd == "reset":
        store.reset().close()
        print(f"Fresh synthetic bank in {home()}")
    elif args.cmd == "run":
        from .workflow import Agent
        agent = Agent(args.config, transport=args.transport)
        try:
            res = agent.handle(args.customer, args.message, channel=args.channel)
        finally:
            agent.close()
        show_result(res)
        if args.trace:
            show_trace(res["workflow_id"])
    elif args.cmd == "approve":
        from .workflow import Agent
        agent = Agent()
        wf = agent.approve(args.approval_id, args.approver, datetime.fromisoformat(args.at) if args.at else None)
        agent.close()
        print(f"{args.approval_id} approved by {args.approver}; resume with: python -m bankagent resume {wf}")
    elif args.cmd == "resume":
        from .workflow import Agent
        agent = Agent(args.config)
        try:
            show_result(agent.resume(args.workflow_id, datetime.fromisoformat(args.at) if args.at else None))
        finally:
            agent.close()
    elif args.cmd == "trace":
        show_trace(args.workflow_id)
    elif args.cmd == "audit":
        from .tracing import load_audit, verify_audit
        for rec in load_audit(args.workflow):
            print(json.dumps({k: v for k, v in rec.items() if k not in ("prev",)}, default=str))
        if args.verify:
            ok, n = verify_audit()
            print(f"audit chain: {'intact' if ok else f'BROKEN at line {n}'} ({n} records checked)")
            sys.exit(0 if ok else 1)
    elif args.cmd == "memory":
        from .memory import AUTHORITY, Memory
        for rec in Memory(store.connect()).all(args.customer):
            auth = AUTHORITY.get(rec["key"], "unknown")
            use = "usable for actions" if auth == "memory" else f"conversation only — read {auth} before acting"
            print(f"  {rec['key']:<16} = {rec['value']:<8} written {rec['written_at']}  source: {rec['source']}  ({use})")
    elif args.cmd == "tools":
        from .gateway import MCPClient
        c = MCPClient()
        print(f"MCP protocol version negotiated: {c.version}")
        for tool in c.list_tools():
            ann = "read-only" if tool["annotations"]["readOnlyHint"] else "WRITE"
            print(f"  {tool['name']:<22} {ann:<9} {tool['_meta']['contract']:<16} {tool['description']}")
        c.close()
    elif args.cmd == "milestone":
        from .milestones import run
        sys.exit(run(args.n))
    elif args.cmd == "eval":
        from .evals import run_eval, print_summary
        print_summary(run_eval(args.config, judge=args.judge))
    elif args.cmd == "report":
        from .evals import write_report
        path = write_report(args.before, args.after, args.out)
        print(f"Wrote {path}")
    elif args.cmd == "serve":
        from .server import serve
        serve(args.host, args.port)


if __name__ == "__main__":
    main()
