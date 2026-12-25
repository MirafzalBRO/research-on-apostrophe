# Post-hoc reanalysis (version 2.0 of the paper), 15 December 2026

**Status: post hoc.** Everything in this document was decided after the Belebele results (run `d034ebb`) were known.
It does not amend the pre-registered protocol (`proposal.md` §12), which is left unchanged. The pre-registered analysis
(`experiments/belebele/analyze_belebele.py`) is kept and still reproduces `summary.json` exactly. All new analyses live
in `analysis/` and are labelled "reanalysis" in the paper.

## Trigger

A review of version 1 of the paper raised: (A) an incorrect statement that C5 yields the same tokens as C1 and
tokenization measured on isolated fields; (B) McNemar tests that ignore that questions share passages, no equivalence
analysis, and unclear multiplicity; (C) machine-made apostrophe labels; (D) numerical consistency.

## Decisions and justification

| ID | Decision | Justification | Alternatives considered |
| --- | --- | --- | --- |
| A1 | Recompute Δn, boundary change *b* and token-id edit distance *d* on the complete chat-template input; verify recorded `n_prompt_tokens` and field-level values | The model sees the complete input; isolated fields lack the leading space each field has in the prompt | Keep field-level only: rejected, it is not what the model saw |
| A2 | State token count, boundaries and identities separately; correct the C5 claim | C5 has identical count and boundaries but a different mark token in every question with oʻ/gʻ | – |
| B1 | Replace exact McNemar by the cluster-adjusted McNemar test (Durkalski et al. 2003) within the same 12-test Holm family; confirm with a passage-level sign-flip randomization test (100,000 draws) | 412 passages carry two questions; within-passage correlation invalidates the independence assumption. Durkalski's statistic is the standard clustered matched-pair test; the randomization test needs no asymptotics | GLMM with passage random effect: heavier, convergence issues with rare discordance; GEE: used for H1 instead |
| B2 | Passage-cluster bootstrap CI for balanced accuracy | Same clustering argument | – |
| B3 | TOST equivalence and one-sided non-inferiority, margin ±2 pp | The margin is the one pre-registered in the null-result plan (§2), so it was not chosen after seeing data; equivalence needs 90% CIs (Schuirmann 1987) | Smaller margin (1 pp): not pre-specified, and the study is not powered for it |
| B4 | Equivalence decision = 90% cluster-bootstrap CI inside (−2, +2) **and** cluster-robust TOST p < 0.05 | Conservative when the two disagree at the boundary (C6) | Either criterion alone |
| B5 | Multiplicity families F1 (pre-registered 12 tests), F2 (5 equivalence + 5 non-inferiority), F3 (6 Spearman, exploratory), F4 (6 flip-vs-NF tests, exploratory); Holm within each | Families follow the questions asked; Holm controls the family-wise error without independence assumptions | Bonferroni (more conservative, same decisions); BH (controls FDR, not appropriate for confirmatory claims) |
| B6 | H1: repeat the pre-registered logistic model with full-input measures; add GEE with exchangeable passage correlation; report correlation and VIF of predictors; condition fixed effects as exploratory | Each question contributes 5 records (C2–C6); predictors are collinear | Mixed-effects logistic: similar, less transparent |
| C1 | Audit counts from the source file; re-run the machine-labelling script on the pinned Wikipedia file; prepare a stratified native-speaker validation set; do not claim validation happened | No native-speaker labels exist | – |
| D1 | `analysis/verify_manuscript.py` checks 73 numbers in the text against result files; tables are generated | Prevents drift between text and results | Manual checking only |

## What did not change

Hypotheses, conditions, exclusions, thresholds (V1 40%, ±2-pp margin), the H2 selection/evaluation split and the H3
rule. No model inference was repeated: re-tokenization showed that the recorded inputs are exactly those produced by
the code, and all analyses need only the recorded probabilities.

## Result of the reanalysis

No pre-registered conclusion changed. Added findings: all five apostrophe variants are non-inferior to C1 (margin 2 pp);
two-sided equivalence is shown for C2 and C5 before, and for none after, Holm correction; C7 changes significantly more
answers than the double-space control, and C2, C5, C6 significantly fewer. See `analysis/results/reanalysis.json` and
supplement S6 for every original and revised value.
