"""Score agent-side outputs (T4/T5) and check generated assets for invalid titles."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import PRIVATE, article_titles, score  # noqa: E402

RUNS = PRIVATE / "codex"
TITLES = set(article_titles())


def picks_from(name, parts=("concrete", "method")):
    out = json.loads((RUNS / f"{name}.out.json").read_text())
    picks, invalid = {}, 0
    for it in out["items"]:
        seen = []
        for part in parts:
            for t in it.get(part, []):
                if t not in TITLES:
                    invalid += 1
                elif t not in seen:
                    seen.append(t)
        picks[it["id"]] = seen
    return picks, invalid


def check_assets():
    dec = json.loads((RUNS / "decompose.out.json").read_text())["goals"]
    bad = [t for g in dec for t in g["concrete"] + g["method"] if t not in TITLES]
    print("decomposition goals:", len(dec), "| titles referenced:",
          sum(len(g["concrete"]) + len(g["method"]) for g in dec), "| invalid:", len(bad))
    covered = set()
    for i in range(1, 6):
        for it in json.loads((RUNS / f"phrasings_{i}.out.json").read_text())["items"]:
            if it["title"] in TITLES:
                covered.add(it["title"])
    print("phrasings: articles covered", len(covered), "of", len(TITLES))


def main(names):
    rows = {}
    for name in names:
        for parts, label in ((("concrete", "method"), "全部"), (("concrete",), "仅具体工作")):
            picks, invalid = picks_from(name, parts)
            summary, per_q = score(picks, f"{name} {label}")
            summary["无效标题"] = invalid
            rows[f"{name}:{label}"] = {"summary": summary, "per_question": per_q}
            print(json.dumps(summary, ensure_ascii=False))
    (PRIVATE / "scores_agent.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "assets":
        check_assets()
    else:
        main(sys.argv[1:])
