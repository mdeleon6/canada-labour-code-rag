# Can Claude answer questions about the Canada Labour Code with citations?

**Answer:** Get plain-language answers to questions about federal labour standards, with the exact section of the Canada Labour Code cited for each answer. In testing, Claude cited the right section for 74% of the test questions the law answers (14 of 19) and flagged both off-topic test questions as not covered.

**Live app:** https://canada-labour-code-rag.streamlit.app/

## The question
Ask a question about federal labour standards (Canada Labour Code, Part III). The system finds the most relevant sections of the law and Claude answers using only those sections, citing the section numbers so you can check the source.


## What I found
- **Claude never failed when it had the right section:** it cited the right section for
  every question where search found it. Every miss came from search.
- **Search is the weak link:** everyday words like "laid off" don't match the law's
  "terminates the employment", so the right section isn't always found.
- **Honest refusals:** both off-topic questions were marked "not covered" instead of guessed.
- **5 sections per question, not 9:** 9 cited the right section for two more questions (16 of 19), but one of
  its answers added two wrong statements that weren't in the sections provided. In the first run, the rule
  breaks I found also came with 9. For a legal-information tool, staying grounded matters most.
- **Updating the law can change the results:** with 5 sections, the score was 83% (15 of 18) on the law as of
  December 2025. The updated law made one key section longer, so search ranked it lower and missed it.

## How sure is this?
**How well (tested on 21 questions: 19 answerable, 2 off-topic)**
- The right section was cited for 74% of answerable questions (14 of 19).
- Both off-topic questions were marked as not covered, and the user was told.
- Every miss came from search not finding the right section. When Claude had it, it always cited it.

**Limits**
- Everyday words like "laid off" or "fired" can miss, because the law says "terminates" and "dismissed". For example, 'overtime' finds overtime-pay sections, while the 48-hour maximum (s. 171) never uses that word.
- Small test set (21 questions), so treat the numbers as a guide.
- Law current to October 29, 2026 (last amended October 20, 2026).

- One test question was relabelled after a manual review of Claude's answer showed it was answerable (documented in the notebook).

## Method
1. Keyword search (BM25) finds the most relevant sections of the law.
2. The top 5 sections are given to Claude.
3. Claude answers in plain language and cites the sections it used.
- 215 sections of Part III parsed from the official XML; one section = one chunk
- Test set: 21 hand-labelled questions in workers' everyday words
- Retrieval measured with hit@k; answers graded with a scorecard (right section cited, off-topic flagged), plus a manual review
- Claude Opus 5.5 with structured outputs (`covered`, `answer`, `cited_sections`); system prompt in `prompt.py`

## Run it
**View the app** (uses the saved results, no API key needed):
```
pip install -r requirements.txt
streamlit run app.py
```
**Live questions need your own ANTHROPIC_API_KEY (environment variable locally, or Streamlit Secrets when deployed) and an APP_PASSWORD.**

**Re-run the eval yourself** (makes paid API calls):
```
pip install anthropic pandas numpy rank-bm25
```
Set your own `ANTHROPIC_API_KEY` environment variable, download the raw data into
`data/raw/` (see the notebook), delete the `answers_k5.csv` and `answers_k9.csv` files, and run `analysis.ipynb`.
**No API key is included in this repository.**

## Data
 Canada Labour Code (R.S.C. 1985, c. L-2), Justice Laws Website; reproduced under the Reproduction of Federal Law Order; not an official version; current to October 29, 2026. This only covers federally regulated workplaces.

 This is for informational purposes, not legal advice.

 **Live questions: available with an access code on request**