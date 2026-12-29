"""Real MCP (Model Context Protocol) server over stdio — JSON-RPC 2.0.

Implements the MCP lifecycle an MCP client (Claude Desktop, Cursor, etc.)
expects: initialize -> notifications/initialized -> tools/list -> tools/call,
plus ping. Tools are the same handlers as backend/mcp_tools.py.

Run:  python3 mcp_server.py        (speaks newline-delimited JSON on stdio)
Client config example:
  {"mcpServers": {"interview-copilot": {
      "command": "python3", "args": ["/path/to/mcp_server.py"]}}}
Stdlib only. Logs go to stderr so stdout stays pure JSON-RPC.
"""
import json
import sys

from backend.mcp_tools import TOOLS, call_tool

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "interview-copilot", "version": "1.0.0"}


def handle(msg: dict) -> dict | None:
    method, mid = msg.get("method", ""), msg.get("id")
    params = msg.get("params") or {}

    def result(payload):
        return {"jsonrpc": "2.0", "id": mid, "result": payload}

    def error(code, message):
        return {"jsonrpc": "2.0", "id": mid,
                "error": {"code": code, "message": message}}

    if method == "initialize":
        return result({"protocolVersion": PROTOCOL_VERSION,
                       "capabilities": {"tools": {}},
                       "serverInfo": SERVER_INFO})
    if method.startswith("notifications/"):
        return None  # notifications get no response
    if method == "ping":
        return result({})
    if method == "tools/list":
        return result({"tools": TOOLS})
    if method == "tools/call":
        name = params.get("name", "")
        if name not in {t["name"] for t in TOOLS}:
            return error(-32602, f"unknown tool: {name}")
        try:
            out = call_tool(name, params.get("arguments") or {})
        except Exception as exc:  # tool errors are results, not crashes
            return result({"content": [{"type": "text", "text": str(exc)}],
                           "isError": True})
        return result({"content": [{"type": "text",
                                     "text": json.dumps(out)}],
                       "isError": "error" in out})
    if mid is None:
        return None
    return error(-32601, f"method not found: {method}")


def main() -> None:
    print("interview-copilot MCP server ready (stdio)", file=sys.stderr)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
