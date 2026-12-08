import json
from pathlib import Path
import faiss
from sentence_transformers import SentenceTransformer

CHUNK_SIZE = 800
OVERLAP = 150
OUT = Path(f"faiss_db_{CHUNK_SIZE}")
OUT.mkdir(exist_ok=True)

def chunk(text, size=CHUNK_SIZE, overlap=OVERLAP):
    return [text[i:i + size] for i in range(0, len(text), size - overlap)]

model = SentenceTransformer("all-MiniLM-L6-v2")
meta = []

for cache in sorted(Path("data/pages").glob("*.json")):
    texts = json.loads(cache.read_text(encoding="utf-8"))
    company, fy = cache.stem.split("_")
    for page_no, text in enumerate(texts, start=1):
        for c in chunk(text):
            if len(c.strip()) < 50:
                continue
            meta.append({"text": c, "source": cache.stem + ".pdf",
                         "company": company, "fiscal_year": fy.upper(),
                         "page": page_no})
    print(cache.stem, "done, total chunks so far:", len(meta))

emb = model.encode([m["text"] for m in meta], batch_size=64,
                   normalize_embeddings=True, show_progress_bar=True)
index = faiss.IndexFlatIP(emb.shape[1])
index.add(emb.astype("float32"))

faiss.write_index(index, str(OUT / "index.faiss"))
(OUT / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
print("Saved", index.ntotal, "chunks")