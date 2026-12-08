import csv, json
from pathlib import Path

KEYWORDS = ["attrition", "balance sheet", "statement of profit and loss",
            "five year", "ten year", "financial summary", "employee benefit"]

def digit_ratio(t):
    t = t.strip()
    return sum(c.isdigit() for c in t) / len(t) if t else 0

rows = []
for cache in sorted(Path("data/pages").glob("*.json")):
    texts = json.loads(cache.read_text(encoding="utf-8"))
    company, fy = cache.stem.split("_")
    cands = {i + 1 for i, t in enumerate(texts) if i > 15
             and any(k in t.lower() for k in KEYWORDS)}
    top = sorted(cands, key=lambda p: digit_ratio(texts[p - 1]), reverse=True)[:3]
    top = sorted(top)
    print(f"{cache.stem:15} pages={len(texts):4}  table pages={top}")
    rows.append([cache.stem + ".pdf", company, fy.upper(), len(texts),
                 " ".join(map(str, top))])

with open("data/sources.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["file", "company", "fiscal_year", "pages", "table_pages_noted"])
    w.writerows(rows)