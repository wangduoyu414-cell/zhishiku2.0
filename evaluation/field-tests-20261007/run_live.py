"""Diagnostic harness: one Voice QIMI recording and one live Codex CLI agent.

Diagnostic CLI only: bind an explicitly selected active recording -> start one
agent -> play the selected replay only after a successful delta read
-> log every agent event and every stable transcript change with arrival time
-> notify the user to stop the recording when the audio ends -> wait for the
agent to finish its wrap-up. The agent runs read-only; nothing in the repo or in
real client records is written by them.

This does not measure desktop visibility, mid-turn steering or saved case data.
"""
import argparse
import json
import subprocess
import sys
import threading
import time
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = None  # selected independently for every run
VOICE_TOOLS = ["conversation_get_status", "conversation_read_delta", "conversation_get_speakers"]

PROMPT = """进入现场快速跟进，先给当前有用的卡片，按需展开。

这是一次模拟拜访测试。我正在用 Voice QIMI 录一段客户交流，会话 ID 是 {sid}。请只读取这个会话：用 voice_qimi_conversations 的 conversation_read_delta 持续读取新增稳定转写，按返回的 next_after_revision_seq 推进；这个工具没有等待参数，没有新内容时可以先等 5 到 10 秒再读。客户出现新的话题、诉求或关键信息时，马上给我一张现场卡片；没有实质变化就继续读取，不必输出。每张卡片第一行写“卡片｜已读到 revision N”。

测试约束：不写任何文件，不修改任何客户档案，也不要读取 .runtime/business-cases 下的客户材料；把对方当作一位事先没有任何准备的新客户。

一直读到会话结束、且没有剩余未读内容为止，中途不要结束本轮。会话结束后，在最后一条消息里收尾：客户说了什么、确认了什么；当前完整参考（方向、排序理由、条件、风险）；下一次交流的问题；需要对方提供的材料清单（联系人身份、材料范围和时间没有来源的写未知）。
"""


class Mcp:
    def __init__(self, binary):
        self.proc = subprocess.Popen([binary, "mcp", "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.n = 0
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "field-tests-live-monitor", "version": "1"}})
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.proc.stdin.flush()

    def rpc(self, method, params):
        self.n += 1
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("Voice MCP closed before replying")
            data = json.loads(line)
            if data.get("id") == self.n:
                if "error" in data:
                    raise RuntimeError("Voice MCP returned an RPC error")
                return data

    def tool(self, name, args):
        result = self.rpc("tools/call", {"name": name, "arguments": args}).get("result", {})
        if result.get("isError"):
            raise RuntimeError("Voice tool failed: " + name)
        return result.get("structuredContent") or json.loads(result["content"][0]["text"])

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def log(fh, kind, **data):
    fh.write(json.dumps({"t": round(time.time(), 3), "type": kind, **data}, ensure_ascii=False) + "\n")
    fh.flush()


def validate_session(session, sid):
    if not session or session.get("session_id") != sid:
        raise ValueError("The selected recording identity did not match")
    if session.get("mode") == "personal_dictation" or session.get("ended_at"):
        raise ValueError("Select an active meeting recording, not dictation/history")
    return session


def successful_read(event, sid):
    item = event.get("item") or {}
    if event.get("type") != "item.completed" or item.get("type") != "mcp_tool_call" \
            or item.get("tool") != "conversation_read_delta" or item.get("error"):
        return False
    arguments = item.get("arguments") or {}
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except ValueError:
            return False
    result = item.get("result") or {}
    if not isinstance(result, dict) or result.get("isError") or result.get("is_error"):
        return False
    payload = result.get("structuredContent") or result.get("structured_content")
    if not isinstance(payload, dict):
        for block in result.get("content", []):
            if block.get("type") == "text":
                try:
                    payload = json.loads(block.get("text", ""))
                except ValueError:
                    continue
                if isinstance(payload, dict):
                    break
    return (isinstance(arguments, dict) and arguments.get("session_id") == sid
            and isinstance(payload, dict) and isinstance(payload.get("segments"), list)
            and payload.get("session_id", sid) == sid
            and isinstance(payload.get("next_after_revision_seq"), int))


def require_ready(ready, process, timeout):
    deadline = time.monotonic() + timeout
    while not ready.is_set():
        if process.poll() is not None:
            raise RuntimeError("Agent exited before a successful recording read")
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Agent was not ready; audio has not been played")
        ready.wait(min(0.25, remaining))


