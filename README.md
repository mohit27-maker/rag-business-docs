# Annual Report Q&A: RAG over Indian IT annual reports, with evaluation

A chat app that answers **only from six annual reports** and shows the exact page it used. Most of the work went into measuring where it fails and fixing it.

![Correct answer](docs/correct_answer.png)
![Not-in-documents question](docs/trap_answer.png)

## The problem

Annual reports run 350 to 700 pages and are full of tables. Asking an LLM about them gives confident but wrong numbers, such as consolidated vs standalone, or last year's figure. I built a retrieval pipeline and then tested it on 57 hand-written questions to find out how often it breaks and why.

## Documents

| Company | Year | Pages |
|---|---|---|
| Infosys | FY25, FY26 | 369, 383 |
| TCS | FY26 | 360 |
| Wipro | FY26 | 548 |
| HCLTech | FY26 | 462 |
| Tech Mahindra | FY26 | 683 |

Infosys appears twice on purpose, so questions about the same metric in different years show year confusion.

## How it works

```mermaid
flowchart LR
    A[PDF reports] --> B[Extract text per page]
    B --> C[Chunk 800 chars, 150 overlap]
    C --> D[Embeddings MiniLM + FAISS]
    C --> E[BM25 keyword index]
    Q[Question] --> F[Detect company / year]
    F --> D
    F --> E
    D --> G[Merge rankings RRF]
    E --> G
    G --> H[Top-6 chunks + source page]
    H --> I[LLM answers only from context]
    I --> J[Answer + sources shown in Streamlit]
```

- **Chunks keep metadata** (file, company, year, page), so every answer shows its source.
- **Hybrid search** combines meaning (embeddings) and exact words and numbers (BM25).
- **Prompt rules:** answer only from the context; say "I could not find this" otherwise; quote numbers exactly; answer only for the company asked about.

## Evaluation

57 hand-written questions, each with the expected answer and the page it lives on.

| Type | Count | Example |
|---|---|---|
| Text | 27 | Infosys employees on March 31, 2025 |
| Table | 18 | HCLTech employee benefits expense, FY26 |
| Multi-step | 5 | TCS EBIT margin change, FY25 to FY26 |
| Not in documents | 7 | Cognizant revenue (in no report) |

Each run logs: retrieved pages, the answer, whether the right page was in the top-k, whether every number in the answer appears in the retrieved text, and a correctness grade.

### Results

| Run | Change | Correct |
|---|---|---|
| 1 | Embeddings only, top-4 | 23/57 (40%) |
| 2 | + company/year filter | 29/57 (51%) |
| 3 | + keyword search (BM25), top-6 | 39/57 (68%) |
| 4 | + stricter prompt | 38/57 (67%), traps 7/7 |

- Table accuracy went from 22% to over 55%, and text from 48% to 67%.
- Retrieval-only test: the answer text was in the top-4 chunks for 50% of questions, and in the top-20 for 78%. Ranking, not extraction, was the main problem.
- Run 4 fixed the one made-up answer (Cognizant), but table accuracy moved by 1 to 2 questions. On 57 questions that is within noise.

## What still breaks (see [failures.md](failures.md))

1. **Wrong chunk (9 cases):** number-heavy table and chart pages rank low, so the model says "could not find."
2. **Standalone vs consolidated (2 cases):** both statements share one report and similar wording, and the model picked the wrong one.
3. **Flattened chart pages (2 cases):** labels and values are separated in the extracted text, so the model paired the wrong number with the label (for example, free cash flow reported as large deal value).
4. **Made-up number (1 case):** for a company not in the documents, the model used another company's figure. A stricter prompt fixed it.

## Limitations

- 57 questions is a small test set, so differences of 1 to 2 questions are not significant.
- Grading is automatic (number matching) and needed manual review for ambiguous questions.
- No table-aware PDF extraction; tables are read as flattened text.
- Free-tier LLM (Groq) with rate limits, so evaluation runs are slow.

## Next steps

- Table-aware extraction (for example `pdfplumber`) for financial statement pages.
- Reranker model after hybrid search.
- Larger evaluation set with a second person labelling the answers.

## Project structure

```
src/ingest.py            extract, chunk, embed, store
src/retrieve.py          hybrid search with filters
src/answer.py            prompt + LLM call
src/evaluate.py          run the 57 questions
src/grade.py             grade + summary table
src/retrieval_eval.py    retrieval-only test (top-k, no LLM)
app.py                   Streamlit chat app
data/eval/questions.csv  the 57 questions
failures.md              failure analysis with examples
```

## Run it

```
pip install -r requirements.txt
python src/ingest.py
setx GROQ_API_KEY "your_key"     # new terminal after this
streamlit run app.py
```
