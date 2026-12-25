# Pilot (protocol v1.1, `docs/proposal.md` §10)

100 TUMLU-mini Uzbek items × 9 conditions (C1–C7, NF, C1 repeat) × 2 models.
This folder implements the protocol exactly as written. The issues found during preparation are listed under
"Methodological issues" with the decision taken on each (13 Dec 2026).

## How to run

Open `pilot_colab.ipynb` in Google Colab with a T4 GPU and choose Run all. No Hugging Face login is needed.
It downloads `pilot_outputs.zip` at the end; commit its contents unmodified to `outputs/<run folder>/`.

Locally (with a CUDA GPU):

```
python prep_check.py --data test.parquet --tokenizers <tokenizer dirs> --out outputs/prep_report.json
python run_pilot.py --data test.parquet --model Qwen/Qwen2.5-7B-Instruct --quant nf4 --out outputs
python run_pilot.py --data test.parquet --model behbudiy/Llama-3.1-8B-Instruct-Uz --quant nf4 --out outputs
python analyze.py --data test.parquet --runs outputs --out outputs/pilot_summary.json
python -m pytest -q tests
```

| File | Purpose |
| --- | --- |
| `uzorth.py` | All orthographic transformations (C1–C7, N, NF) and their checks |
| `pipeline.py` | Pinned data and models, item loading, pilot selection, prompt, scoring |
| `prep_check.py` | Applies every condition to all 700 items and checks that nothing else changed |
| `run_pilot.py` | Runs one model; writes `raw_<model>.jsonl` (one row per item × condition) and `log_<model>.json` |
| `analyze.py` | Gates, metrics and the pre-registered GO/NO-GO rule |

## Preparation results (13 Dec 2026)

**Data.** `jafarisbarov/TUMLU-mini`, config `uzbek`, revision `3523de73e1d1d784118d328f40b49d53afd6f334`,
test sha256 `21db1ec6…e799e` (checked on load). 700 items, all with 4 options and a gold letter (T3 passes);
554 contain oʻ/gʻ. The source writes the mark as U+2018 (2,310) or U+02BB (51), always directly after o/g.
The tutuq belgisi is written ’ or ʼ (183) and never follows o/g, so the two never collide in TUMLU.

**Transformations (item 1).** Every condition was applied to all 700 items. A character diff confirms that only
the mark after o/g (C1–C6), the oʻ/gʻ letter pair (C7) or the inserted spaces (NF) differ, and that each converted
item maps back to the byte-identical C1 text (T1 dry run). There were no failures except the NF shortfall below.
Unit tests: 5 pass.

**Tokenization change.** `run_pilot.py` stores, for every item and condition, Δn (token count change), b (token
boundary change in C1 character coordinates) and d (token-id edit distance) relative to C1; definitions in
`pipeline.tokenization_change` and proposal §8. Pilot means per item:

| | C2 | C3 | C4 | C5 | C6 | C7 | NF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen Δn / b / d | −0.01 / 0.01 / 4.05 | −0.74 / 1.06 / 4.94 | −0.14 / 0.14 / 4.18 | 0 / 0 / 4.04 | −0.24 / 0.24 / 3.41 | −4.30 / 6.10 / 9.13 | +4.01 / 1.91 / 4.01 |
| Llama-Uz Δn / b / d | −4.05 / 0.01 / 8.09 | −4.75 / 1.15 / 9.01 | −4.15 / 0.17 / 8.22 | 0 / 0 / 4.04 | −2.79 / 0.27 / 5.98 | −8.79 / 6.45 / 13.55 | +4.01 / 1.91 / 4.01 |

**Double-space control (item 6).** NF turns k single spaces into double spaces, where k is the item's oʻ/gʻ count.
Positions are drawn per item with a fixed seed from spaces that have non-space characters on both sides, across
question and options, and the result is checked to differ from C1 by exactly k spaces. Three items have fewer
eligible spaces than k: 516 (k = 17, 15 possible), 618 (k = 2, 0 possible) and 622 (k = 1, 0 possible).
516 and 622 are in the pilot. They are left out of the primary NF comparisons (98 items) and kept in the secondary
analysis with the spaces actually added; both are reported, and `log_*.json` lists them.
The 159 double spaces already in the source are left untouched in every condition.

**Models and tokenizers (item 3).**

| Model | Revision | Licence | Access |
| --- | --- | --- | --- |
| Qwen/Qwen2.5-7B-Instruct | `a09a35458c702b33eeacc393d103063234e8bc28` | Apache-2.0 | open |
| behbudiy/Llama-3.1-8B-Instruct-Uz | `a3df2de52950c8f2427245acc7c18907c7d79964` | Llama 3.1 | open |

Tokenizers were loaded at these revisions. A–D are single tokens (ids 32–35) in both. Neither chat template adds
a date. Qwen's template adds its default system prompt; this is the same in every condition. Inference: 4-bit NF4
weights with fp16 compute (bitsandbytes 0.51.0), transformers 5.27.1, batch size 1, no padding, one forward pass,
no sampling. Exact library and GPU versions are written to each log.

Mean token change vs C1 on the 100 pilot items:

| Model | C2 | C3 | C6 | C7 | NF |
| --- | --- | --- | --- | --- | --- |
| Qwen2.5-7B | −0.01 | −0.74 | −0.24 | −4.30 | +4.01 |
| Llama-3.1-8B-Uz | −4.05 | −4.75 | −2.79 | −8.79 | +4.01 |

In the Llama tokenizer the official ʻ (U+02BB) costs 2 byte-tokens while ‘ ' ` cost 1, so the official form is the
most expensive one. In Qwen all marks cost 1 token, so its apostrophe conditions barely change the token count.

