"""Shared inputs and scoring for the 2026-10-11 knowledge discovery tests.

The 33 questions and their frozen expected articles come from the 10/7 test
(evaluation/field-tests-20261007, answers frozen 04:50 that day). The copy with
customer wording lives only in the ignored runtime directory.
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / ".runtime/knowledge-discovery-20261011"
CATALOG = ROOT / "knowledge-source/guides/全库目录.md"
QUICK = ROOT / "knowledge-source/guides/现场速查.md"
CURRENT = ROOT / "knowledge-source/current"


def queries():
    return json.loads((PRIVATE / "queries.json").read_text(encoding="utf-8"))["queries"]


def article_titles():
    return sorted(p.stem for p in CURRENT.glob("*/*.md"))


def group(q):
    if q["source"] != "模拟":
        return "9/7原话"
    n = len(q["expected"])
    return "模拟·窄" if n <= 3 else ("模拟·中" if n <= 6 else "模拟·宽")


def recall(picks, expected):
    expected = set(expected)
    return len(expected & set(picks)) / len(expected) if expected else None


def score(method_picks, label):
    """method_picks: {qid: [article titles in rank order]} -> summary rows."""
    rows, by_group = {}, {}
    for q in queries():
        if not q["expected"] or q["id"] not in method_picks:
            continue
        picks = method_picks[q["id"]]
        r = recall(picks, q["expected"])
        rows[q["id"]] = {"recall": round(r, 3), "candidates": len(picks),
                         "missed": sorted(set(q["expected"]) - set(picks))}
        by_group.setdefault(group(q), []).append((r, len(picks)))
    summary = {"method": label}
    allr = [v["recall"] for v in rows.values()]
    summary["全部"] = f"{statistics.mean(allr):.1%} ({len(allr)}题, 平均候选{statistics.mean(v['candidates'] for v in rows.values()):.1f})"
    for g in ("9/7原话", "模拟·窄", "模拟·中", "模拟·宽"):
        if g in by_group:
            vals = by_group[g]
            summary[g] = f"{statistics.mean(r for r, _ in vals):.1%} ({len(vals)}题)"
    return summary, rows
