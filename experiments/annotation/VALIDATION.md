# Native-speaker validation of the machine apostrophe labels (outstanding)

**Status (15 Dec 2026): not done.** The study used machine labels (`machine_labels.csv`; protocol §12.2, a recorded
deviation). No native speaker has checked them. This folder contains everything needed to do so; nothing in the
repository or the paper claims that it has happened.

## Why

Belebele writes both oʻ/gʻ and the tutuq belgisi with the ASCII apostrophe. If an apostrophe after o/g that is really a
tutuq (or part of a name) was labelled oʻ/gʻ, the experiment changed a character it should not have touched. The
robustness check in the paper can only bound errors in the other direction (the 4 exceptions).

## What to label

`validation/validation_annotator_A.xlsx` and `validation/validation_annotator_B.xlsx` (identical, 379 rows, shuffled).
Each row shows one word with the relevant mark in ⟦ ⟧ and an example sentence from Belebele with the word in `[[ ]]`.
Choose one label in column F:

| Label | Use when the apostrophe is … | Example |
| --- | --- | --- |
| OG | part of the letter oʻ or gʻ | ko'p, to'g'ri, tog' |
| TUTUQ | the tutuq belgisi that happens to follow o or g | (a word officially spelled with ʼ after o/g) |
| NAME | inside a foreign proper name | O'Flynn |
| SUFFIX_SEP | separating an Uzbek suffix from a foreign word or name | Radio'da |
| QUOTE | punctuation, not part of the word | |
| UNSURE | you cannot decide; explain in the note | |

You may consult the official orthographic dictionary. Do not look at `validation_key.csv`, the other sheet or the
machine labels before you have finished. Expected time: about 1 hour per person.

## Who

Two native speakers of Uzbek (A and B), working independently, and a third person (for example a teacher) to settle
disagreements. Record only "A", "B", "C" in files; no personal data. This is a language judgement on public text, not
research on people, so no human-subject approval is needed (confirm with the fair's rules if unsure).

## Steps

1. A and B fill their sheets independently.
2. Copy rows where A and B differ, or either wrote UNSURE, into `validation/adjudicated.xlsx` (same layout); C writes
   the final label in column F.
3. Run `python compare_validation.py --a validation/validation_annotator_A.xlsx --b validation/validation_annotator_B.xlsx --adjudicated validation/adjudicated.xlsx --out validation/`.
4. Report `validation_report.json` in the paper: agreement, error rate in the targeted and random strata (Wilson CIs) and
   the weighted estimate.
5. If any machine label is contradicted, the affected questions' texts change: update the exception list, rebuild the
   conditions (`experiments/belebele/check.py`), and re-run inference for the affected questions on a GPU before
   re-running `analysis/`. Keep the original outputs; add the new run as a separate folder.

## Composition of the sample (`analysis/annotation_audit.py`, seed "2027-validation")

- **Targeted (279 site types):** all site types absent from Uzbek Wikipedia (82, labelled oʻ/gʻ by default), all with
  fewer than 5 Wikipedia attestations or < 95% oʻ/gʻ spellings there, all that are capitalised in every occurrence
  (possible names), and the 4 AI-reviewed exceptions.
- **Random (100 of the remaining 1,416 site types):** gives an unbiased error estimate for the well-attested types.

The full sheets for all 1,695 site types (`annotator_A.xlsx`, `annotator_B.xlsx`, `agreement.py`) remain available
for a complete annotation.
