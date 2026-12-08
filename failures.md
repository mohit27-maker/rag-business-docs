# Failure log

## F1: Ambiguous question pulls wrong company and year
- Question: What was the attrition rate?
- Retrieved (top 4):
  1. infosys_fy26 p259 (score 0.617): actuarial "attrition rate" assumption, wrong meaning
  2. techm_fy26 p235 (0.516): 12.1% voluntary attrition, correct topic
  3. techm_fy26 p123 (0.410): attrition by grade, gender and age, correct topic
  4. infosys_fy25 p246 (0.392): wrong year
- Why: no company or year in the question, and "attrition rate" also appears in pension notes
- Fix to try: company and year filter
- Result: (fill in later)

## F2: Ambiguous question answered for one company without saying so
- Question: What was the attrition rate? (no filters)
- Answer: 12.1% for IT employees in FY26 [techm_fy26 p235]
- Why it fails: the question names no company, and the answer never says it covers only Tech Mahindra
- Fix to try: prompt rule "state which company and year the figure is for"
- Result: (fill in later)

## F3: Table pages not retrieved
- Questions: 5 to 10 (HCLTech p115, Infosys FY25 p194)
- Retrieved: (paste from results_k4.csv)
- Why: table rows are flattened numbers, and embeddings match narrative text better
- Fix to try: company filter, smaller chunks, hybrid keyword search
- Result: (fill in later)

## F4: Right company, wrong page
- Even with a company filter, the correct page appears in the top 4 for only 22% of text and table questions
- Why: embeddings match wording, not numbers; each report has 2,000+ similar chunks
- Fix to try: larger k, smaller chunks, keyword (BM25) search
- Result: (fill in later)

## Results
Baseline 40% -> company/year filter 51% -> + BM25 keyword search, top-6: 68% (about 75% after fixing 4 grader/label errors).

## F5: Wrong chunk (9 cases: rows 2, 8, 9, 12, 15, 31, 36, 39, 48)
- Example: "Infosys standalone total assets March 2026" retrieved p78, 354, 330 instead of p207. Answer: "could not find".
- Why: table and chart pages are number-heavy with little wording to match.
- Fix tried: BM25 + company filter helped (22% -> 67% on tables), not all.

## F6: Standalone vs consolidated (rows 10, 40)
- Example: Infosys FY26 revenue answered 1,48,819 (p254, standalone) instead of 1,78,650 (consolidated).
- Why: both statements are in one report with the same wording.
- Fix to try: prompt rule "state whether the figure is standalone or consolidated"; add it to the question.

## F7: Wrong number on flattened chart pages (rows 41, 43)
- Example: large deal TCV answered "US$33.097 billion" (that is free cash flow in crore). Adjusted operating margin answered 31.6% (that is return on equity).
- Why: p16 is a chart page; labels and values are separated, so the model pairs them wrongly.
- Fix to try: chunk by page for chart pages, or use table-aware extraction.

## F8: Made-up number on a trap (row 52)
- Question: Cognizant revenue FY26 (not in any document).
- Answer: "INR 568,154 million", taken from the Tech Mahindra report p321, a different company.
- Fix to try: stricter prompt: answer only if the company named in the question appears in the context.
- Result: fixed for the Cognizant trap

## Run 4: stricter prompt
- Added "answer only for the company named in the question" and "state consolidated or standalone".
- 38/57 correct (67%), traps 7/7 (was 6/7).
- Table accuracy dipped by 1 to 2 questions, within noise on 57 questions.