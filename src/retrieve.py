import json, re
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

DB = "faiss_db_800"
model = SentenceTransformer("all-MiniLM-L6-v2")
index = faiss.read_index(f"{DB}/index.faiss")
meta = json.load(open(f"{DB}/meta.json", encoding="utf-8"))

def tok(t):
    return re.findall(r"[a-z0-9.%]+", t.lower())

bm25 = BM25Okapi([tok(m["text"]) for m in meta])

def retrieve(question, k=4, company=None, fiscal_year=None):
    def ok(m):
        return (not company or m["company"] == company) and \
               (not fiscal_year or m["fiscal_year"] == fiscal_year)

    q = model.encode([question], normalize_embeddings=True).astype("float32")
    _, ids = index.search(q, 3000)
    dense = [i for i in ids[0] if ok(meta[i])][:50]

    scores = bm25.get_scores(tok(question))
    sparse = [i for i in sorted(range(len(meta)), key=lambda i: -scores[i]) if ok(meta[i])][:50]

    fused = {}
    for ranked in (dense, sparse):
        for r, i in enumerate(ranked):
            fused[i] = fused.get(i, 0) + 1 / (60 + r)
    best = sorted(fused, key=fused.get, reverse=True)[:k]
    return [{**meta[i], "score": fused[i]} for i in best]