"""A minimal MCP server over stdio, exposing the bank's tools (Milestone 3).

It implements the subset of the Model Context Protocol this course needs, by hand, so you can
read every line: newline-delimited JSON-RPC 2.0 on stdin/stdout; `initialize` (handshake-based
revisions, 2025-11-25), `server/discover` and per-request `_meta` protocol versions (2026-07-28),
`tools/list` and `tools/call`. For production, use an official MCP SDK behind a gateway (Ch 14).

    python -m bankagent.mcp_server          # then speak JSON-RPC on stdin
"""
import json
import sys

from .tools import TOOL_SPECS, ToolServer, ToolTimeout

SUPPORTED = ["2026-07-28", "2025-11-25"]
SERVER_INFO = {"name": "bank-tools", "version": "1.0.0"}
TYPES = {"string": {"type": "string"}, "array": {"type": "array", "items": {"type": "string"}}}


def tool_list():
    out = []
    for name, spec in TOOL_SPECS.items():
        required = [p for p in spec["params"] if p != "evidence_ids"]
        out.append({"name": name, "description": spec["description"],
                    "inputSchema": {"type": "object", "properties": {p: TYPES[t] for p, t in spec["params"].items()},
                                    "required": required},
                    "annotations": {"readOnlyHint": spec["access"] == "read",
                                    "destructiveHint": False, "idempotentHint": spec["access"] == "read"},
                    "_meta": {"contract": spec["contract"]}})
    return out


def handle(server, msg):
    method, params, mid = msg.get("method"), msg.get("params") or {}, msg.get("id")
    version = (params.get("_meta") or {}).get("io.modelcontextprotocol/protocolVersion")
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {"protocolVersion": asked if asked in SUPPORTED else "2025-11-25",
                  "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}
    elif method == "server/discover":
        result = {"supportedVersions": SUPPORTED, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}
    elif method == "tools/list":
        result = {"tools": tool_list()}
    elif method == "tools/call":
        try:
            data = server.call(params["name"], params.get("arguments") or {})
            is_error = data.get("outcome") == "rejected"
        except ToolTimeout as exc:
            data, is_error = {"outcome": "unknown", "reason": "TIMEOUT", "detail": str(exc)}, True
        result = {"content": [{"type": "text", "text": json.dumps(data)}], "structuredContent": data,
                  "isError": is_error}
    elif method and method.startswith("notifications/"):
        return None
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    if version == "2026-07-28":
        result["resultType"] = "complete"
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main():
    server = ToolServer()
    for line in sys.stdin:
        if not line.strip():
            continue
        reply = handle(server, json.loads(line))
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
