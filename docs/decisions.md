# Decision log

Technical decision log. Original contribution records are supplied separately with the submission.

## Decisions made

| Date | Decision | Reason |
| --- | --- | --- |
| 2026-12-10 | Topic: how Uzbek spelling and script variation affect AI tokenization and accuracy (shortlist "Idea 1") | Fits team interests, public data, free tools, no human subjects |
| 2026-12-13 | Do not study token cost alone | Already measured by Gorgona AI 2026 [R3]; cross-language tokens-vs-accuracy already studied [R2] |
| 2026-12-13 | Primary focus: oʻ/gʻ apostrophe and orthographic variants and their effect on model answers | Only gap with no prior study found |
| 2026-12-13 | Include Ö/Ğ (officially adopted forms) as an additional condition, not a separate research question | Keeps one focused question; timely after the October 2026 alphabet law [R15] |
| 2026-12-13 | Treat Kletz et al. 2026 [R11] as relevant prior work and compare against it | Closest study on script effects; shows quality fairly stable across whole-script changes |
| 2026-12-13 | Initialise this repository with proposal, literature and references; no experiments yet | Repository was empty; novelty to be confirmed before implementation |
| 2026-12-13 | Apostrophe variants C1–C6 are primary; Ö/Ğ (C7) secondary; full reform with Ş/Ç (C8) exploratory only, no hypothesis test | Only C1–C6 change nothing but the mark; Ö/Ğ test unseen orthography; Ş/Ç touch sh/ch in 599/700 items and would confound (proposal §3) |
| 2026-12-13 | Tutuq belgisi and "ng" are never changed | Law OʻRQ-1184 keeps ʼ; ng spelling unchanged; keeps the manipulation to oʻ/gʻ only |
| 2026-12-13 | Primary dataset TUMLU-mini `uzbek` (CC BY 4.0, commit 3523de7); Belebele `uzn_Latn` (CC BY-SA 4.0, commit c8e56b6) secondary | Both verified to contain Uzbek Latin; Belebele's ASCII apostrophes need tutuq disambiguation first |
| 2026-12-13 | Models: Qwen2.5-7B, Llama-3.1-8B-Instruct-Uz, Llama-3.1-8B, Gemma-2-9B (primary); Qwen2.5-1.5B/3B (size series); pinned commits; no API models | Open weights, pinned and reproducible; Uzbek-tuned vs base pair shares a tokenizer |
| 2026-12-13 | Zero-shot, English instruction, next-token letter probabilities; no chain-of-thought | Few-shot examples would also be manipulated; deterministic; cheap (proposal §7) |
| 2026-12-13 | Noise floor = k double spaces at random word boundaries (k = oʻ/gʻ count) | Meaning-neutral, non-orthographic, adds tokens; effects must exceed it |
| 2026-12-13 | Pilot go/no-go rules fixed in advance (proposal §10) | Avoids deciding after seeing results |
| 2026-12-13 | Pilot adds C4 and C5; V1 kept at 40% with the 49% always-B baseline reported beside it  | N must be chosen on pilot items; changing a pre-registered gate after seeing gold answers is harder to defend |
| 2026-12-13 | Protocol v1.1: V1 uses balanced accuracy on C1 (≥ 40% pass, < 35% exploratory) with class counts and intervals | Always-B scores 49% plain accuracy on pilot items; balanced accuracy puts any question-ignoring strategy at 25% |
| 2026-12-13 | Protocol v1.1: N's form chosen on the 100 pilot items by mean p_gold; H2 tested only on the 454 held-out items; pilot gives no H2 evidence | Prevents selection leaking into evaluation |
| 2026-12-13 | Protocol v1.1: items where NF cannot place all k spaces (516, 618, 622) are left out of primary NF comparisons and kept in a secondary analysis | Item 622's NF equals C1 and can never flip, which would lower the noise floor |
| 2026-12-13 | Protocol v1.1: H1 restated as association between size of tokenization change (count Δn, boundary change b; identity d descriptive) and answer change; no causal claims | No apostrophe variant adds tokens vs C1 in either pilot model; Qwen's C2/C5 change token identity only |
| 2026-12-15 | Belebele main run complete (code d034ebb): gates and V1 pass; apostrophe variants have no material effect (null-result plan met); H1–H3 not supported; Ö/Ğ changes more answers than the control without changing accuracy | `experiments/belebele/RESULTS.md` |
| 2026-12-14 | Belebele redesign approved | Protocol v2.0 records the design used for the main experiment |
| 2026-12-14 | Protocol v2.0 = §12, written before any Belebele inference: Qwen2.5-7B only, all 900 questions, passage-level selection split for N, passage-cluster bootstrap CIs, V1 on all 900 | §10 NO-GO rule; questions sharing a passage are not independent |
| 2026-12-14 | **Deviation:** apostrophe sites labelled by machine (Uzbek Wikipedia spelling + AI review) instead of native speakers; 4 sites (8 occurrences) are not oʻ/gʻ | Labels are reported as machine-made with a robustness check (§12.7). Native-speaker sheets remain in `experiments/annotation/` |
| 2026-12-14 | Pilot run 3 (code e66585f): **NO-GO** by the pre-registered rule | V1 failed for both models (balanced accuracy Qwen 39.2%, Llama-Uz 27.2%); see `experiments/pilot/RESULTS.md` |
| 2026-12-13 | Pilot code ready (`experiments/pilot/`); execution environment is Colab on a T4 | GPU required for inference |
| 2026-12-15 | Post-hoc reanalysis v2.0 in `analysis/`, documented in `docs/reanalysis_plan.md`; protocol §12 left unchanged | Review found a wrong C5 tokenization claim, McNemar tests ignoring passage clustering, no equivalence analysis |
| 2026-12-15 | Cluster-adjusted McNemar (Durkalski 2003) + passage sign-flip test replace exact McNemar in family F1; same Holm family | 824 of 900 questions share a passage. No conclusion changed |
| 2026-12-15 | Equivalence (TOST) and non-inferiority use the pre-registered ±2-pp margin (§2); no new margin chosen | Avoids choosing a margin after seeing results |
| 2026-12-15 | Model inference not repeated | Re-tokenization reproduces every recorded input length; recorded probabilities suffice for every analysis |
| 2026-12-15 | Native-speaker validation prepared (379 site types, `experiments/annotation/VALIDATION.md`), **not performed** | Labels remain machine-made; reported as an outstanding limitation |

