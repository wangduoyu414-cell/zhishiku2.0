"""Build the blind-rating pool for the real sentences and score methods against it.

pool: union of every method's picks plus the 10/7 frozen answers, for Q01-Q03
and Q33. After rating (codex_runs.py judge): for each method, coverage of the
"necessary" (2) and "useful or necessary" (>=1) sets, and the share of its picks
the rater found useful, so padding shows up as low precision.

usage: judge_pool.py build | score
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import PRIVATE, article_titles, queries  # noqa: E402

REAL = ("Q01", "Q02", "Q03", "Q33")
RUNS = PRIVATE / "codex"
TITLES = set(article_titles())


def method_picks():
    methods = {}
    t1 = json.loads((PRIVATE / "t1_raw_search.json").read_text())
    methods["T1 原话检索前30条"] = {
        q: list(dict.fromkeys(h["title"] for h in t1[q]["limit30"]["hits"] if h["title"])) for q in REAL}
    t3 = json.loads((PRIVATE / "t3_scores.json").read_text())
    for label in ("原话检索前30条+说法@15",):
        if label in t3:
            methods["T3 " + label] = {}
    for name, label in (("t4_catalog", "T4 现写法+目录"), ("t4_legacy_newcat", "对照 10/7写法+目录"),
                        ("t4r_catalog", "T4r 宁多勿漏+目录"), ("t5v6_nav_topics", "T5 现写法+拆解表+主题页"),
                        ("t5r_nav_topics", "T5r 宁多勿漏+拆解表+主题页"), ("t5r_nav_only", "T5r 宁多勿漏+拆解表")):
        path = RUNS / f"{name}.out.json"
        if path.exists():
            out = json.loads(path.read_text())["items"]
            methods[label] = {it["id"]: [t for t in it.get("concrete", []) + it.get("method", []) if t in TITLES]
                              for it in out if it["id"] in REAL}
    for variant, label in (("catalog", "T6 现场单题·目录"), ("nav", "T6 现场单题·拆解表+主题页")):
        got = {}
        for q in REAL:
            path = RUNS / f"t6_{variant}_{q}.out.json"
            if path.exists():
                it = json.loads(path.read_text())["items"][0]
                got[q] = [t for t in it.get("concrete", []) + it.get("method", []) if t in TITLES]
        if got:
            methods[label] = got
    return {k: v for k, v in methods.items() if v}


def build():
    gold = {q["id"]: q["expected"] for q in queries() if q["id"] in REAL}
    pool = {q: set(gold.get(q, [])) for q in REAL}
    for picks in method_picks().values():
        for q, titles in picks.items():
            pool[q].update(titles)
    out = {q: sorted(v) for q, v in pool.items()}
    (PRIVATE / "judge_pool.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print({q: len(v) for q, v in out.items()})


def score():
    ratings = {}
    for q in REAL:
        r = json.loads((RUNS / f"judge_{q}.out.json").read_text())["ratings"]
        ratings[q] = {x["title"]: x["rating"] for x in r}
    gold = {q["id"]: set(q["expected"]) for q in queries() if q["id"] in REAL}
    print("rated pools:", {q: (len(v), sum(1 for s in v.values() if s == 2), sum(1 for s in v.values() if s >= 1))
                           for q, v in ratings.items()})
    print("10/7 answers rated 0:", {q: sorted(t for t in gold.get(q, ()) if ratings[q].get(t, 0) == 0) for q in REAL})
    rows = {}
    for label, picks in method_picks().items():
        cells = []
        for q in REAL:
            if q not in picks:
                cells.append("-")
                continue
            need = {t for t, s in ratings[q].items() if s == 2}
            useful = {t for t, s in ratings[q].items() if s >= 1}
            p = set(picks[q])
            prec = len(p & useful) / len(p) if p else 0
            cells.append(f"必要{len(p & need)}/{len(need)} 有用{len(p & useful)}/{len(useful)} 挑{len(p)} 精度{prec:.0%}")
        rows[label] = cells
        print(label, "|", " | ".join(cells))
    (PRIVATE / "judge_scores.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"build": build, "score": score}[sys.argv[1]]()
