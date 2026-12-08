# Annual Report Q&A: RAG over Indian IT annual reports

![Correct answer](docs/correct_answer.png)
![Trap question](docs/trap_answer.png)

Chat app that answers only from 6 annual reports (Infosys FY25/FY26, TCS, Wipro, HCLTech, Tech Mahindra FY26) and shows the source page.

Stack: Python, pypdf, sentence-transformers, FAISS, BM25, Groq (gpt-oss-120b), Streamlit.

## Evaluation (57 hand-written questions)
Run           	Setup	                                   Correct
1             	Embeddings, top-4	                       23/57 (40%)
2              	+ company/year filter	                   29/57 (51%)
3	              + keyword search (BM25), top-6	         39/57 (68%)
4	              + stricter prompt	                       38/57 (67%), traps 7/7

## Top findings
1. Embeddings alone found the right page for only about 20% of questions; table pages rank low.
2. Company/year filter + keyword search lifted accuracy from 40% to 68%.
3. Remaining failures: chart pages with flattened numbers, standalone vs consolidated confusion, and a made-up number on a not-in-documents question (fixed with a stricter prompt).

Full analysis: failures.md

## Run
pip install -r requirements.txt
python src/ingest.py
setx GROQ_API_KEY "your_key"
streamlit run app.py