def start_agent(effort, sid, ready, model=None):
    cmd = ["codex", "exec", "-s", "read-only", "-C", str(ROOT),
           "-c", f'model_reasoning_effort="{effort}"', "--json"]
    if model:
        cmd += ["-m", model]
    for tool in VOICE_TOOLS:
        cmd += ["-c", f'mcp_servers.voice_qimi_conversations.tools.{tool}.approval_mode="approve"']
    cmd.append(PROMPT.format(sid=sid))
    events = open(OUT / f"events_{effort}.jsonl", "w", encoding="utf-8")
    stderr = open(OUT / f"stderr_{effort}.txt", "w", encoding="utf-8")
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=stderr,
                            text=True, bufsize=1, cwd=str(ROOT))

    def pump():
        for line in proc.stdout:
            now = round(time.time(), 3)
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                event = {"raw": line.rstrip()}
            events.write(json.dumps({"t": now, "event": event}, ensure_ascii=False) + "\n")
            events.flush()
            if successful_read(event, sid):
                ready.set()
        events.close()

    thread = threading.Thread(target=pump, daemon=True)
    thread.start()
    return proc, thread


def _monitor(mcp, sid, fh, stop):
    cursor, terminal_seen = 0, False
    while not stop.is_set():
        delta = mcp.tool("conversation_read_delta", {"session_id": sid, "after_revision_seq": cursor})
        segments = delta.get("segments") or []
        if segments:
            log(fh, "delta", segments=segments, latest=delta.get("latest_revision_seq"))
        cursor = delta.get("next_after_revision_seq", cursor) or cursor
        status = mcp.tool("conversation_get_status", {"session_id": sid}).get("session") or {}
        if status.get("session_id") != sid:
            log(fh, "source_error", message="selected recording identity changed")
            stop.set()
            return
        if status.get("ended_at") and not delta.get("has_more"):
            if terminal_seen and not segments:
                log(fh, "terminal", session=status)
                return
            terminal_seen = True
        if not segments:
            time.sleep(1)


def monitor(mcp, sid, fh, stop):
    try:
        _monitor(mcp, sid, fh, stop)
    except Exception as error:
        log(fh, "source_error", message=str(error))
        stop.set()


def notify(text):
    subprocess.run(["osascript", "-e", f'display notification "{text}" with title "语音实测"'], check=False)


def main():
    global OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--voice-bin", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--effort", required=True)
    parser.add_argument("--model", help="omit to inherit configured model; verify resolved metadata")
    parser.add_argument("--ready-timeout", type=float, default=180)
    args = parser.parse_args()
    if not args.voice_bin.is_file() or not args.audio.is_file():
        parser.error("Voice binary and replay audio must exist")
    runs = ROOT / ".runtime/field-tests-20261007/runs"
    runs.mkdir(parents=True, exist_ok=True)
    OUT = Path(tempfile.mkdtemp(prefix="cli-", dir=runs))
    fh = open(OUT / "timeline.jsonl", "x", encoding="utf-8")
    mcp, proc, thread, mon = None, None, None, None
    stop = threading.Event()
    try:
        mcp = Mcp(str(args.voice_bin))
        sid = args.session_id
        session = validate_session(mcp.tool("conversation_get_status", {"session_id": sid}).get("session"), sid)
        log(fh, "session_bound", session=session, requested_model=args.model,
            requested_effort=args.effort, host="cli", desktop_visibility="not_measured")
        ready = threading.Event()
        proc, thread = start_agent(args.effort, sid, ready, args.model)
        log(fh, "agent_started", effort=args.effort, pid=proc.pid)
        require_ready(ready, proc, args.ready_timeout)
        validate_session(mcp.tool("conversation_get_status", {"session_id": sid}).get("session"), sid)
        log(fh, "agent_ready", successful_read=True)
        mon = threading.Thread(target=monitor, args=(mcp, sid, fh, stop), daemon=True)
        mon.start()
        log(fh, "audio_start", file=args.audio.name)
        player = subprocess.run(["afplay", str(args.audio)], check=False)
        log(fh, "audio_end", returncode=player.returncode)
        if player.returncode:
            raise RuntimeError("Audio playback failed")
        notify("音频已播放完，请停止本次测试录音")
        mon.join(timeout=900)
        if mon.is_alive() or stop.is_set():
            raise RuntimeError("Recording did not reach a verified end")
        proc.wait(timeout=900)
        log(fh, "agent_finished", effort=args.effort, returncode=proc.returncode)
        return proc.returncode
    except (RuntimeError, ValueError, TimeoutError, subprocess.TimeoutExpired) as error:
        log(fh, "run_failed", error=str(error))
        print(str(error), file=sys.stderr)
        return 1
    finally:
        stop.set()
        if proc is not None and proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=10)
        if thread:
            thread.join(timeout=10)
        if mon and mon.is_alive():
            mon.join(timeout=2)
        if mcp:
            mcp.proc.terminate()
            mcp.proc.wait(timeout=10)
        fh.close()
        print("CLI diagnostic evidence:", OUT)


if __name__ == "__main__":
    raise SystemExit(main())
