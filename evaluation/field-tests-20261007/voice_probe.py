"""Read-only probe of a Voice QIMI conversation MCP binary: tools and current status.

Usage: python3 voice_probe.py <path-to-voice-qimi-binary> [session_id]
Only calls conversation_get_status (and read_delta when a session id is given).
"""
import json
import subprocess
import sys


def rpc(proc, msg_id, method, params):
    proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params}) + "\n")
    proc.stdin.flush()
    while True:
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("server closed: " + proc.stderr.read()[-300:])
        data = json.loads(line)
        if data.get("id") == msg_id:
            return data


def main():
    binary = sys.argv[1]
    session = sys.argv[2] if len(sys.argv) > 2 else None
    proc = subprocess.Popen([binary, "mcp", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, bufsize=1)
    try:
        init = rpc(proc, 1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                          "clientInfo": {"name": "field-tests-probe", "version": "1"}})
        print("server:", init.get("result", {}).get("serverInfo"))
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()
        tools = rpc(proc, 2, "tools/list", {})
        print("tools:", [t["name"] for t in tools.get("result", {}).get("tools", [])])
        args = {"session_id": session} if session else {}
        status = rpc(proc, 3, "tools/call", {"name": "conversation_get_status", "arguments": args})
        result = status.get("result", {})
        print("status:", json.dumps(result.get("structuredContent") or result.get("content"), ensure_ascii=False)[:900])
        if session:
            delta = rpc(proc, 4, "tools/call", {"name": "conversation_read_delta",
                                               "arguments": {"session_id": session, "after_revision": 0, "wait_ms": 0}})
            r = delta.get("result", {})
            print("delta:", json.dumps(r.get("structuredContent") or r.get("content"), ensure_ascii=False)[:900])
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)


if __name__ == "__main__":
    main()
