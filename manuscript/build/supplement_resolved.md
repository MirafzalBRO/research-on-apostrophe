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

| Condition | Mean Δn | Mean \|Δn\| | Mean b | Mean d | Same count (%) | Same boundaries (%) | Identical ids (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | −0.03 | 0.03 | 0.03 | 10.33 | 97.7 | 97.7 | 0.2 |
| C3 ' | −2.28 | 2.28 | 4.03 | 13.45 | 20.8 | 14.9 | 0.2 |
| C4 ` | −0.24 | 0.25 | 0.25 | 10.54 | 81.9 | 81.9 | 0.2 |
| C5 ʼ | +0.00 | 0.00 | 0.00 | 10.29 | 100.0 | 100.0 | 0.2 |
| C6 mixed | −0.52 | 0.52 | 0.86 | 8.92 | 62.7 | 57.1 | 0.9 |
| C7 Ö/Ğ | −10.62 | 10.62 | 14.88 | 23.03 | 0.4 | 0.2 | 0.2 |
| NF double spaces | +10.29 | 10.29 | 5.30 | 10.29 | 0.2 | 0.6 | 0.2 |


## S3. Complete statistical results

### S3.1 Effects

| Condition | Accuracy (%) | Δ accuracy vs C1 (pp) [95% CI] | Flip rate (%) [95% CI] | Flip rate − NF (pp) [95% CI] | Harmful / helpful | MACS / MACS(NF) |
| --- | --- | --- | --- | --- | --- | --- |
| C1 ʻ (baseline) | 58.1 | – | – | – | – | – |
| C2 ‘ | 59.1 | +1.0 [−0.1, +2.1] | 4.9 [3.5, 6.3] | −2.9 [−4.9, −0.9] | 9 / 18 | 0.64 |
| C3 ' | 59.1 | +1.0 [−0.4, +2.5] | 6.6 [5.0, 8.3] | −1.2 [−3.1, +0.7] | 18 / 27 | 0.95 |
| C4 ` | 59.1 | +1.0 [−0.3, +2.3] | 6.4 [4.9, 8.1] | −1.3 [−3.4, +0.7] | 14 / 23 | 0.77 |
| C5 ʼ | 58.7 | +0.6 [−0.7, +1.8] | 5.3 [3.9, 6.9] | −2.4 [−4.5, −0.6] | 13 / 18 | 0.73 |
| C6 mixed | 59.1 | +1.0 [−0.2, +2.2] | 4.7 [3.3, 6.1] | −3.1 [−5.1, −1.1] | 11 / 20 | 0.78 |
| C7 Ö/Ğ | 58.7 | +0.6 [−1.5, +2.6] | 13.2 [11.0, 15.4] | +5.4 [+3.1, +7.8] | 41 / 46 | 2.13 |
| NF double spaces | 59.1 | +1.0 [−0.4, +2.5] | 7.8 [6.0, 9.6] | – | 17 / 26 | 1.00 |


### S3.2 Tests (families F1 and F4)

| Condition | Exact McNemar p (original) | Cluster-adjusted p | Sign-flip p | Holm p, accuracy vs C1 (F1) | Holm p, accuracy vs NF (F1) | Flips only under c / only under NF | Holm p, flip rate vs NF (F4) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | 0.122 | 0.072 | 0.107 | 0.862 | 1.000 | 26 / 52 | 0.020 |
| C3 ' | 0.233 | 0.180 | 0.230 | 1.000 | 1.000 | 31 / 42 | 0.391 |
| C4 ` | 0.188 | 0.128 | 0.174 | 1.000 | 1.000 | 33 / 45 | 0.391 |
| C5 ʼ | 0.473 | 0.384 | 0.490 | 1.000 | 1.000 | 29 / 51 | 0.049 |
| C6 mixed | 0.150 | 0.106 | 0.150 | 1.000 | 1.000 | 25 / 53 | 0.013 |
| C7 Ö/Ğ | 0.668 | 0.592 | 0.668 | 1.000 | 1.000 | 89 / 40 | < 0.001 |
| NF double spaces | 0.222 | 0.180 | 0.232 | – | – | – | – |


### S3.3 Equivalence and non-inferiority (family F2)

| Condition | Δ accuracy 90% CI (pp) | TOST p | TOST p, Holm (F2) | Equivalence within ±2 pp | Lower 90% bound (pp) | Non-inferiority p, Holm |
| --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | [+0.11, +1.89] | 0.036 | 0.143 | equivalent (unadjusted) | +0.11 | < 0.001 |
| C3 ' | [−0.22, +2.23] | 0.090 | 0.158 | not shown | −0.22 | < 0.001 |
| C4 ` | [−0.11, +2.08] | 0.064 | 0.158 | not shown | −0.11 | < 0.001 |
| C5 ʼ | [−0.45, +1.58] | 0.012 | 0.059 | equivalent (unadjusted) | −0.45 | < 0.001 |
| C6 mixed | [+0.00, +2.00] | 0.053 | 0.158 | not shown | +0.00 | < 0.001 |
| C7 Ö/Ğ (exploratory) | [−1.12, +2.22] | 0.082 | – | not shown | −1.12 | 0.007 (unadj.) |


The joint (intersection–union) claim that all five apostrophe variants are equivalent within ±2 pp is not supported.

### S3.4 H1

| Predictor | Original (field-level, Python RNG) | Reanalysis (full input) | GEE, exchangeable (full input) |
| --- | --- | --- | --- |
| Boundary change b (per SD) | +0.18 [−0.06, +0.38] | +0.18 [−0.05, +0.38] | +0.08 [−0.10, +0.26] |
| \|Δn\| (per SD) | −0.07 [−0.32, +0.18] | −0.07 [−0.33, +0.16] | +0.05 [−0.14, +0.24] |
| Number of oʻ/gʻ (per SD) | +0.13 [−0.17, +0.41] | +0.13 [−0.17, +0.39] | +0.13 [−0.17, +0.43] |


| Tokenization measure | ρ with flip [95% CI] | Holm p (F3) | ρ with absolute confidence shift [95% CI] | Holm p (F3) |
| --- | --- | --- | --- | --- |
| Boundary change b | 0.022 [−0.010, 0.054] | 0.520 | 0.057 [0.030, 0.082] | < 0.001 |
| \|Δn\| | 0.020 [−0.014, 0.055] | 0.520 | 0.058 [0.029, 0.085] | < 0.001 |
| Token-id edit distance d | 0.034 [−0.020, 0.089] | 0.520 | 0.143 [0.079, 0.203] | < 0.001 |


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

| Condition | Δ accuracy, original analysis | Δ accuracy, reanalysis | Holm p, original (exact McNemar) | Holm p, reanalysis (cluster-adjusted) |
| --- | --- | --- | --- | --- |
| C2 ‘ | +1.0 [−0.1, +2.1] | +1.0 [−0.1, +2.1] | 1.000 | 0.862 |
| C3 ' | +1.0 [−0.4, +2.5] | +1.0 [−0.4, +2.5] | 1.000 | 1.000 |
| C4 ` | +1.0 [−0.3, +2.3] | +1.0 [−0.3, +2.3] | 1.000 | 1.000 |
| C5 ʼ | +0.6 [−0.7, +1.9] | +0.6 [−0.7, +1.8] | 1.000 | 1.000 |
| C6 mixed | +1.0 [−0.2, +2.2] | +1.0 [−0.2, +2.2] | 1.000 | 1.000 |
| C7 Ö/Ğ | +0.6 [−1.5, +2.6] | +0.6 [−1.5, +2.6] | 1.000 | 1.000 |
| NF double spaces | +1.0 [−0.4, +2.4] | +1.0 [−0.4, +2.5] | – | – |


Other changes from version 1: balanced-accuracy CI 54.4–60.9 → 54.4–61.0 (passage-cluster instead of
letter-stratified bootstrap). The re-implemented passage-cluster bootstrap (numpy, per-passage sums) gives 95% CIs that
differ from the original implementation by about 0.1 pp at most (largest: C7 − NF flip-rate difference [+3.0, +7.9] →
[+3.1, +7.8]; C5 − NF [−4.4, −0.4] → [−4.5, −0.6]; N − C6 [−1.7, +1.2] → [−1.8, +1.2]). All point estimates are
unchanged.

Contribution and tool-use details are provided separately with the submission.
