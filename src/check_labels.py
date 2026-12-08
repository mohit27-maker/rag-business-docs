import json, re
from pathlib import Path
import pandas as pd

df = pd.read_csv("data/eval/questions.csv", dtype=str).fillna("")
cache = {}

def pages(src):
    stem = src.replace(".pdf", "")
    if stem not in cache:
        raw = json.loads(Path(f"data/pages/{stem}.json").read_text(encoding="utf-8"))
        cache[stem] = [t.replace(",", "") for t in raw]
    return cache[stem]

for _, r in df.iterrows():
    if r["type"] in ("trap", "multi"):
        continue
    m = re.search(r"\d[\d,]*\.?\d*", r["expected_answer"])
    if not m:
        continue
    key = m.group().replace(",", "")
    pg = pages(r["expected_source"])
    p = int(r["expected_page"])
    ok = key in pg[p - 1]
    where = [i + 1 for i, t in enumerate(pg) if key in t][:6]
    print(r["id"], r["type"], "OK" if ok else "NOT ON PAGE", key, "| found on:", where)