---
title: "Supplementary material: Does the apostrophe matter? Uzbek oʻ/gʻ spelling and the answers of a large language model"
author:
  - "Rustamjonov Mirafzal (Angren specialized school, Uzbekistan)"
date: "Version 2.0, December 2026"
lang: en
---

All numbers below are produced by the scripts in `analysis/` from the unmodified raw outputs in
`experiments/belebele/outputs/run_d034ebb/`. Machine-readable results: `analysis/results/*.json`.

## S1. Post-hoc reanalysis: what changed and why

The pre-registered analysis (`experiments/belebele/analyze_belebele.py`, protocol v2.0 §12.6) was re-run unchanged
and reproduces `summary.json` exactly (identical JSON). The following analyses were added after the results were known.
They are not part of the pre-registration and are labelled "reanalysis" throughout. Full rationale:
`docs/reanalysis_plan.md`.

| # | Change | Reason | Effect on conclusions |
| --- | --- | --- | --- |
| R-A1 | Tokenization measures recomputed on the complete model input (chat template + all fields) | The original measured each field in isolation, without the leading space each field has in the prompt | None for H1 (C2–C6 identical or ≤ 2 questions differ) |
| R-A2 | Corrected statement on C5 | v1 said C5 "gives exactly the same tokens as C1"; C5 keeps count and boundaries but changes token identity in every question with oʻ/gʻ | Wording only |
| R-B1 | Cluster-adjusted McNemar (Durkalski et al. 2003) and passage sign-flip randomization test, same Holm family F1 | 824 of 900 questions share a passage; exact McNemar assumes independent pairs | None (no test significant under any method) |
| R-B2 | Passage-cluster CI for balanced accuracy | Original CI was stratified by gold letter, ignoring passages | 54.4–60.9 → 54.4–61.0 |
| R-B3 | Equivalence (TOST) and non-inferiority with the pre-registered ±2-pp margin, Holm family F2 | "Not significant" is not evidence of no effect | Adds: non-inferiority shown for all 5 variants; equivalence not shown after correction |
| R-B4 | Passage-adjusted test of flip rate vs NF, Holm family F4 | The protocol compared flip rates with NF descriptively only | C7 > NF significant; C2, C5, C6 < NF significant |
| R-B5 | H1: GEE (exchangeable), collinearity, Holm over 6 Spearman correlations (F3), condition fixed effects | Repeated questions across conditions; strongly correlated predictors | None (H1 not supported) |
| R-C1 | Annotation audit and stratified native-speaker validation set | Labels are machine-made | Validation outstanding |

No threshold, hypothesis, exclusion or margin was changed. The ±2-pp margin is the one in proposal §2.

## S2. Tokenization audit

Re-tokenizing all 7,200 distinct condition inputs with the pinned Qwen2.5 tokenizer reproduces the recorded `n_prompt_tokens` of
every row, and re-running the original field-level function reproduces the recorded `dn`, `boundary_change` and
`id_change` of every row (`analysis/results/tokenization_audit.json`, `verification_problems = {}`).

Number of questions in which the complete-input measure differs from the field-level one:

| Condition | Δn differs | *b* differs |
| --- | --- | --- |
| C2 | 0 | 0 |
| C3 | 2 | 2 |
| C4 | 2 | 2 |
| C5 | 0 | 0 |
| C6 | 0 | 0 |
| C7 | 68 | 60 |
| NF | 0 | 548 |

For NF the boundary measure differs because a doubled space next to the space that the prompt template puts before a
field is segmented differently in context; NF and C7 are not part of the H1 analysis. Mark tokens in Qwen2.5:
ʻ → 145437, ‘ → 14009, ' → 6, ` → 63, ʼ → 144803 (each a single token in isolation). Per-question values:
`analysis/results/tokenization_full.csv`.

<!-- TABLE:tokenization -->

## S3. Complete statistical results

### S3.1 Effects

<!-- TABLE:effects -->

### S3.2 Tests (families F1 and F4)

<!-- TABLE:tests -->

### S3.3 Equivalence and non-inferiority (family F2)

<!-- TABLE:equivalence -->

The joint (intersection–union) claim that all five apostrophe variants are equivalent within ±2 pp is not supported.

### S3.4 H1

<!-- TABLE:h1_regression -->

<!-- TABLE:h1_spearman -->

