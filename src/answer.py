import os
from groq import Groq
from retrieve import retrieve
import time
from groq import RateLimitError

MODEL = "openai/gpt-oss-120b"
client = Groq(api_key=os.environ["GROQ_API_KEY"])

PROMPT = """Answer ONLY from the context below. If the answer is not in the context,
say "I could not find this in the documents." Quote numbers exactly as written.
Cite the source file and page for every claim.
State whether a figure is consolidated or standalone when the context says so. Answer only for the company named in the question.

Context:
{context}

Question: {question}"""

def answer(question, k=4, company=None, fiscal_year=None):
    chunks = retrieve(question, k=k, company=company, fiscal_year=fiscal_year)
    context = "\n\n".join(
        f"[{c['source']} p{c['page']}]\n{c['text']}" for c in chunks
    )
    for attempt in range(6):
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                temperature=0,
                messages=[{"role": "user",
                           "content": PROMPT.format(context=context, question=question)}],
            )
            break
        except RateLimitError:
            time.sleep(20)
    return resp.choices[0].message.content, chunks

if __name__ == "__main__":
    q = "What was the voluntary attrition rate for IT employees in FY26?"
    text, chunks = answer(q, company="techm")
    print(text)
    print("\nSources:", [(c["source"], c["page"]) for c in chunks])