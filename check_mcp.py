"""Automatic MCP check: start mcp_server.py, send initialize + tools/list
+ ping, verify the 3 tools come back. Used by run_all.bat / run_all.sh.
Stdlib only. Exit code 0 = OK, 1 = problem.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUESTS = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 3, "method": "ping"},
]
EXPECTED_TOOLS = {"analyze_skill_gap", "search_questions", "score_answer"}


def main() -> int:
    payload = "\n".join(json.dumps(r) for r in REQUESTS) + "\n"
    try:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "mcp_server.py")],
            input=payload, capture_output=True, text=True, timeout=30,
            cwd=str(ROOT),
        )
    except subprocess.TimeoutExpired:
        print("MCP check FAILED: server did not answer in 30 seconds.")
        return 1
    replies = {}
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            print(f"MCP check FAILED: non-JSON reply: {line[:120]}")
            return 1
        if "id" in msg:
            replies[msg["id"]] = msg
    if 1 not in replies or "result" not in replies[1]:
        print("MCP check FAILED: no initialize result.")
        return 1
    tools = {t.get("name") for t in
             replies.get(2, {}).get("result", {}).get("tools", [])}
    if tools != EXPECTED_TOOLS:
        print(f"MCP check FAILED: tools = {sorted(tools)}, "
              f"expected {sorted(EXPECTED_TOOLS)}")
        return 1
    if 3 not in replies:
        print("MCP check FAILED: no ping reply.")
        return 1
    server = replies[1]["result"].get("serverInfo", {})
    print(f"MCP check OK: {server.get('name')} "
          f"v{server.get('version')}, tools: {', '.join(sorted(tools))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
