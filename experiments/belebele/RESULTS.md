# Main study results (protocol v2.0 §12): Belebele Uzbek, Qwen2.5-7B-Instruct

> **Note added 15 Dec 2026 (paper v2.0).** The numbers below are the pre-registered analysis and remain valid. A
> post-hoc reanalysis (`../../analysis/`, `../../docs/reanalysis_plan.md`) adds passage-aware tests (same conclusions),
> equivalence and non-inferiority analyses, and tokenization measures on the complete model input (same H1 result).
> "C2/C5 change token identity only" below means: same token count and boundaries, different token ids.


Run 15 Dec 2026, Colab Tesla T4, code d034ebb, 7,300 forward passes in 93 min. Raw outputs, logs and environment in
`outputs/run_d034ebb/` (unmodified upload); `summary_recomputed.json` is an independent re-run of
`analyze_belebele.py` here, identical to the Colab summary. Figure: `outputs/fig_effects.png`.

## Gates

T1 pass (no problems in 900 questions × 7 conditions), T2 pass (100 repeat questions, largest probability
difference 0.0), T3 pass. **V1 pass:** balanced accuracy on C1 57.7% (95% CI 54.4–60.9; plain accuracy 58.1%,
majority baseline 27.9%; recall A 121/206, B 152/251, C 152/246, D 98/197; probability mass on A–D ≈ 1.00).
So the results below are confirmatory, not merely descriptive.

## Effects vs C1 (900 questions; 95% passage-cluster bootstrap CIs)

| Condition | Accuracy change (points) | Answers changed | vs double-space control (points) | Harmful / helpful | MACS (× NF) | Mean token change Δn / boundary change |
| --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | +1.0 [−0.1, 2.1] | 4.9% [3.5, 6.3] | −2.9 [−4.9, −0.9] | 9 / 18 | 0.64 | −0.03 / 0.03 |
| C3 ' | +1.0 [−0.4, 2.5] | 6.6% [5.0, 8.3] | −1.2 [−3.1, 0.7] | 18 / 27 | 0.95 | −2.28 / 4.03 |
| C4 ` | +1.0 [−0.3, 2.3] | 6.4% [4.9, 8.1] | −1.3 [−3.3, 0.8] | 14 / 23 | 0.77 | −0.24 / 0.25 |
| C5 ʼ | +0.6 [−0.7, 1.9] | 5.3% [3.9, 6.9] | −2.4 [−4.4, −0.4] | 13 / 18 | 0.73 | 0 / 0 |
| C6 mixed | +1.0 [−0.2, 2.2] | 4.7% [3.3, 6.1] | −3.1 [−5.2, −1.1] | 11 / 20 | 0.78 | −0.52 / 0.86 |
| C7 Ö/Ğ (secondary) | +0.6 [−1.5, 2.6] | 13.2% [11.1, 15.5] | **+5.4 [3.0, 7.9]** | 41 / 46 | 2.13 | −10.6 / 14.9 |
| NF double spaces | +1.0 [−0.4, 2.4] | 7.8% [6.0, 9.7] | – | 17 / 26 | 1 | +10.3 / 5.1 |

Accuracy on C1: 58.1%. No McNemar test is significant after Holm (12 tests; all adjusted p = 1.0; smallest raw
p = 0.12, C2 vs C1).

## Hypotheses

- **H1 (association of tokenization change with answer change):** not supported for flips. Logistic regression
  (4,500 records, C2–C6): boundary change +0.18 log-odds per SD [−0.06, 0.38], |Δn| −0.07 [−0.32, 0.18].
  Spearman with flips: boundary 0.02 [−0.01, 0.06], |Δn| 0.02 [−0.01, 0.06]. Small positive associations with the
  size of the confidence shift: boundary ρ 0.06 [0.03, 0.08], |Δn| 0.06 [0.03, 0.09], token identity change
  ρ 0.14 [0.08, 0.20].
- **H2 (normalising mixed spelling recovers the loss):** not testable as intended: mixed spelling caused no loss
  (C1 − C6 = −1.1 points [−2.4, 0.1] on the 800 evaluation questions). N's form (chosen on 100 selection questions)
  was C3; N vs C6: −0.25 points [−1.7, 1.2], McNemar p = 0.87. Recovery R not reported (§8 rule).
- **H3 (Ö/Ğ lowers accuracy more than apostrophe variants):** not supported: accuracy +0.6 points, McNemar
  Holm p = 1.0. But Ö/Ğ changed 13.2% of answers, 5.4 points more than the double-space control (CI excludes 0),
  with confidence shifts 2.1× the control's; the changes went both ways (41 harmful, 46 helpful).

## Null-result plan (§2)

Met for the apostrophe variants: every accuracy change is within ±2 points and no variant changes more answers than
double spaces. Conclusion: for this model and benchmark, which apostrophe character is used for oʻ/gʻ does not
materially change answers.

## Robustness (§12.7)

Without the 8 questions that contain a machine-labelled exception site (n = 892), every accuracy change and flip rate
moves by at most 0.12 points.

## Not pooled: the TUMLU pilot

See `../pilot/RESULTS.md` (100 questions; V1 failed for both models; descriptively the same pattern: apostrophe
variants changed fewer answers than double spaces, Ö/Ğ more).
