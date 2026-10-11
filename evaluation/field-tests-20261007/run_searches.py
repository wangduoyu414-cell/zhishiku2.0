"""Run native WeKnora hybrid searches for method A (raw words) or B (Codex rewrites).

A: one search per question with the customer's original words, limit 10 and 30.
B: one search per rewritten query (limit 10), read from a Codex output file.
Raw results go to .runtime/field-tests-20261007/; nothing in the repo is modified.
"""
import json
import sys
from pathlib import Path

from wk_client import WeKnora

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNTIME = ROOT / ".runtime/field-tests-20261007"


def main():
    method = sys.argv[1]
    queries = json.loads((HERE / "queries.json").read_text(encoding="utf-8"))["queries"]
    wk = WeKnora()
    out = {}
    try:
        if method == "A":
            for q in queries:
                out[q["id"]] = {
                    "limit10": wk.search(q["text"], limit=10),
                    "limit30": wk.search(q["text"], limit=30),
                }
                print(q["id"], out[q["id"]]["limit10"]["seconds"], out[q["id"]]["limit30"]["seconds"], flush=True)
            target = RUNTIME / "A_results.json"
        elif method == "B":
            tag = sys.argv[2]  # medium | max
            rewrites = json.loads((RUNTIME / f"codex/out_B_{tag}.json").read_text(encoding="utf-8"))["items"]
            for item in rewrites:
                out[item["id"]] = [wk.search(text, limit=10) for text in item["queries"]]
                print(item["id"], len(item["queries"]), flush=True)
            target = RUNTIME / f"B_{tag}_results.json"
        else:
            raise SystemExit("usage: run_searches.py A | B <medium|max>")
    finally:
        wk.close()
    target.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", target)


if __name__ == "__main__":
    main()
