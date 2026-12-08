import re, sys, time
import pandas as pd
from answer import answer

K = int(sys.argv[1]) if len(sys.argv) > 1 else 4
FILTER = len(sys.argv) > 2 and sys.argv[2] == "filter"
df = pd.read_csv("data/eval/questions.csv", dtype=str).fillna("")
rows = []

COMPANIES = {"infosys": "infosys", "tcs": "tcs", "wipro": "wipro",
             "hcltech": "hcltech", "tech mahindra": "techm"}

def detect(q):
    ql = q.lower()
    company = next((v for k, v in COMPANIES.items() if k in ql), None)
    years = [int(y) for y in re.findall(r"20(2[4-6])", q)]
    fy = None
    if company == "infosys" and years:
        fy = "FY26" if max(years) >= 26 else "FY25"
    return company, fy

def nums(text):
    text = re.sub(r"【.*?】", "", text)
    text = re.sub(r"FY\s?\d+", "", text)
    return set(n.replace(",", "") for n in re.findall(r"\d[\d,]*\.?\d*", text))

for _, r in df.iterrows():
    company, fy = detect(r["question"]) if FILTER else (None, None)
    text, chunks = answer(r["question"], k=K, company=company, fiscal_year=fy)
    pages = [(c["source"], c["page"]) for c in chunks]
    if r["type"] == "trap":
        hit = ""
    else:
        hit = "yes" if (r["expected_source"], int(r["expected_page"])) in pages else "no"
    ctx = " ".join(c["text"] for c in chunks).replace(",", "")
    bad = [n for n in nums(text) if n not in ctx]
    rows.append({**r, "retrieved": str(pages), "model_answer": text,
                 "retrieval_hit": hit, "faithful": "no" if bad else "yes",
                 "unfaithful_numbers": " ".join(bad), "answer_correct": ""})
    print(r["id"], r["type"], hit)
    time.sleep(12)

tag = "_filter" if FILTER else ""
out = f"data/eval/results_k{K}{tag}.csv"
try:
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
except PermissionError:
    out = out.replace(".csv", "_new.csv")
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
print("Saved", out)