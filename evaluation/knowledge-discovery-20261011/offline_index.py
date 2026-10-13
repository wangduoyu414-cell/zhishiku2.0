"""Offline copy of the main knowledge base index for retrieval-depth tests.

Reads the current text chunks (with their heading breadcrumb) read-only from the
local WeKnora SQLite database and embeds "context_header + content" with the same
local bge-m3 model through Ollama, which is how WeKnora builds its index. Output
stays in the ignored runtime directory. The live knowledge base is not modified.

usage: offline_index.py build | stats
"""
import array
import json
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / ".runtime/weknora-data/weknora.db"
OUT = ROOT / ".runtime/knowledge-discovery-20261011"
KB_NAME = "企业 AI 业务知识库"
OLLAMA = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def embed(texts):
    body = json.dumps({"model": "bge-m3:latest", "input": texts}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/embed", data=body,
                                 headers={"Content-Type": "application/json"})
    vectors = json.load(OLLAMA.open(req, timeout=300))["embeddings"]
    out = []
    for v in vectors:
        norm = sum(x * x for x in v) ** 0.5 or 1.0
        out.append([x / norm for x in v])
    return out


def load_chunks():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    kb = con.execute("select id from knowledge_bases where name=? and deleted_at is null", (KB_NAME,)).fetchone()[0]
    titles = dict(con.execute(
        "select id, title from knowledges where knowledge_base_id=? and deleted_at is null", (kb,)))
    rows = con.execute(
        "select id, knowledge_id, chunk_index, ifnull(context_header,''), content from chunks "
        "where knowledge_base_id=? and deleted_at is null and chunk_type='text' order by knowledge_id, chunk_index",
        (kb,)).fetchall()
    con.close()
    chunks = []
    for cid, kid, idx, header, content in rows:
        title = titles.get(kid, "")
        if title.endswith(".md"):
            title = title[:-3]
        text = (header + "\n\n" + content) if header else content
        chunks.append({"id": cid, "article": title, "index": idx, "text": text})
    return chunks


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    chunks = load_chunks()
    (OUT / "chunks.json").write_text(json.dumps(chunks, ensure_ascii=False))
    vec_path = OUT / "chunk_vectors.f32"
    done = vec_path.stat().st_size // (1024 * 4) if vec_path.exists() else 0
    started = time.time()
    with open(vec_path, "ab") as f:
        for i in range(done, len(chunks), 48):
            batch = [c["text"][:2000] for c in chunks[i:i + 48]]
            for v in embed(batch):
                array.array("f", v).tofile(f)
            if (i // 48) % 20 == 0:
                print(f"{i + len(batch)}/{len(chunks)} {time.time() - started:.0f}s", flush=True)
    print(f"done {len(chunks)} chunks in {time.time() - started:.0f}s", flush=True)


def stats():
    chunks = json.loads((OUT / "chunks.json").read_text())
    n = (OUT / "chunk_vectors.f32").stat().st_size // (1024 * 4)
    print(len(chunks), "chunks;", n, "vectors;", len({c["article"] for c in chunks}), "articles")


if __name__ == "__main__":
    {"build": build, "stats": stats}[sys.argv[1]]()
