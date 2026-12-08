import pandas as pd
df = pd.read_csv("data/eval/results_k6_filter_graded.csv", dtype=str, encoding="utf-8-sig").fillna("")
bad = df[df["answer_correct"].isin(["no", "check"])]
with open("data/eval/failures_k6.txt", "w", encoding="utf-8") as f:
    for _, r in bad.iterrows():
        f.write(f"\n#{r['id']} [{r['type']}] hit={r['retrieval_hit']} faithful={r['faithful']}\n")
        f.write("Q: " + r["question"] + "\n")
        f.write("EXPECTED: " + r["expected_answer"] + " | " + r["expected_source"] + " p" + r["expected_page"] + "\n")
        f.write("GOT: " + r["model_answer"][:200].replace("\n", " ") + "\n")
        f.write("RETRIEVED: " + r["retrieved"][:150] + "\n")
print("Saved data/eval/failures_k6.txt")