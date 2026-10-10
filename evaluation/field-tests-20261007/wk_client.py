"""Minimal MCP client for the project's WeKnora bridge (tools/weknora_mcp_stdio.py).

Uses the same native tools as Codex; credentials stay inside the bridge.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB_ID = "1fac771e-f5c9-4b2c-8c09-231808f7ae41"


class WeKnora:
    def __init__(self):
        self.proc = subprocess.Popen(
            [sys.executable, str(ROOT / "tools/weknora_mcp_stdio.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1, cwd=str(ROOT),
        )
        self.next_id = 0
        self.call("initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "field-tests-20261007", "version": "1"},
        })
        self.notify("notifications/initialized")

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def call(self, method, params):
        self.next_id += 1
        msg = {"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params}
        self.proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("bridge closed: " + self.proc.stderr.read()[-300:])
            data = json.loads(line)
            if data.get("id") == self.next_id:
                if "error" in data:
                    raise RuntimeError(json.dumps(data["error"], ensure_ascii=False))
                return data["result"]

    def tool(self, name, arguments):
        started = time.perf_counter()
        result = self.call("tools/call", {"name": name, "arguments": arguments})
        return result, round(time.perf_counter() - started, 3)

    def search(self, query, limit=10, mode="hybrid"):
        result, seconds = self.tool("search_knowledge", {
            "knowledge_base_ids": [KB_ID], "query": query, "mode": mode, "limit": limit,
        })
        sc = result.get("structuredContent") or {}
        hits = [{
            "rank": i + 1,
            "title": (r.get("knowledge_title") or "").removesuffix(".md"),
            "knowledge_id": r.get("knowledge_id"),
            "chunk_index": r.get("chunk_index"),
            "score": r.get("score"),
        } for i, r in enumerate(sc.get("results") or [])]
        return {"query": query, "limit": limit, "mode": sc.get("mode", mode),
                "requested_mode": sc.get("requested_mode"), "count": sc.get("count"),
                "seconds": seconds, "hits": hits, "is_error": result.get("isError", False)}

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()


if __name__ == "__main__":
    wk = WeKnora()
    tools = wk.call("tools/list", {})
    print([t["name"] for t in tools.get("tools", [])])
    probe = wk.search("记录核对与差异调查", limit=5)
    print(json.dumps({k: probe[k] for k in ("mode", "count", "seconds")}, ensure_ascii=False),
          [h["title"] for h in probe["hits"]])
    wk.close()
