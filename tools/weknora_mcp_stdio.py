"""Forward the project's scoped WeKnora MCP over local stdio.

The native server owns tools, retrieval, and authorization. This adapter only
avoids the macOS HTTP proxy for the fixed loopback address and preserves native
JSON-RPC results, including structuredContent. No Agent or retrieval logic.
"""
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request
from uuid import UUID


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # The native endpoint needs no redirect. Never forward its token elsewhere.
        return None


def main():
    root = Path(__file__).resolve().parents[1]
    endpoint = json.loads((root / ".runtime/weknora-credentials.json").read_text())["mcp_endpoint"]
    endpoint_id = str(UUID(endpoint["id"]))
    address = "http://127.0.0.1:18080/mcp/" + endpoint_id
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    session_id = None
    protocol_version = "2024-11-05"

    for line in sys.stdin:
        if not line.strip():
            continue
        message = None
        try:
            message = json.loads(line)
            if message.get("jsonrpc") != "2.0" or "method" not in message:
                raise ValueError("Expected a JSON-RPC request or notification")
            headers = {
                "Authorization": "Bearer " + endpoint["token"],
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "MCP-Protocol-Version": protocol_version,
            }
            if session_id:
                headers["Mcp-Session-Id"] = session_id
            req = urllib.request.Request(address, data=line.encode(), headers=headers)
            with opener.open(req, timeout=90) as response:
                session_id = response.headers.get("Mcp-Session-Id", session_id)
                raw = response.read().decode()
            if not raw:
                continue
            if raw.lstrip().startswith("{"):
                results = [json.loads(raw)]
            else:
                results = []
                for event in raw.replace("\r\n", "\n").split("\n\n"):
                    payload = "\n".join(x[5:].lstrip(" ") for x in event.splitlines() if x.startswith("data:"))
                    if payload:
                        results.append(json.loads(payload))
            for result in results:
                if message["method"] == "initialize" and result.get("id") == message.get("id"):
                    protocol_version = result.get("result", {}).get("protocolVersion", protocol_version)
                print(json.dumps(result, ensure_ascii=False), flush=True)
        except Exception as error:
            # Never emit HTTP headers, credential values, or response bodies on errors.
            status = error.code if isinstance(error, urllib.error.HTTPError) else type(error).__name__
            if isinstance(message, dict) and "id" in message:
                print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "error": {
                    "code": -32000, "message": "Local WeKnora transport failed: " + str(status),
                }}), flush=True)
            else:
                print("Local WeKnora notification failed: " + str(status), file=sys.stderr, flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Local WeKnora transport startup failed: " + type(error).__name__, file=sys.stderr)
        sys.exit(1)
