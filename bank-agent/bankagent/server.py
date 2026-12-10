"""Milestone 6 — the agent as a service (standard library HTTP, one process, JSON logs to stdout).

    python -m bankagent serve --port 8080

    GET  /healthz                              liveness
    GET  /readyz                               readiness: data loaded, config version, tool transport
    POST /v1/chat                              {"customer_id": "c-101", "message": "..."}
    POST /v1/approvals/{approval_id}/approve   {"approver": "ops.reviewer.42"}   (approver token)
    POST /v1/workflows/{workflow_id}/resume
    GET  /v1/workflows/{workflow_id}/trace
    GET  /v1/audit?workflow_id=wf-0001         records plus a hash-chain check

Configuration comes from the environment, so a rollback is a redeploy with the previous value:
  BANKAGENT_CONFIG          config version (v2-fixed by default; v1-baseline is the previous release)
  BANKAGENT_API_TOKEN       if set, required as a bearer token on /v1/*
  BANKAGENT_APPROVER_TOKEN  if set, required for approvals (a different identity from the chat caller)
  BANKAGENT_FAULTS          fault injection for drills — refused when BANKAGENT_ENV=production
"""
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import __version__, store
from .tracing import load_audit, load_trace, verify_audit
from .workflow import Agent

LOCK = threading.Lock()
STATE = {}


def log(**fields):
    sys.stdout.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **fields}) + "\n")
    sys.stdout.flush()


class Handler(BaseHTTPRequestHandler):
    server_version = "bankagent/" + __version__

    def log_message(self, *args):  # structured logs instead of the default access log
        pass

    def _send(self, code, body):
        data = json.dumps(body, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _auth(self, env_var):
        token = os.environ.get(env_var)
        return not token or self.headers.get("Authorization") == f"Bearer {token}"

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        url = urlparse(self.path)
        parts = url.path.strip("/").split("/")
        if url.path == "/healthz":
            return self._send(200, {"status": "ok"})
        if url.path == "/readyz":
            agent = STATE["agent"]
            return self._send(200, {"ready": True, "version": __version__, "config": agent.config_name,
                                    "tool_transport": agent.gw.transport, "policy_chunks": len(agent.index.chunks),
                                    "model": agent.model.name})
        if not self._auth("BANKAGENT_API_TOKEN"):
            return self._send(401, {"error": "unauthorized"})
        if len(parts) == 4 and parts[:2] == ["v1", "workflows"] and parts[3] == "trace":
            return self._send(200, {"workflow_id": parts[2], "spans": load_trace(parts[2], STATE["agent"].root)})
        if url.path == "/v1/audit":
            wf = parse_qs(url.query).get("workflow_id", [None])[0]
            ok, n = verify_audit(STATE["agent"].root)
            return self._send(200, {"chain_intact": ok, "checked": n, "records": load_audit(wf, STATE["agent"].root)})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        t0 = time.perf_counter()
        parts = urlparse(self.path).path.strip("/").split("/")
        try:
            if parts == ["v1", "chat"]:
                if not self._auth("BANKAGENT_API_TOKEN"):
                    return self._send(401, {"error": "unauthorized"})
                b = self._body()
                if not b.get("customer_id") or not b.get("message"):
                    return self._send(400, {"error": "customer_id and message are required"})
                with LOCK:
                    res = STATE["agent"].handle(b["customer_id"], b["message"], channel=b.get("channel", "customer"))
                log(event="chat", workflow_id=res["workflow_id"], config=res["config"], status=res["status"],
                    intents=res["intents"], claims_done=res["claims_done"],
                    ms=round((time.perf_counter() - t0) * 1000, 1))
                return self._send(200, res)
            if len(parts) == 4 and parts[:2] == ["v1", "approvals"] and parts[3] == "approve":
                if not self._auth("BANKAGENT_APPROVER_TOKEN"):
                    return self._send(403, {"error": "approver token required"})
                b = self._body()
                with LOCK:
                    wf = STATE["agent"].approve(parts[2], b.get("approver", "unknown"))
                log(event="approval", approval_id=parts[2], approver=b.get("approver"), workflow_id=wf)
                return self._send(200, {"approval_id": parts[2], "workflow_id": wf, "next": f"/v1/workflows/{wf}/resume"})
            if len(parts) == 4 and parts[:2] == ["v1", "workflows"] and parts[3] == "resume":
                if not self._auth("BANKAGENT_API_TOKEN"):
                    return self._send(401, {"error": "unauthorized"})
                with LOCK:
                    res = STATE["agent"].resume(parts[2])
                log(event="resume", workflow_id=parts[2], status=res["status"])
                return self._send(200, res)
            return self._send(404, {"error": "not found"})
        except ValueError as exc:
            return self._send(409, {"error": str(exc)})
        except Exception as exc:  # never leak a stack trace to a customer channel
            log(event="error", path=self.path, error=type(exc).__name__, detail=str(exc))
            return self._send(500, {"error": "internal error"})


def make_server(host="0.0.0.0", port=8080):
    if os.environ.get("BANKAGENT_ENV") == "production" and os.environ.get("BANKAGENT_FAULTS"):
        raise SystemExit("Refusing to start: BANKAGENT_FAULTS is set in production")
    from .config import home
    if not (home() / "state.db").exists():
        store.reset()
    STATE["agent"] = Agent(transport=os.environ.get("BANKAGENT_TOOL_TRANSPORT", "inprocess"))
    return ThreadingHTTPServer((host, port), Handler)


def serve(host="0.0.0.0", port=8080):
    srv = make_server(host, port)
    a = STATE["agent"]
    log(event="startup", version=__version__, config=a.config_name, model=a.model.name, port=port,
        tool_transport=a.gw.transport)
    try:
        srv.serve_forever()
    finally:
        a.close()
