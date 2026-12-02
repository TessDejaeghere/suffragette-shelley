# Suffragette Shelley

Code for detecting quotations of and references to Percy Bysshe Shelley in the British
suffrage and feminist press (The Vote, The Common Cause, The Suffragette, Urania,
The Woman's Leader; OCR from the LSE digital library), restarted in December 2026.
Partners: Marianne Van Remoortel (Ghent University), Salvador Ros (UNED).

## Pipeline

1. **Text reuse (near-literal quotations)**: `prep.py` builds page and poem-line files;
   `detect.py` finds Shelley lines in OCR text (word 3-gram seeding, document-frequency
   filter, fuzzy local alignment with `rapidfuzz`) and merges hits into passages;
   `evaluate.py` compares against the manual references of Aurélie Lemmens and assigns tiers.
2. **Mentions**: `mentions_sheet.py` extracts the name "Shelley" with simple rules
   (Percy vs Mary Shelley vs other persons vs place names).
3. **LLM for vaguer references**: `llm_prompt.txt` is the instruction;
   `llm_run.py` judges short keyword windows, `llm_pages.py` reads full pages without a
   prefilter. Every answer must quote a verbatim evidence span, which is checked
   automatically. Runs via OpenRouter (default model `anthropic/claude-opus-5.5`,
   temperature 0); set `OPENROUTER_API_KEY` in the environment. Never commit the key.
   `llm_judgments.py` holds the first, manual round of judgments used for comparison.
4. **Review sheet**: `package.py`, `add_new_sheets.py` and `add_opus_sheets.py` write the
   Excel file in which the expert marks each find as correct or not.

## Data (not in this repository)

The OCR page texts, the Shelley poem corpus (`shelley_poems.xlsx`, partly supplemented
from Wikisource), Aurélie Lemmens' annotations and the raw LLM output are kept outside
the repository: they come from third parties (LSE digitisation, annotation work) and are
not ours to publish. Note that the Excel exports of the poems and pages are truncated at
Excel's 32,767-character cell limit.

## First results (1 December 2026)

- Text reuse recovers 17 of the 18 manual references on the annotated pages, plus one new
  quotation (Prometheus Unbound).
- Full-page LLM reading recovers 17 of 18 manual references and finds extra unnamed
  references (e.g. Queen Mab in The Vote), with no false positives on 71 Urania pages;
  about USD 0.06 per page.
- Bible verses and idioms that Shelley also used cause false positives in step 1; a
  common-phrase filter is still needed.

## Requirements

Python 3.10+, `pandas`, `openpyxl`, `rapidfuzz`.
