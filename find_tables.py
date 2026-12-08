import json
from pathlib import Path
from pypdf import PdfReader

KEYWORDS = ["attrition", "balance sheet", "statement of profit and loss",
            "five year", "ten year", "financial summary", "employee benefit"]

Path("data/pages").mkdir(parents=True, exist_ok=True)

for f in sorted(Path("data/raw").glob("*.pdf")):
    cache = Path("data/pages") / (f.stem + ".json")
    if cache.exists():
        texts = json.loads(cache.read_text(encoding="utf-8"))
    else:
        texts = [(p.extract_text() or "") for p in PdfReader(f).pages]
        cache.write_text(json.dumps(texts), encoding="utf-8")

    print(f"\n=== {f.name} ===")
    for kw in KEYWORDS:
        hits = [i + 1 for i, t in enumerate(texts) if kw in t.lower() and i > 15]
        print(f"{kw:30} {hits[:8]}")