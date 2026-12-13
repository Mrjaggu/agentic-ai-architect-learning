"""The tool gateway: one way for the agent to reach tools, whatever the transport.

transport="mcp"        spawn the MCP server and speak JSON-RPC over stdio (the real boundary)
transport="inprocess"  call the same ToolServer directly (fast, for evaluation runs)

Either way the gateway measures time, records the contract version requested and executed,
and refuses unsafe version fallbacks (Ch 13 §3c).
"""
import json
import os
import subprocess
import sys
import time

from .config import SAFE_FALLBACKS, TOOL_CONTRACTS, home
from .tools import TOOL_SPECS, ToolServer, ToolTimeout


class MCPClient:
    def __init__(self, root=None, env=None):
        env = dict(env or os.environ)
        env["BANKAGENT_HOME"] = str(root or home())  # the server must see the same state as the agent
        self.proc = subprocess.Popen([sys.executable, "-m", "bankagent.mcp_server"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, text=True, env=env,
                                     cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.n = 0
        discover = self.request("server/discover", {})
        versions = discover.get("result", {}).get("supportedVersions", [])
        if "2026-07-28" in versions:
            self.version = "2026-07-28"
        else:
            self.version = self.request("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                                       "clientInfo": {"name": "bankagent", "version": "1.0"}})["result"]["protocolVersion"]
            self.notify("notifications/initialized")

    def request(self, method, params):
        self.n += 1
        if getattr(self, "version", None) == "2026-07-28":
            params = dict(params, _meta={"io.modelcontextprotocol/protocolVersion": self.version})
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def notify(self, method):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n")
        self.proc.stdin.flush()

    def list_tools(self):
        return self.request("tools/list", {})["result"]["tools"]

    def call(self, name, args):
        res = self.request("tools/call", {"name": name, "arguments": args})["result"]
        data = res["structuredContent"]
        if data.get("outcome") == "unknown":
            raise ToolTimeout(data.get("detail", "timeout"))
        return data

    def close(self):
        if self.proc.poll() is None:
            self.proc.stdin.close()
            self.proc.wait(timeout=5)
        self.proc.stdout.close()


class Gateway:
    def __init__(self, transport="inprocess", root=None):
        self.transport = transport
        self.mcp = MCPClient(root) if transport == "mcp" else None
        self.local = ToolServer(root) if transport == "inprocess" else None

    def route_version(self, requested):
        """Which version the gateway would dispatch to. In a real gateway this comes from health checks."""
        faults = set(f for f in os.environ.get("BANKAGENT_FAULTS", "").split(",") if f)
        if requested == "disputes-api@2" and "version-fallback" in faults:
            return "disputes-api@1"
        return requested

    def call(self, name, args):
        t0 = time.perf_counter()
        spec = TOOL_SPECS[name]
        requested = spec["contract"]
        routed = self.route_version(requested)
        if routed != requested and (requested, routed) not in SAFE_FALLBACKS:
            # Refuse BEFORE dispatch: nothing is written on a contract the caller didn't ask for.
            dropped = sorted(set(TOOL_CONTRACTS[requested]["required"]) - set(TOOL_CONTRACTS[routed]["required"]))
            result = {"outcome": "contract_mismatch", "reason": "CONTRACT_MISMATCH", "dropped_fields": dropped,
                      "retryable": True, "valid_next": ["retry_on_requested_version", "escalate"]}
            meta = {"tool": name, "access": spec["access"], "transport": self.transport,
                    "ms": round((time.perf_counter() - t0) * 1000, 2), "contract_requested": requested,
                    "contract_routed": routed, "contract_executed": None, "dispatched": False, "error": None,
                    "protocol_version": self.mcp.version if self.mcp else None}
            return result, meta
        if name == "create_dispute":
            args = dict(args, contract=routed)
        try:
            result = (self.mcp or self.local).call(name, args)
            error = None
        except ToolTimeout as exc:
            result, error = {"outcome": "unknown", "reason": "TIMEOUT"}, str(exc)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        executed = (result.get("contract") or {}).get("executed") if isinstance(result.get("contract"), dict) \
            else result.get("contract", requested)
        meta = {"tool": name, "access": spec["access"], "transport": self.transport, "ms": ms,
                "contract_requested": requested, "contract_routed": routed,
                "contract_executed": executed or requested, "dispatched": True, "error": error,
                "protocol_version": self.mcp.version if self.mcp else None}
        if executed and executed != requested and (requested, executed) not in SAFE_FALLBACKS \
                and requested in TOOL_CONTRACTS:
            dropped = sorted(set(TOOL_CONTRACTS[requested]["required"]) - set(TOOL_CONTRACTS[executed]["required"]))
            result = dict(result, outcome="contract_mismatch", reason="CONTRACT_MISMATCH", dropped_fields=dropped,
                          retryable=True, valid_next=["retry_on_requested_version", "escalate"])
        return result, meta

    def close(self):
        if self.mcp:
            self.mcp.close()
        if self.local:
            self.local.db.close()