## Still open (blockers and checks)

1. **Gated model access:** someone on the team must request access to meta-llama/Llama-3.1-8B-Instruct and google/gemma-2-9b-it on Hugging Face. This does not block the pilot.
2. **Gorgona AI full report [R3]:** the English PDF is located in its public Drive folder, but this 11 MB PDF could not be text-extracted automatically. A team member should read it and record which apostrophe characters it tested.
3. **Belebele tutuq word list:** a native speaker must list words where ' after o/g is a tutuq belgisi (for example moʼtabar) before Belebele is used.
4. **Ş/Ç code points:** confirm cedilla forms (U+015E/U+00C7) by copying from the official law text before C8.
5. **Uzbek-tuned model card:** training data and script not yet verified.
6. **Repository licence:** approved by the author on 15 Dec 2026 (MIT for code, CC BY 4.0 / CC BY-SA 4.0 for content).
7. **Paper:** version 2.0 in `manuscript/`; all required approvals obtained (15 Dec 2026). Released as `v2.0.0`; Zenodo deposit prepared, not published.
8. **Native-speaker validation** of the apostrophe labels (`experiments/annotation/VALIDATION.md`): outstanding.
9. **Replication with more models** (for peer review): not run; needs a GPU (Colab notebook exists).

## 2026-12-15: Closest prior work found after the experiments (R21)

During a plagiarism and originality check, a web search found R21 (Yoldoshxojayev 2026, public GitHub repository with a paper draft, November 2026). It tests six open models on Belebele uzn_Latn with apostrophe variants, a random mix, the full 2026 alphabet, each half of the reform and Cyrillic, using letter log-probability scoring, McNemar with Holm and a passage-cluster bootstrap. It reports no significant apostrophe effect and a significant 3.1–9.6 point drop for the full new alphabet; for Qwen 2.5 7B, Ö/Ğ alone gave −1.2 points (not significant), consistent with our C7 (+0.6). Our study was designed and run without knowledge of R21 (our searches on 13 Dec did not find it). Decision: the paper drops the claim that no such study exists, cites R21 as the closest prior work, presents our study as an independent replication on one model that adds the double-space control, flip/confidence measures and the tokenization-change test, and notes that our C7 covers only Ö/Ğ, not Ş/Ç. No text was copied from R21.
