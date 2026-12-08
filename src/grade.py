import re
import sys
import pandas as pd

path = sys.argv[1] if len(sys.argv) > 1 else "data/eval/results_k4.csv"
df = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")

def nums(t):
    t = re.sub(r"(\d)\.\s+(\d)", r"\1.\2", t)
    t = re.sub(r"【.*?】", "", t)
    t = re.sub(r"FY\s?\d+", "", t)
    out = set()
    for n in re.findall(r"\d[\d,]*\.?\d*", t):
        n = n.replace(",", "").rstrip(".")
        try: out.add(float(n))
        except: pass
    return out

def grade(r):
    ans = r["model_answer"].lower()
    if r["type"] == "trap":
        return "yes" if "could not find" in ans else "no"
    if "could not find" in ans:
        return "no"
    exp = nums(r["expected_answer"])
    if not exp:
        return "check"
    got = nums(r["model_answer"])
    hit = len(exp & got)
    return "yes" if hit == len(exp) else ("partial" if hit else "no")

df["answer_correct"] = df.apply(grade, axis=1)
df.to_csv(path.replace(".csv", "_graded.csv"), index=False, encoding="utf-8-sig")

df["hit"] = df["retrieval_hit"].map({"yes": 1, "no": 0})
df["ok"] = (df["answer_correct"] == "yes").astype(int)
df["faith"] = (df["faithful"] == "yes").astype(int)
print(df.groupby("type").agg(n=("id", "count"), retrieval_hit=("hit", "mean"),
                              accuracy=("ok", "mean"), faithful=("faith", "mean")).round(2))
print(df["answer_correct"].value_counts())