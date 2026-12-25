# Belebele tutuq annotation (native speakers)

Belebele `uzn_Latn` writes the oʻ/gʻ mark and the tutuq belgisi mostly with the same ASCII `'`. Before Belebele can
be converted into the spelling conditions, two native Uzbek speakers must say, for every place where o or g is
followed by an apostrophe, whether that apostrophe belongs to oʻ/gʻ. This folder has everything needed.

Source: `facebook/belebele`, file `data/uzn_Latn.jsonl`, revision `c8e56b6fb6e58e7000e648ffb8828375ac7c059b`,
sha256 `4dfc231d…19202`, 900 questions. Licence CC BY-SA 4.0. The example sentences in `sites.csv` and the
sheets are excerpts from Belebele, so this folder's data files are shared under CC BY-SA 4.0 as well.

**What there is to label:** 1,695 rows = every distinct (word, position of the mark) pair, covering all 9,271 marks
after o/g in Belebele (1,632 different words; words with two marks, such as `to'g'ri`, have one row per mark).
Rows are sorted from most to least frequent. Expect roughly 1–1.5 hours per person.

## What the team does

1. **Choose two annotators** (A and B): native Uzbek speakers from the team. If possible, also a third person
   (for example a teacher) for step 4.
2. **Label independently.** A fills in `annotator_A.xlsx`, B fills in `annotator_B.xlsx` (Excel or Google
   Sheets; keep the file format, column order and `site_id`s unchanged). Do not discuss items or look at the
   other sheet until both are finished. For each row, the apostrophe in ⟦ ⟧ gets one label in column E:
   - **OG**: part of oʻ or gʻ (`ko'p`, `to'g'ri`, `tog'`).
   - **TUTUQ**: the tutuq belgisi ʼ that happens to follow o or g.
   - **QUOTE**: a quotation mark or other punctuation, not part of the word.
   - **UNSURE**: you cannot decide; say why in the note column.
   The example column shows one sentence where the word occurs (word in `[[ ]]`). You may use the official
   spelling dictionary; for a doubtful word, write its dictionary form in the note.
3. **Check agreement.** `python agreement.py --a annotator_A.xlsx --b annotator_B.xlsx --out .` checks that every
   row has a valid label, reports agreement (raw, Cohen's kappa, occurrence-weighted, and agreement on TUTUQ), and
   produces `adjudication.xlsx` with every row where A and B differ or either said UNSURE.
4. **Adjudicate.** A, B and the third person discuss each row in `adjudication.xlsx` and fill in `final`
   (OG, TUTUQ or QUOTE) and a short `reason`.
5. **Export.** Re-run `agreement.py` with `--adjudicated adjudication.xlsx`; it writes `belebele_tutuq_exceptions.csv`
   (every mark that is not oʻ/gʻ) and `final_labels.csv`.
   The converter will treat every o/g + mark as oʻ/gʻ except the listed ones.
6. **Spot check** (later, once the converter exists): A and B read 30 random converted passages and count errors.

This is a language check on public text, not data about the annotators, so it needs no human-subject approval.
Do not put annotators' personal details in the files; "A" and "B" are enough.

## Files

| File | What it is |
| --- | --- |
| `annotator_A.xlsx`, `annotator_B.xlsx` | identical blank sheets, one per annotator (sheet "about" repeats the rules) |
| `sites.csv` | the same 1,695 rows with frequency and the apostrophe characters seen |
| `prepare_annotation.py` | rebuilds the sheets from the pinned Belebele file (checks its hash) |
| `agreement.py` | agreement statistics, adjudication sheet, final exception list |

Note on kappa: OG will be the label for almost every row, which can make Cohen's kappa low even when the two
annotators almost always agree. That is why agreement on TUTUQ (2 × both / (A + B)) is reported next to it.
