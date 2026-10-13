"""T1: customer wording searched once through the native MCP search (hybrid).

Same tool and knowledge base the Codex windows use (no rerank on this path).
Raw hits go to the ignored runtime directory; only scores are summarised here.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "field-tests-20261007"))
from common import PRIVATE, queries, score  # noqa: E402
from wk_client import WeKnora  # noqa: E402


def articles(hits):
    seen = []
    for h in hits:
        if h["title"] and h["title"] not in seen:
            seen.append(h["title"])
    return seen


def main():
    wk = WeKnora()
    raw = {}
    try:
        for q in queries():
            raw[q["id"]] = {"limit10": wk.search(q["text"], limit=10), "limit30": wk.search(q["text"], limit=30)}
    finally:
        wk.close()
    (PRIVATE / "t1_raw_search.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1))
    out = {}
    for k in ("limit10", "limit30"):
        picks = {qid: articles(v[k]["hits"]) for qid, v in raw.items()}
        summary, rows = score(picks, f"T1 原话检索 前{k[5:]}条")
        out[k] = {"summary": summary, "per_question": rows}
        print(json.dumps(summary, ensure_ascii=False))
    (PRIVATE / "t1_scores.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
