from pathlib import Path
from pypdf import PdfReader

for f in sorted(Path("data/raw").glob("*.pdf")):
    r = PdfReader(f)
    n = len(r.pages)
    # sample 10 pages spread across the document
    idx = [int(n * k / 10) for k in range(10)]
    chars = [len((r.pages[i].extract_text() or "").strip()) for i in idx]
    empty = sum(c < 50 for c in chars)
    print(f"{f.name:20} pages={n:4}  empty_of_10={empty}  avg_chars={sum(chars)//10}")