Predictor correlations: *b* with |Δn| r = 0.87; *b* with number of oʻ/gʻ r = 0.22; |Δn| with number of oʻ/gʻ
r = 0.24. Variance inflation factors: *b* 4.06, |Δn| 4.09, number of oʻ/gʻ 1.06.

### S3.5 Families and corrections

| Family | Tests | Status | Correction |
| --- | --- | --- | --- |
| F1 | C2–C7 vs C1 and vs NF on accuracy (12) | Pre-registered (method revised) | Holm |
| F2 | TOST and non-inferiority, C2–C6 (5 each) | Post hoc, pre-registered margin | Holm; joint claim by intersection–union |
| F3 | Spearman, 3 measures × 2 outcomes (6) | Exploratory | Holm |
| F4 | Flip rate vs NF, C2–C7 (6) | Exploratory | Holm |
| H2 | N vs C6 (1) | Pre-registered | none needed (m = 1) |

## S4. Annotation guidelines and native-speaker validation (outstanding)

**Status:** no native-speaker labels exist. The labels used in the study are machine labels
(`experiments/annotation/machine_labels.csv`), reproduced exactly by re-running `machine_labels.py` on the pinned
Wikipedia file.

**Audit counts** (`analysis/results/annotation_audit.json`): 1,695 site types, 1,632 distinct word forms, 9,271
occurrences (9,243 U+0027, 28 U+02BB) in 898 questions; 4 exception site types with 8 occurrences in questions 113,
114, 116, 117, 296, 297, 314, 315; 9,263 modified occurrences; 982 other apostrophe-like marks (978 U+0027, 4 U+02BC)
never changed. Basis of decisions: Wikipedia unanimous 772 types (1,686 occurrences); Wikipedia ≥ 95% 818 (7,396);
Wikipedia < 95% 19 (36); absent from Wikipedia, default oʻ/gʻ 82 (145); individual AI review, not oʻ/gʻ 4 (8).

**Label categories.** OG: part of oʻ or gʻ (ko'p, to'g'ri, tog'). TUTUQ: the tutuq belgisi following o or g.
NAME: apostrophe inside a foreign proper name (O'Flynn). SUFFIX_SEP: apostrophe separating an Uzbek suffix from a
foreign word (Radio'da). QUOTE: punctuation. UNSURE: cannot decide (explain).

**Validation set.** 379 site types (1,064 occurrences): all 279 types with the weakest evidence (absent from Wikipedia,
fewer than five Wikipedia attestations, < 95% agreement, always capitalised, or AI-reviewed) and 100 randomly drawn
(seed "2027-validation") from the remaining 1,416. Rows are shuffled; annotators see neither the stratum nor the machine
label. Sheets: `experiments/annotation/validation/validation_annotator_{A,B}.xlsx`; key:
`validation_key.csv`.

**Procedure** (`experiments/annotation/VALIDATION.md`): two native speakers label independently; agreement
(raw, Cohen's κ, positive agreement on non-OG labels) is computed with `agreement.py`; disagreements are adjudicated by
a third person; `compare_validation.py` then reports the machine-label error rate in each stratum with Wilson CIs, a
stratum-weighted estimate for all 1,695 types, and — if any label changes — a new exception list with which the whole
analysis can be re-run without new model inference only for questions whose text does not change. If a label change
alters a modified position, the affected questions must be re-run on a GPU.

## S5. Reproducibility

See `README.md` and `analysis/README.md`. Software for the model run: Python 3.13.18, torch 2.14.1+cu130,
transformers 5.27.1, bitsandbytes 0.51.0, accelerate 1.16.0 (full list: `outputs/run_d034ebb/pip_freeze.txt`), NVIDIA
Tesla T4 (driver 580.82.07). Reanalysis: CPU only, see `requirements-analysis.txt`.

## S6. Original and revised values

<!-- TABLE:original_vs_revised -->

Other changes from version 1: balanced-accuracy CI 54.4–60.9 → 54.4–61.0 (passage-cluster instead of
letter-stratified bootstrap). The re-implemented passage-cluster bootstrap (numpy, per-passage sums) gives 95% CIs that
differ from the original implementation by about 0.1 pp at most (largest: C7 − NF flip-rate difference [+3.0, +7.9] →
[+3.1, +7.8]; C5 − NF [−4.4, −0.4] → [−4.5, −0.6]; N − C6 [−1.7, +1.2] → [−1.8, +1.2]). All point estimates are
unchanged.

Contribution and tool-use details are provided separately with the submission.
