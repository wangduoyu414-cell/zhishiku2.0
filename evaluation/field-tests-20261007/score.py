"""Score candidate-article recall for methods A, B and C against the frozen answers.

Recall = share of expected articles that appear in a method's candidate set.
Only questions with expected answers are scored (Q33 is recorded, not scored).
"""
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parents[1] / ".runtime/field-tests-20261007"
CATALOG_TITLES = {e["title"] for e in json.loads((RUNTIME / "catalog-entries.json").read_text(encoding="utf-8"))}


def load(name):
    path = RUNTIME / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def docs_from_hits(hits):
    seen = []
    for h in hits:
        if h["title"] and h["title"] not in seen:
            seen.append(h["title"])
    return seen


def main():
    queries = [q for q in json.loads((HERE / "queries.json").read_text(encoding="utf-8"))["queries"]]
    A = load("A_results.json")
    methods = {}
    if A:
        methods["A 原话检索 前10条"] = {q: {"docs": docs_from_hits(r["limit10"]["hits"]), "searches": 1} for q, r in A.items()}
        methods["A 原话检索 前30条"] = {q: {"docs": docs_from_hits(r["limit30"]["hits"]), "searches": 1} for q, r in A.items()}
    for tag in ("medium", "max"):
        B = load(f"B_{tag}_results.json")
        if B:
            methods[f"B 改写后检索（{tag}）"] = {
                q: {"docs": docs_from_hits([h for r in runs for h in r["hits"]]), "searches": len(runs)}
                for q, runs in B.items()}
        C = load(f"codex/out_C_{tag}.json")
        if C:
            picks = {i["id"]: i["picks"] for i in C["items"]}
            methods[f"C 看目录挑选（{tag}）"] = {
                q: {"docs": [p.strip() for p in ps], "searches": 0,
                    "invalid": [p for p in ps if p.strip() not in CATALOG_TITLES]}
                for q, ps in picks.items()}
            if A:
                methods[f"C+A 目录挑选并补一次原话检索（{tag}）"] = {
                    q: {"docs": list(dict.fromkeys([p.strip() for p in ps] + docs_from_hits(A[q]["limit10"]["hits"]))),
                        "searches": 1}
                    for q, ps in picks.items()}

    additions = json.loads((HERE / "audit_additions.json").read_text(encoding="utf-8"))["additions"]
    report = {}
    for label, extra in (("strict", {}), ("lenient", additions)):
        table, per_question = [], {}
        for name, result in methods.items():
            recalls, sizes, full, searches, invalid = [], [], 0, [], 0
            for q in queries:
                if not q["expected"]:
                    continue
                got = result.get(q["id"], {"docs": [], "searches": 0})
                exp = set(q["expected"]) | set(extra.get(q["id"], []))
                hit = exp & set(got["docs"])
                r = len(hit) / len(exp)
                recalls.append(r)
                sizes.append(len(got["docs"]))
                searches.append(got["searches"])
                full += r == 1
                invalid += len(got.get("invalid", []))
                per_question.setdefault(q["id"], {})[name] = {
                    "recall": round(r, 3), "found": sorted(hit), "missed": sorted(exp - hit),
                    "candidates": len(got["docs"])}
            table.append({
                "method": name,
                "mean_recall": round(statistics.mean(recalls), 3),
                "questions_all_found": full,
                "questions_scored": len(recalls),
                "mean_candidates": round(statistics.mean(sizes), 1),
                "mean_searches": round(statistics.mean(searches), 1),
                "invalid_titles": invalid,
            })
        report[label] = {"summary": table, "per_question": per_question}
        print(f"== {label} ==")
        for row in table:
            print(row)
    (RUNTIME / "scores.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
