import re, json
import faiss
import pandas as pd
from sentence_transformers import SentenceTransformer

DB = "faiss_db_800"
model = SentenceTransformer("all-MiniLM-L6-v2")
index = faiss.read_index(f"{DB}/index.faiss")
meta = json.load(open(f"{DB}/meta.json", encoding="utf-8"))
df = pd.read_csv("data/eval/questions.csv", dtype=str).fillna("")
df = df[df["type"] != "trap"]

COMPANIES = {"infosys": "infosys", "tcs": "tcs", "wipro": "wipro",
             "hcltech": "hcltech", "tech mahindra": "techm"}

def detect(q):
    ql = q.lower()
    company = next((v for k, v in COMPANIES.items() if k in ql), None)
    years = [int(y) for y in re.findall(r"20(2[4-6])", q)]
    fy = ("FY26" if max(years) >= 26 else "FY25") if (company == "infosys" and years) else None
    return company, fy

def key_of(ans):
    m = re.search(r"\d[\d,]*\.?\d*", ans)
    k = m.group().replace(",", "") if m else ""
    return k if len(k) >= 3 else ""

def hit_rank(q, src, page, key, maxk=20):
    company, fy = detect(q)
    v = model.encode([q], normalize_embeddings=True).astype("float32")
    _, ids = index.search(v, 3000)
    n = 0
    for i in ids[0]:
        m = meta[i]
        if company and m["company"] != company: continue
        if fy and m["fiscal_year"] != fy: continue
        n += 1
        if (m["source"] == src and m["page"] == page) or (key and key in m["text"].replace(",", "")):
            return n
        if n >= maxk: break
    return 999

df["rank"] = [hit_rank(r.question, r.expected_source, int(r.expected_page), key_of(r.expected_answer))
              for r in df.itertuples()]
for k in [3, 4, 6, 10, 20]:
    df[f"top{k}"] = (df["rank"] <= k).astype(int)
print(df.groupby("type")[["top3", "top4", "top6", "top10", "top20"]].mean().round(2))
print(df[["top3", "top4", "top6", "top10", "top20"]].mean().round(2))
df[["id", "type", "question", "rank"]].to_csv("data/eval/ranks.csv", index=False)