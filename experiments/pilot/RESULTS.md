# Pilot results and decision (protocol v1.1 §10)

Run 3, 14 Dec 2026, Colab Tesla T4, code e66585f, raw outputs in `outputs/run3_e66585f/` (unmodified upload).
Earlier attempts (`run1_93226c1`, `run2_31b27c3`) failed to load Llama-Uz and are kept for the record.
`analyze.py` was re-run independently on the raw files and gives the same result.

## Decision: NO-GO (pre-registered rule)

V1 fails for both models: neither reaches 40% balanced accuracy on C1. Protocol §10 then prescribes a redesign:
Belebele as primary dataset with Qwen2.5-7B only. The full TUMLU experiment is not run.

## Gates

| | Qwen2.5-7B-Instruct | Llama-3.1-8B-Instruct-Uz |
| --- | --- | --- |
| T1 round trip | pass (all items) | pass |
| T2 repeat run | pass (max prob. diff 0.0) | pass (0.0) |
| T3 4 options + gold | pass | pass |
| T4 projected full run | 0.85 h (pass) | 0.80 h (pass) |
| Balanced accuracy C1 [95% CI] | 39.2% [28.7, 49.5] | 27.2% [18.6, 36.7] |
| V1 band | 35–40%: primary, does not pass V1 | < 35%: exploratory |
| Plain accuracy C1 (majority baseline 49%) | 42% | 35% |
| Recall A / B / C / D | 7/21, 26/49, 6/11, 3/19 | 5/21, 25/49, 2/11, 3/19 |
| Mean probability mass on A–D | 1.00 | 0.74 |

Qwen's predictions and probabilities are identical in runs 1, 2 and 3 (all 900, largest difference 0.0).

## Pre-specified effect metrics (primary analysis, 98 NF-complete items)

Flip rate vs C1 (delta vs NF in points):

| | C2 | C3 | C4 | C5 | C6 | C7 (secondary) | NF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | 4% (−7.1) | 6% (−5.1) | 6% (−5.1) | 6% (−5.1) | 2% (−9.2) | 14% (+3.1) | 11% |
| Llama-Uz | 3% (−8.2) | 5% (−6.1) | 5% (−6.1) | 5% (−6.1) | 6% (−5.1) | 19% (+8.2) | 11% |

Effect criterion (C2, C3, C6): not met in either model, in the primary or the secondary (all-items) analysis.
MACS of every apostrophe condition was below NF's (ratios 0.47–0.77). N's form on pilot items: Qwen C1,
Llama-Uz C4 (mean p_gold of C1–C5 within 0.002 of each other, so this choice is close to arbitrary).

## Descriptive observations (not evidence for any hypothesis; both models are near chance)

- Swapping the apostrophe character moved fewer answers than adding double spaces, in both models.
- Ö/Ğ (C7) moved more answers than the double-space control (Qwen +3.1, Llama-Uz +8.2 points), with no
  significant accuracy change (McNemar p = 0.75 and 0.42).
- Size of tokenization change was associated with confidence shift (Spearman ρ 0.14–0.34, CIs above 0) but not
  with flips (CIs include 0), with near-chance models.
