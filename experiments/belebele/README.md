# Main study: Belebele Uzbek, Qwen2.5-7B (protocol v2.0, `docs/proposal.md` §12)

After the TUMLU pilot ended in NO-GO (`../pilot/RESULTS.md`), protocol §10 prescribes this redesign.

| File | Purpose |
| --- | --- |
| `bb.py` | pinned Belebele file, oʻ/gʻ canonicalisation with the machine exception list, passage-level selection/evaluation split, prompt |
| `check.py` | T1/T3 checks on all 900 questions (no GPU); `outputs/check_report.json` is the local result |
| `run_belebele.py` | the run (resumable), same scoring and model loading as the pilot |
| `analyze_belebele.py` | gates, V1, effects with passage-cluster bootstrap CIs, Holm-corrected McNemar, H1–H3, robustness |
| `belebele_colab.ipynb` | one-click Colab notebook (T4) |

Local checks (14 Dec 2026): 900 questions, 488 passages, 9,263 oʻ/gʻ sites (+ 8 exception occurrences left
unchanged, in questions 113, 114, 116, 117, 296, 297, 314, 315); every condition changes only oʻ/gʻ sites and maps
back to C1; NF places all k spaces in every question; selection set 100 questions (passage-level), evaluation 800.
Median prompt 361 Qwen tokens. Mean tokenization change vs C1 (Qwen, per question): C3 Δn −2.3, boundary change
4.0; C2/C5 change token identity only; C7 Δn −10.6; NF Δn +10.3.

The analysis script was tested end to end on synthetic outputs of full size; the run script on a small CPU model,
including resuming after an interruption.

**Labels are machine-made.** Which apostrophes are oʻ/gʻ was decided from Uzbek Wikipedia spelling plus an AI review
(`../annotation/machine_labels.py`), not by native speakers; see protocol §12.2.
