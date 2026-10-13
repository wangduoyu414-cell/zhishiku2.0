"""Offline retrieval tests on the copied index (no change to the live knowledge base).

T2 depth: dense (bge-m3), keyword (character-bigram BM25, close to the SQLite
keyword path) and hybrid (RRF), counting how many expected articles appear in the
top 30 / 100 / 300 chunks. The top-100 figure is the ceiling for any reranker that
reorders 100 candidates.
T3 phrasings: articles ranked by their closest generated customer phrasing,
alone and fused with today's native top-30 search.
candidates: per quick-reference direction, hybrid top sections for topic pages.

usage: offline_retrieval.py t2 | t3 | candidates
"""
import array
import collections
import json
import math
import re
import sys
import urllib.request
from operator import mul
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import PRIVATE, QUICK, queries, score  # noqa: E402

DIM = 1024
OLLAMA = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def embed(texts):
    out = []
    for i in range(0, len(texts), 48):
        body = json.dumps({"model": "bge-m3:latest", "input": texts[i:i + 48]}).encode()
        req = urllib.request.Request("http://127.0.0.1:11434/api/embed", data=body,
                                     headers={"Content-Type": "application/json"})
        for v in json.load(OLLAMA.open(req, timeout=300))["embeddings"]:
            n = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / n for x in v])
    return out


class Index:
    def __init__(self):
        self.chunks = json.loads((PRIVATE / "chunks.json").read_text())
        raw = array.array("f")
        with open(PRIVATE / "chunk_vectors.f32", "rb") as f:
            raw.frombytes(f.read())
        self.vecs = [raw[i * DIM:(i + 1) * DIM] for i in range(len(self.chunks))]
        self.tokens = [self.bigrams(c["text"]) for c in self.chunks]
        self.df = collections.Counter(t for toks in self.tokens for t in set(toks))
        self.avg = sum(len(t) for t in self.tokens) / len(self.tokens)

    @staticmethod
    def bigrams(text):
        out = []
        for run in re.findall(r"[一-鿿]+|[A-Za-z0-9]+", text):
            if re.match(r"[A-Za-z0-9]", run):
                out.append(run.lower())
            elif len(run) == 1:
                out.append(run)
            else:
                out.extend(run[i:i + 2] for i in range(len(run) - 1))
        return out

    def dense(self, qvec, k):
        scores = [sum(map(mul, qvec, v)) for v in self.vecs]
        return sorted(range(len(scores)), key=scores.__getitem__, reverse=True)[:k]

    def bm25(self, query, k, k1=1.2, b=0.75):
        n = len(self.tokens)
        q = set(self.bigrams(query))
        scores = collections.defaultdict(float)
        for i, toks in enumerate(self.tokens):
            tf = collections.Counter(t for t in toks if t in q)
            if not tf:
                continue
            for t, f in tf.items():
                idf = math.log(1 + (n - self.df[t] + 0.5) / (self.df[t] + 0.5))
                scores[i] += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len(toks) / self.avg))
        return sorted(scores, key=scores.get, reverse=True)[:k]

    @staticmethod
    def rrf(*rankings, k=60, depth=300):
        fused = collections.defaultdict(float)
        for ranking in rankings:
            for r, i in enumerate(ranking[:depth]):
                fused[i] += 1 / (k + r + 1)
        return sorted(fused, key=fused.get, reverse=True)

    def articles(self, ranking, n):
        seen = []
        for i in ranking[:n]:
            a = self.chunks[i]["article"]
            if a not in seen:
                seen.append(a)
        return seen