**Scoring (item 5).** The prompt is the protocol's English instruction plus the question and lettered options, in
the model's chat template, ending where the assistant's answer starts. From one forward pass we take the
next-token logits of A, B, C, D and apply softmax over those four only. The prediction is the letter with the
highest probability. Conditions are compared item by item: a flip is a different predicted letter than in C1,
and the confidence shift is |p_gold(condition) − p_gold(C1)|. Two diagnostics are logged but do not enter the
decision: `letter_mass` (share of the full softmax on A–D) and the most likely token overall.
The code was tested end to end on CPU with Qwen2.5-0.5B-Instruct (8 items, 5 conditions): the repeat run was
identical (largest probability difference 0.0) and `analyze.py` ran through. Those numbers are not pilot data.

**The 3-point threshold (item 7).** For each model and each primary condition c in {C2, C3, C6}:

- flip rate(c) = share of the 100 items whose predicted letter differs from C1;
- delta(c) = flip rate(c) − flip rate(NF), in percentage points.

The effect criterion is met if delta(c) ≥ 3 points, or MACS(c) ≥ 2 × MACS(NF), for at least one c in at least one
model that is not exploratory (MACS = mean confidence shift). The decision uses the 98 NF-complete items; the same
numbers on all 100 items are reported as the secondary analysis. With 100 items, 3 points means 3 more
flipped questions than the meaningless double-space edit. It is a practical-relevance screen, not a significance
test: a 3-point difference in flip rates on 100 items is not statistically reliable, and the pilot is not meant to
be. It only decides how the full study is framed. Both GO outcomes run all 700 items, so a wrong call at the pilot
changes the framing, not whether the data are collected. A smaller threshold would be within the run-to-run
variation expected from any surface change; a much larger one would treat a 5% flip rate, which matters for
exam-style use, as no effect.

## Methodological issues found before the run, and decisions (13 Dec 2026)

1. **V1 could be passed by always answering B** (49 of 100 pilot items are B). Decided: V1 uses balanced accuracy
   (chance 25% for any question-ignoring strategy), reported with class counts, per-letter Wilson intervals, the
   confusion matrix and a stratified bootstrap interval. The C recall rests on 11 items.
2. **N needed C4 and C5, and selection must not leak into evaluation.** Decided: C4 and C5 are pilot conditions;
   N's form = the C1–C5 form with the highest mean p_gold on the 100 pilot items (ties to C1). H2 is tested only on
   the 454 held-out items. The pilot reports no N-vs-C6 result. The differences in mean p_gold between forms may
   be small, so the chosen form can be close to arbitrary; that does not bias the held-out test.
3. **NF shortfall** on items 516 and 622. Decided: primary NF comparisons without them, secondary with them.
4. **2 × MACS(NF) has no floor.** Not changed; both MACS values are reported.
5. **Several chances to pass.** 3 conditions × 2 models. Accepted because the decision only chooses the framing.
6. **"Identical" in T2** = the same letter on every item and probabilities within 0.001 (4-bit GPU kernels are not
   always bit-for-bit repeatable). Any difference is reported.
7. **No gate on letter mass.** Reported as a diagnostic only.
8. **H1 direction and Qwen's token counts.** No apostrophe variant adds tokens relative to C1 in either model. In
   Llama-Uz the official ʻ is 2 byte-tokens, so other marks remove tokens; in Qwen C2 and C5 change only token
   identity. Decided: H1 uses the size of the tokenization change (count, boundaries) and is tested as an
   association; Qwen's apostrophe conditions show whether answers move when count and boundaries stay fixed.
   The pilot reports these associations descriptively only.
9. **Data quality.** Some TUMLU items contain Cyrillic lookalike letters (а, с, о) inside Latin words. They are
   the same in every condition and are not corrected.

**Validation run (not pilot data).** The amended pipeline was run end to end on CPU with Qwen2.5-0.5B-Instruct
(100 items, 9 conditions, 7 minutes). Repeat run identical; NF shortfalls logged for 516 and 622; analysis ran
through. That small model shows why fix 1 matters: plain accuracy 45%, balanced accuracy 32%, because it mostly
answers B and never answers A correctly.

## Belebele: native-speaker tutuq annotation (item 2)

Materials and step-by-step instructions: `experiments/annotation/README.md`.

Belebele `uzn_Latn` writes both oʻ/gʻ and the tutuq belgisi mostly as ASCII ' (9,243 times after o/g), so the
code cannot tell `o'zbek` (oʻ) from a word such as `mo'tabar` (tutuq after o). Before Belebele is used:

1. **Extract.** List every distinct word type in the 900 passages, questions and answers that contains o/g
   followed by ' ‘ ’ ʻ ʼ or `, with its frequency and one example sentence. Lower-case, keep the original spelling.
2. **Label independently.** Two native Uzbek speakers from the team label each mark in each word as
   `OG` (part of oʻ/gʻ), `TUTUQ`, `QUOTE` (punctuation, added 14 Dec) or `UNSURE`, without discussing. They may use the official spelling dictionary
   (imlo lugʻati) and write the dictionary form next to doubtful words.
3. **Agreement.** Compute percent agreement and Cohen's kappa on the word types. Report both.
4. **Adjudicate.** Disagreements and `UNSURE` labels are settled by discussion with a third person (a teacher if
   available); record the reason for each.
5. **Output.** `experiments/annotation/belebele_tutuq_exceptions.csv` with word, position of the mark, label, both annotators' labels
   and the final reason. The converter treats every o/g + mark as oʻ/gʻ except the listed positions.
6. **Spot-check.** After conversion, the annotators read 30 random converted passages and count errors.

This is a language check on public text, not data about the annotators, so it does not need human-subject
approval. It is only needed if Belebele is used (secondary dataset or the NO-GO fallback).