def t2():
    idx = Index()
    qs = [q for q in queries()]
    qvecs = embed([q["text"] for q in qs])
    picks = collections.defaultdict(dict)
    for q, qv in zip(qs, qvecs):
        dense = idx.dense(qv, 300)
        kw = idx.bm25(q["text"], 300)
        hybrid = Index.rrf(dense, kw)
        for name, ranking in (("dense", dense), ("keyword", kw), ("hybrid", hybrid)):
            for n in (30, 100, 300):
                picks[f"{name}@{n}"][q["id"]] = idx.articles(ranking, n)
    out = {}
    for label, p in picks.items():
        summary, rows = score(p, label)
        out[label] = {"summary": summary, "per_question": rows}
        print(json.dumps(summary, ensure_ascii=False))
    (PRIVATE / "t2_scores.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


def load_phrasings():
    rows = []
    for i in range(1, 6):
        for it in json.loads((PRIVATE / f"codex/phrasings_{i}.out.json").read_text())["items"]:
            for p in it["phrasings"]:
                rows.append((it["title"], p))
    return rows


def t3():
    rows = load_phrasings()
    cache = PRIVATE / "phrasing_vectors.json"
    if cache.exists():
        pvecs = json.loads(cache.read_text())
    else:
        pvecs = embed([p for _, p in rows])
        cache.write_text(json.dumps(pvecs))
    qs = queries()
    qvecs = embed([q["text"] for q in qs])
    native = json.loads((PRIVATE / "t1_raw_search.json").read_text())
    picks = collections.defaultdict(dict)
    for q, qv in zip(qs, qvecs):
        best = {}
        for (title, _), pv in zip(rows, pvecs):
            s = sum(map(mul, qv, pv))
            if s > best.get(title, -1):
                best[title] = s
        ranked = sorted(best, key=best.get, reverse=True)
        native30 = []
        for h in native[q["id"]]["limit30"]["hits"]:
            if h["title"] and h["title"] not in native30:
                native30.append(h["title"])
        for k in (5, 10, 15, 20):
            picks[f"说法@{k}"][q["id"]] = ranked[:k]
            union = list(native30)
            for t in ranked[:k]:
                if t not in union:
                    union.append(t)
            picks[f"原话检索前30条+说法@{k}"][q["id"]] = union
    out = {}
    for label, p in picks.items():
        summary, rows_ = score(p, label)
        out[label] = {"summary": summary, "per_question": rows_}
        print(json.dumps(summary, ensure_ascii=False))
    (PRIVATE / "t3_scores.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


def quick_rows():
    rows = []
    for line in QUICK.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| ([FAO]\d+) (.+?) \| (.+?) \| (.+?) \| (.+?) \|", line)
        if m:
            code, work, gives, when, ask = m.groups()
            rows.append({"code": code, "work": work, "text": f"{work}。{gives}。{when}。{ask}"})
    return rows


def candidates(codes=None):
    idx = Index()
    rows = [r for r in quick_rows() if codes is None or r["code"] in codes]
    sections = json.loads((PRIVATE / "sections.json").read_text())
    by_key = {}
    for s in sections:
        by_key.setdefault((s["article"], s["heading"].split(" > ")[-1]), s)
    vecs = embed([r["text"] for r in rows])
    out = {}
    for r, v in zip(rows, vecs):
        # v2: at most 3 sections per article and a deeper scan, so candidates
        # spread across the library instead of clustering in one core article.
        ranking = Index.rrf(idx.dense(v, 600), idx.bm25(r["text"], 600), depth=600)
        found, seen, per_article = [], set(), collections.Counter()
        for i in ranking:
            c = idx.chunks[i]
            heads = [h.lstrip("#").strip() for h in c["text"].split("\n\n", 1)[0].splitlines() if h.startswith("#")]
            last = heads[-1] if len(heads) > 1 else "(开头)"
            key = (c["article"], last)
            if key in seen or per_article[c["article"]] >= 3:
                continue
            seen.add(key)
            per_article[c["article"]] += 1
            sec = by_key.get(key)
            found.append({"id": f"{r['code']}-{len(found) + 1}", "article": c["article"],
                          "heading": sec["heading"] if sec else last,
                          "excerpt": (sec["text"] if sec else c["text"])[:220]})
            if len(found) >= 45:
                break
        out[r["code"]] = {"work": r["work"], "candidates": found}
    (PRIVATE / "topic_candidates.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(len(out), "directions;", sum(len(v["candidates"]) for v in out.values()), "candidate sections;",
          "distinct articles", len({c["article"] for v in out.values() for c in v["candidates"]}))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "candidates":
        candidates(set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
    else:
        {"t2": t2, "t3": t3}[cmd]()
