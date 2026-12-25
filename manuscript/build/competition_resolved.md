---
title: "Does the apostrophe matter? Uzbek oʻ/gʻ spelling and the answers of a large language model"
author:
  - "Rustamjonov Mirafzal (team captain), 11th grade, Angren specialized school, Uzbekistan"
date: "Category 5: Informatics / Artificial intelligence · Version 2.0, December 2026"
lang: en
---

**Supervisor:** Amanova Zulxumor.
**Correspondence and materials:** <https://github.com/MirafzalBRO/research>

## Abstract

Uzbek writes the letters oʻ and gʻ with an apostrophe-like mark, but several different characters are used for it in
practice, and a 2026 law replaces both letters with Ö and Ğ. We asked whether a large language model changes its answer
to the same question when only this mark changes. In all 900 Uzbek questions of the Belebele reading-comprehension
benchmark we rewrote the 9,263 occurrences of oʻ/gʻ with five apostrophe characters, a random mixture of them, and Ö/Ğ,
and compared each version with the official spelling; a meaning-neutral control doubled the same number of spaces.
Qwen2.5-7B-Instruct was scored deterministically by answer-letter probabilities under a protocol fixed in advance.
Balanced accuracy in the official spelling was 57.7% (chance 25%). No apostrophe variant reduced accuracy (changes
+0.6 to +1.0 percentage points, pp); no accuracy difference was significant after passage-aware adjustment and Holm
correction; every variant was non-inferior with a pre-specified 2-pp margin, although two-sided equivalence within
±2 pp was not established after multiplicity correction. Apostrophe variants changed 4.7–6.6% of answers, no more than
the control (7.8%), and the size of the tokenization change did not predict which answers changed (odds ratio per SD
1.20, 95% CI 0.95–1.47). Ö/Ğ left accuracy unchanged (+0.6 pp, 95% CI −1.5 to +2.6) but changed 13.2% of answers,
5.4 pp more than the control (95% CI 3.1–7.8). The findings concern one model, one task and machine-labelled
apostrophe positions.

**Keywords:** Uzbek; orthographic variation; apostrophe; tokenization; robustness; large language models; Belebele;
alphabet reform

## 1. Introduction

The official Uzbek Latin alphabet writes two letters, oʻ and gʻ, with the modifier letter turned comma ʻ (U+02BB).
In everyday text the same position is filled by the left single quotation mark ‘ (U+2018), the ASCII apostrophe
' (U+0027), the grave accent ` (U+0060), the modifier letter apostrophe ʼ (U+02BC) or the right single quotation mark
’ (U+2019). Public benchmarks reflect this: the TUMLU-mini Uzbek test set writes 2,310 of its 2,361 oʻ/gʻ marks with
‘ (U+2018) [1, 22], whereas the Uzbek portion of Belebele [2] writes 9,243 of 9,271 apostrophe-like marks after o or g
with the ASCII apostrophe. In October 2026 Uzbekistan adopted a law that replaces oʻ and gʻ by Ö and Ğ, and sh and ch
by Ş and Ç [14].

For a human reader these characters are interchangeable. For a language model they are not: each is a different
Unicode code point, and the tokenizer can map them to different token identities, different token boundaries and a
different number of tokens. Earlier work established that Uzbek text is comparatively expensive to tokenize and that
consistent apostrophes reduce token counts by a few percent [6, 20], but the answer quality of models under these
variants was examined only recently [5]. The present study asks:

**Research question.** When only the character used for oʻ and gʻ changes, does a large language model change which
answer it chooses on the same multiple-choice question? Is the size of any change associated with how much the spelling
changes the model's tokenization? As a secondary question: does writing these letters as Ö and Ğ change answers?

Three hypotheses were specified before data collection (Section 3). The study was run on one open model and one
reading-comprehension benchmark; Section 13 discusses what this does and does not allow us to conclude. This version
of the paper (2.0) adds a post-hoc reanalysis that corrects a tokenization statement, replaces tests that assumed
independent questions, and adds equivalence and non-inferiority analyses. All original results are preserved and
compared with the revised ones (Section 15.1, Supplement S6).

## 2. Related work

**Closest prior work.** Yoldoshxojayev [5] independently evaluated six open models on the same Belebele questions in the
official spelling, three apostrophe variants, a random mixture, the full 2026 alphabet, each half of the reform and
Cyrillic, using letter log-probability scoring with McNemar tests and a passage-cluster bootstrap. That work, a public
repository with a paper draft that has not been peer reviewed, reports no significant apostrophe effect and accuracy
losses of 3.1–9.6 pp for the full new alphabet. For Qwen2.5-7B, Ö/Ğ alone changed accuracy by −1.2 pp (not
significant). We learned of [5] only after our experiment was complete (decision log, 15 December 2026). Our study therefore does not
claim to be the first test of apostrophe variants; it is an independent replication on one of the same models with a
different prompt format and implementation, and it adds (i) a meaning-neutral control with the same number of edits,
(ii) answer-flip and confidence-shift measures in addition to accuracy, (iii) a test of whether the size of the
tokenization change predicts which answers change, and (iv) passage-aware paired inference with equivalence and
non-inferiority analyses.

**Token cost of Uzbek.** An industry report by Gorgona AI measured token counts for 15 tokenizers, including
apostrophe variants and the new alphabet, and reports that consistent apostrophes save up to about 5% of tokens; we
could read only press summaries of this report, which state that answer quality was not evaluated [6]. A study
deposited on Zenodo [20] and a public repository [21] similarly measure tokenization cost of the current and reformed
alphabets without evaluating answers.

**Tokenization and accuracy across languages.** Galyukshev and Alimova [7] relate tokenizer and entropy features to
accuracy across eight Turkic languages in 12 script varieties, including Uzbek Latin and Cyrillic; TokLens [11] and the
Token Tax study [12] make related cross-language comparisons. These analyses compare languages and scripts rather
than manipulating a single orthographic feature within one language, which is the design used here.

**Uzbek benchmarks and alphabets.** TUMLU [1] evaluates Turkic languages with native exam questions and reports small,
inconsistent differences between Uzbek Latin and Cyrillic. UzBLiMP [8] provides grammatical minimal pairs in three
Uzbek alphabets and finds that larger open models scored by sentence probability lose accuracy on the reformed
alphabet, while prompted chat models do not.

**Character-level noise and scripts.** Lookalike (homoglyph) substitutions in English text can sharply reduce model
accuracy [9]; apostrophe normalisation had no effect on Ladin variety identification [10]; and whole-script changes
leave answer quality fairly stable in five other languages [13]. Multiple-choice evaluation of LLMs is itself sensitive
to surface features such as option identifiers [19], which motivates the meaning-neutral control used here.

## 3. Research questions and hypotheses

The hypotheses below were specified before any Belebele inference (protocol v2.0, `docs/proposal.md` §2, §8, §12).

- **H1 (association).** Across question–condition records for the apostrophe variants C2–C6, a larger tokenization
  change relative to C1 (boundary change *b* and absolute count change |Δn|) is associated with a higher probability
  that the answer changes, and with a larger confidence shift. This is a test of association, not of cause.
- **H2 (normalisation).** Normalising mixed spelling (C6) to a single form (N) recovers at least half of the accuracy
  lost to mixed spelling (recovery *R* ≥ 0.5 and a significant N-vs-C6 test).
- **H3 (secondary).** Ö/Ğ (C7) lowers accuracy more than any apostrophe variant.
- **Null-result plan.** If every apostrophe variant changes accuracy by less than ±2 pp and changes no more answers than
  the control, we report that apostrophe variation does not materially change this model's answers.

The ±2-pp margin in the null-result plan is the equivalence margin used in Section 10. It was fixed in advance; it
corresponds to about 18 of 900 questions and is roughly the size of the differences reported between scripts for
comparable models [1, 5].

## 4. Methodology

The study is a within-item experiment: every question is presented in all conditions, which differ only in the
characters used at oʻ/gʻ positions (or, for the control, in added spaces). Because the model is scored
deterministically, every difference between two conditions on the same question is caused by the text change and not
by sampling noise. Figure 1 shows how one phrase is tokenized in each condition.

![**Figure 1.** Qwen2.5 tokenization of three Uzbek words under each spelling condition (one box per token). The apostrophe variants C2–C5 keep the token count and token boundaries of C1 for these words but replace the mark by a different token identity; C7 removes the mark and re-segments the word. Generated by `analysis/figures.py`.](figures/fig1_tokenization_examples.png){width=100%}

**Conditions.** Table 1 lists the conditions. C1 is the official spelling and the baseline. C2–C5 replace every
oʻ/gʻ mark by one alternative character; C6 draws one of C1–C5 independently for every occurrence (seeded per
question); C7 writes Ö/Ğ (precomposed code points). NF is C1 plus *k* doubled spaces at randomly chosen word
boundaries, where *k* is the number of oʻ/gʻ occurrences in the question; it adds about as many tokens as C7 removes but
changes no letter. N re-uses the text of the single form selected for H2 (Section 7), so it needed no extra inference.
Only o/g + mark positions change; the tutuq belgisi and every other apostrophe are left exactly as in the source.

**Table 1.** Experimental conditions.

| Code | oʻ/gʻ written as | Code point | Role |
| --- | --- | --- | --- |
| C1 | oʻ gʻ | U+02BB | Baseline (official form) |
| C2 | o‘ g‘ | U+2018 | Apostrophe variant |
| C3 | o' g' | U+0027 | Apostrophe variant (Belebele's own form) |
| C4 | o\` g\` | U+0060 | Apostrophe variant |
| C5 | oʼ gʼ | U+02BC | Apostrophe variant (same character as the tutuq belgisi) |
| C6 | per occurrence one of C1–C5 | seeded | Mixed spelling |
| C7 | Ö ö Ğ ğ | U+00D6/F6, U+011E/1F | Secondary: 2026 alphabet letters |
| NF | C1 + *k* doubled spaces | U+0020 | Meaning-neutral control |
| N | C6 normalised to one form | form chosen on held-out set | H2 only |

## 5. Dataset and annotation

**Data.** We used Belebele [2] (`facebook/belebele`, configuration `uzn_Latn`, Hugging Face revision
`c8e56b6f`, file SHA-256 `4dfc231d…19202`, licence CC BY-SA 4.0): 900 four-option questions on 488 passages from
FLORES-200; 412 passages carry two questions and 76 carry one. The gold answers are distributed A 206, B 251, C 246,
D 197, so always choosing the most frequent letter yields 27.9%.

**Finding oʻ/gʻ.** Belebele uses the ASCII apostrophe both for oʻ/gʻ and, after other letters, for the tutuq belgisi,
so every o/g + apostrophe needs a label. The file contains 9,271 occurrences of o, O, g or G followed by an
apostrophe-like mark (9,243 U+0027 and 28 U+02BB) in 898 questions. They belong to 1,695 *site types* (a lower-cased
word form plus the position of the mark; 1,632 distinct word forms). A further 982 apostrophe-like marks follow other
letters (978 U+0027, 4 U+02BC); they are never changed.

**Labelling (deviation from protocol).** The protocol required two native-speaker annotators; this did not happen.
Instead every site type was labelled by machine (`experiments/annotation/machine_labels.py`):

1. *Corpus vote.* In the Uzbek Wikipedia snapshot [15], which mostly distinguishes ʻ/‘ (oʻ/gʻ) from ʼ/’ (tutuq), a site
   type was labelled oʻ/gʻ if that word was spelled with ʻ/‘ at that position at least as often as with ʼ/’. This
   decided 1,609 site types (772 with no tutuq-style spelling at all, 818 with ≥ 95% oʻ/gʻ spellings, 19 with lower
   margins, all of which were nevertheless decided as oʻ/gʻ).
2. *Default and AI review.* The 86 site types absent from Wikipedia were reviewed by an AI model (Claude), not a
   native speaker. Four were judged not to be oʻ/gʻ and left unchanged: two foreign surnames (O'Shannessi, O'Flinning)
   and two suffix separators after foreign names (Buffalo'dan, Radio'da); together 8 occurrences in 8 questions. The
   other 82 (145 occurrences) were labelled oʻ/gʻ by a default rule; no per-item reasoning was recorded for them.

Thus 9,271 − 8 = **9,263 occurrences were modified** in every condition. Re-running the labelling script on the pinned
Wikipedia file reproduces all 1,695 labels exactly. The labels have not been validated by any native speaker. A
stratified validation set of 379 site types (all 279 with the weakest evidence plus 100 random others, 1,064
occurrences) and blinded sheets for two annotators are provided (Supplement S4); this validation is outstanding.

## 6. Experimental setup

**Model.** Qwen2.5-7B-Instruct [3] (Hugging Face revision `a09a3545`, Apache-2.0), loaded with 4-bit NF4 weight
quantization [4] and float16 computation (bitsandbytes 0.51.0, transformers 5.27.1, torch 2.14.1, CUDA 13.0) on a single
NVIDIA T4 GPU (Google Colab). The model was chosen because it is open, widely used, and runs on free hardware.

**Prompt.** Each question was formatted as a single user turn with the model's own chat template (including its
default system message): "The following is a passage in Uzbek, followed by a multiple-choice question about it. Answer
with the letter of the correct option only." followed by `Passage:`, `Question:`, options `A.`–`D.` and `Answer:`.
The instruction is identical in all conditions.

**Scoring.** One forward pass per question and condition, batch size 1, no padding and no sampling. The prediction is
the letter with the highest logit among the single tokens A, B, C and D at the first assistant position; the reported
probabilities are a softmax over these four logits. The total probability the full softmax assigns to the four letters
averaged 1.00 in C1, so the model almost always intended to answer with a letter. In total 7,300 forward passes were
run: 8 scored conditions × 900 questions plus a repeat of C1 on the 100 selection questions (determinism check).

**Quality gates (pre-registered).** T1: every converted text maps back to C1 byte-for-byte and differs from C1 only at
oʻ/gʻ positions; T2: the repeated C1 run gives identical probabilities (tolerance 10⁻³); T3: four options and one gold
letter per question; V1: balanced accuracy on C1 ≥ 40%, below which results would be descriptive only.

## 7. Measures and statistical methods

**Outcome measures (per condition *c*, relative to C1).** Accuracy change; *flip rate*, the share of questions whose
predicted letter differs from C1; *harmful* (correct → wrong) and *helpful* (wrong → correct) flips; and *MACS*, the
mean absolute change in the probability of the gold letter, reported as a ratio to the control's MACS.

**Tokenization measures.** For every question and condition we tokenized the *complete model input* (chat template,
system message, instruction, passage, question and options) and computed: Δn, the change in the number of tokens;
*b*, the number of token-end positions present in one tokenization but not in the other after mapping the condition's
character positions to C1; and *d*, the Levenshtein distance between the two token-id sequences, which captures a
different token at the same place. These three quantities measure different things: two texts can have the same token
count and boundaries but different token identities (as C5 does in every question).

**Pre-registered inference.** The protocol specified 95% CIs from a passage-cluster bootstrap (10,000 resamples) and
exact McNemar tests [16] of each condition against C1 and against NF, Holm-corrected [18] within one family of 12 tests
(C2–C7 vs C1 and vs NF, family F1). H1 was tested by a logistic regression of flip on *b*, |Δn| and the number of oʻ/gʻ
occurrences (all standardised) over the 4,500 C2–C6 records, with passage-cluster bootstrap CIs, and by Spearman
correlations.

**Revised inference (post hoc, this version).** The exact McNemar test assumes independent pairs, but 824 of the 900
questions share their passage with another question. We therefore replaced it, without changing the family or the
correction, by the cluster-adjusted McNemar test of Durkalski et al. [17], which compares the sum over passages of the
within-passage difference in discordant pairs with its empirical variance, and confirmed every result with a
passage-level sign-flip randomization test (100,000 draws). The bootstrap was re-implemented on passage sums; its CIs
agree with the original ones to within about 0.1 pp. Balanced accuracy, originally given a CI from a bootstrap stratified by
gold letter, now also has a passage-cluster CI.

Because a non-significant difference is not evidence of no difference, we added two analyses that use the
pre-registered ±2-pp margin: (i) two-sided *equivalence* by two one-sided tests (TOST) [23], declared when the 90%
cluster-bootstrap CI of the accuracy difference lies inside (−2, +2) pp and the cluster-robust TOST p-value is below
0.05; and (ii) one-sided *non-inferiority* for harm, i.e. the accuracy difference exceeds −2 pp. Both are reported per
variant with Holm correction over the five apostrophe variants (family F2); the joint claim that all five variants are
equivalent is an intersection–union test and requires each of the five to be equivalent at α = 0.05.

The protocol compared flip rates with the control descriptively; we add a passage-adjusted McNemar test of the paired
flip indicators of each condition against NF, Holm-corrected over C2–C7 (family F4, exploratory). For H1 we repeat the
pre-registered regression with tokenization measures recomputed on the complete input, fit a generalised estimating
equation (GEE) model [24] with exchangeable within-passage correlation as a model-based check, report collinearity,
and treat the six Spearman correlations as one Holm family (F3, exploratory). All p-values are two-sided unless stated.
All revised analyses are labelled as such and were specified after the original results were known (Supplement S1).

**Pre-specified H2 and H3 procedures.** For H2, passages were shuffled with a fixed seed and taken until at least 100
questions were covered (selection set, 100 questions); N's form is the C1–C5 form with the highest mean gold-letter
probability on the selection set, and H2 is evaluated on the remaining 800 questions. *R* is reported only if the CI of
acc(C1) − acc(C6) excludes 0. H3 is supported only if C7's accuracy drop is significant after Holm and its CI-separated
from the largest apostrophe drop.

## 8. Pilot study

The original design used TUMLU-mini [1, 22] (exam questions without passages) with Qwen2.5-7B-Instruct and the
Uzbek-tuned Llama-3.1-8B-Instruct-Uz, and a pre-registered go/no-go rule on 100 stratified questions. The technical
gates passed, but the validity gate failed for both models: balanced accuracy on C1 was 39.2% [28.7, 49.5] for Qwen
and 27.2% [18.6, 36.7] for Llama-Uz, below the 40% threshold. As specified in advance, the full TUMLU experiment was
not run and the study switched to Belebele with Qwen only (protocol §10, §12). The pilot is reported for completeness
and is not pooled with the main study. Descriptively it showed the same pattern: on the 98 questions where the control
could place all spaces, apostrophe variants changed 2–6% of answers, the double-space control 11%, and Ö/Ğ 14% (Qwen)
and 19% (Llama-Uz). Two earlier pilot attempts failed for a technical reason (a leftover adapter file in the Uzbek
model's repository); all three runs are preserved in the repository.

## 9. Results

### 9.1 Quality gates

All gates passed. Every condition changed only oʻ/gʻ positions and mapped back to C1 (T1, 900 questions × 7 converted
conditions); the repeated C1 run reproduced every probability exactly (T2, largest difference 0.0); every question had
four options and one gold letter (T3). Balanced accuracy on C1 was 57.7% (95% passage-cluster CI 54.4–61.0; the
original stratified bootstrap gave 54.4–60.9), plain accuracy 58.1% [54.8, 61.4], against 25% for any strategy that
ignores the question and 27.9% for the majority letter; V1 passed. The two questions that contain no oʻ/gʻ gave
identical outputs in C1–C7, as required.

### 9.2 Tokenization

Table 2 summarises how each condition changes the complete model input. C5 (ʼ) never changes the token count or token
boundaries, but in every question that contains oʻ/gʻ it changes the identity of each mark token (mean *d* = 10.29,
equal to the mean number of occurrences). C2 behaves almost identically. C3 (') changes boundaries in 85% of questions
and removes 2.3 tokens on average, because the ASCII apostrophe merges with neighbouring characters in some words. C7
removes 10.6 tokens and changes 14.9 boundaries per question; NF adds 10.3 tokens.

**Table 2.** Tokenization change relative to C1 on the complete model input (900 questions; means per question).
*d*: token-id edit distance.

| Condition | Mean Δn | Mean \|Δn\| | Mean b | Mean d | Same count (%) | Same boundaries (%) | Identical ids (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | −0.03 | 0.03 | 0.03 | 10.33 | 97.7 | 97.7 | 0.2 |
| C3 ' | −2.28 | 2.28 | 4.03 | 13.45 | 20.8 | 14.9 | 0.2 |
| C4 ` | −0.24 | 0.25 | 0.25 | 10.54 | 81.9 | 81.9 | 0.2 |
| C5 ʼ | +0.00 | 0.00 | 0.00 | 10.29 | 100.0 | 100.0 | 0.2 |
| C6 mixed | −0.52 | 0.52 | 0.86 | 8.92 | 62.7 | 57.1 | 0.9 |
| C7 Ö/Ğ | −10.62 | 10.62 | 14.88 | 23.03 | 0.4 | 0.2 | 0.2 |
| NF double spaces | +10.29 | 10.29 | 5.30 | 10.29 | 0.2 | 0.6 | 0.2 |


The original analysis computed the same measures on each text field tokenized in isolation. Re-tokenizing all 7,200 distinct model inputs (900 questions × 8 conditions) reproduced the recorded input lengths exactly, and the field-level and complete-input measures
coincide for C2, C5 and C6 and differ in at most 2 questions for C3 and C4; they differ more for C7 and NF (where the template's leading spaces and the doubled spaces interact with segmentation), which do not enter the H1 analysis (Supplement S2). The H1 analysis is therefore
unaffected by this measurement choice (Section 9.5).

### 9.3 Accuracy, flips and confidence

**Table 3.** Effects relative to C1 (900 questions). Brackets: 95% passage-cluster bootstrap CIs; pp = percentage
points. MACS: mean absolute change of the gold-letter probability.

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


![**Figure 2.** Accuracy change relative to C1 with 95% (thin) and 90% (thick) passage-cluster bootstrap CIs. The grey band is the pre-registered ±2-pp margin. A condition is equivalent to C1 when its thick bar lies inside the band, and non-inferior when the bar's left end lies to the right of −2.](figures/fig2_accuracy_change.png){width=78%}

No condition reduced accuracy. All five apostrophe variants, the mixture, Ö/Ğ and the control *increased* accuracy
by 0.6–1.0 pp relative to C1 (Table 3, Figure 2), and every 95% CI includes zero. The consistency of this direction
suggests that C1 is, if anything, slightly disadvantaged compared with every other form, but the mean of C2–C6
minus C1 (+0.9 pp, 95% CI −0.1 to +1.9) is not distinguishable from zero (exploratory).

![**Figure 3.** (a) Share of answers that differ from C1, with 95% passage-cluster CIs; the dashed line and grey band show the double-space control. (b) Harmful (correct → wrong) and helpful (wrong → correct) flips; flips between two wrong letters are not shown.](figures/fig3_flip_rates.png){width=100%}

The apostrophe variants changed 4.7–6.6% of answers, fewer than the double-space control (7.8%) in every case (Figure
3a). Ö/Ğ changed 13.2% of answers, 5.4 pp more than the control, and moved the gold-letter probability 2.1 times as much
as the control did. Its 87 accuracy-relevant flips were almost balanced (41 harmful, 46 helpful), so its accuracy was
unchanged (Figure 3b). Figure 4 shows that Ö/Ğ produces more large confidence shifts than any other condition across
the whole distribution.

![**Figure 4.** Survival function of the absolute change in the gold-letter probability relative to C1, per condition (log scale). Higher curves mean more and larger confidence shifts.](figures/fig4_confidence_shift.png){width=70%}

### 9.4 Paired tests

**Table 4.** Paired tests (900 questions). Cluster-adjusted p: Durkalski et al. [17]; sign-flip p: passage-level
randomization test. F1 is the pre-registered family of 12 tests (Holm on cluster-adjusted p); F4 (exploratory) tests
flip rates against the control.

| Condition | Exact McNemar p (original) | Cluster-adjusted p | Sign-flip p | Holm p, accuracy vs C1 (F1) | Holm p, accuracy vs NF (F1) | Flips only under c / only under NF | Holm p, flip rate vs NF (F4) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | 0.122 | 0.072 | 0.107 | 0.862 | 1.000 | 26 / 52 | 0.020 |
| C3 ' | 0.233 | 0.180 | 0.230 | 1.000 | 1.000 | 31 / 42 | 0.391 |
| C4 ` | 0.188 | 0.128 | 0.174 | 1.000 | 1.000 | 33 / 45 | 0.391 |
| C5 ʼ | 0.473 | 0.384 | 0.490 | 1.000 | 1.000 | 29 / 51 | 0.049 |
| C6 mixed | 0.150 | 0.106 | 0.150 | 1.000 | 1.000 | 25 / 53 | 0.013 |
| C7 Ö/Ğ | 0.668 | 0.592 | 0.668 | 1.000 | 1.000 | 89 / 40 | < 0.001 |
| NF double spaces | 0.222 | 0.180 | 0.232 | – | – | – | – |


No accuracy comparison in family F1 is significant, whether p-values are computed by the original exact McNemar test,
the cluster-adjusted test or the randomization test (smallest Holm-adjusted p = 0.86). Accounting for passage
clustering made the unadjusted p-values slightly *smaller* here, which is consistent with discordant questions on the
same passage tending to move in opposite directions; the conclusions are unchanged. In family F4, Ö/Ğ changed significantly more
answers than the control (89 vs 40 questions changed under only one of the two; Holm p < 0.001), while C2, C5 and C6
changed significantly fewer (Holm p = 0.020, 0.049, 0.013) and C3 and C4 did not differ from the control (Holm p = 0.39).

### 9.5 Tokenization change and answer change (H1)

**Table 5.** Logistic regression of flip on standardised tokenization measures (4,500 records, C2–C6). Log-odds per
SD with 95% CIs (passage-cluster bootstrap, 2,000 resamples; GEE: robust CIs).

| Predictor | Original (field-level, Python RNG) | Reanalysis (full input) | GEE, exchangeable (full input) |
| --- | --- | --- | --- |
| Boundary change b (per SD) | +0.18 [−0.06, +0.38] | +0.18 [−0.05, +0.38] | +0.08 [−0.10, +0.26] |
| \|Δn\| (per SD) | −0.07 [−0.32, +0.18] | −0.07 [−0.33, +0.16] | +0.05 [−0.14, +0.24] |
| Number of oʻ/gʻ (per SD) | +0.13 [−0.17, +0.41] | +0.13 [−0.17, +0.39] | +0.13 [−0.17, +0.43] |


**Table 6.** Spearman correlations of tokenization measures with flips and with the absolute confidence shift (4,500
records, C2–C6; passage-cluster bootstrap CIs; Holm over the six correlations, family F3, exploratory).

| Tokenization measure | ρ with flip [95% CI] | Holm p (F3) | ρ with absolute confidence shift [95% CI] | Holm p (F3) |
| --- | --- | --- | --- | --- |
| Boundary change b | 0.022 [−0.010, 0.054] | 0.520 | 0.057 [0.030, 0.082] | < 0.001 |
| \|Δn\| | 0.020 [−0.014, 0.055] | 0.520 | 0.058 [0.029, 0.085] | < 0.001 |
| Token-id edit distance d | 0.034 [−0.020, 0.089] | 0.520 | 0.143 [0.079, 0.203] | < 0.001 |


![**Figure 5.** (a) Flip rate against the mean boundary change per question for each condition. (b) Flip rate of individual question–condition records (C2–C6 pooled) by boundary change, with Wilson 95% CIs; descriptive, does not adjust for question length or clustering.](figures/fig5_tokenization_vs_flips.png){width=100%}

Neither boundary change nor count change predicted which answers changed (Table 5): the pre-registered coefficient for
*b* was +0.18 log-odds per SD (odds ratio 1.20, 95% CI 0.95–1.47) and for |Δn| −0.07 [−0.33, +0.16]. Recomputing the
measures on the complete input left the estimates unchanged to two decimals, and the GEE model gave smaller
coefficients with CIs that also include zero. *b* and |Δn| are strongly correlated (r = 0.87, variance inflation
factor 4.1), so the model cannot separate them; it can only show that, jointly, they carry little information about
flips. All three tokenization measures were weakly but reliably associated with the *size* of the confidence shift
(ρ = 0.06–0.14, all Holm p < 0.001). The clearest evidence against a simple tokenization explanation is C5: it leaves
token count and boundaries unchanged in every question, yet changed 5.3% of answers. Across all C2–C6 records, those
with identity change only (*b* = 0 and Δn = 0; n = 3,154) flipped at 5.4%, those with a count or boundary change
(n = 1,336) at 6.1%. Figure 5b shows higher flip rates for the few records with large boundary changes (≥ 6), which are
also questions with long passages and many oʻ/gʻ occurrences; the regression, which adjusts for the number of
occurrences, does not support this as an independent effect. **H1 is not supported for answer changes.**

### 9.6 Normalisation of mixed spelling (H2)

H2 presupposed that mixed spelling lowers accuracy. It did not: on the 800 evaluation questions, acc(C1) − acc(C6) was
−1.1 pp [−2.4, +0.1]. The form selected for N on the 100 selection questions was C3 (mean gold probability 0.566, versus
0.533–0.550 for the other forms). N minus C6 was −0.25 pp [−1.8, +1.2] (exact McNemar p = 0.87; cluster-adjusted
p = 0.74). Following the pre-specified rule, *R* is not reported. **H2 could not be tested as intended; there was no
loss to recover.**

### 9.7 Ö/Ğ (H3)

C7 did not lower accuracy (+0.6 pp [−1.5, +2.6], Holm p = 1.0), so **H3 is not supported**. As shown above, Ö/Ğ
nevertheless made the model's answers markedly less stable than either the apostrophe variants or the control.

### 9.8 Null-result plan

All apostrophe accuracy changes lie within ±2 pp and no apostrophe variant changed more answers than the control, so
the pre-registered null-result criterion is met. Section 10 qualifies what this criterion does and does not establish.

## 10. Hypothesis evaluation

**Table 7.** Equivalence (TOST) and non-inferiority with the pre-registered ±2-pp margin. Non-inferiority p is
one-sided, Holm-corrected over the five variants (F2).

| Condition | Δ accuracy 90% CI (pp) | TOST p | TOST p, Holm (F2) | Equivalence within ±2 pp | Lower 90% bound (pp) | Non-inferiority p, Holm |
| --- | --- | --- | --- | --- | --- | --- |
| C2 ‘ | [+0.11, +1.89] | 0.036 | 0.143 | equivalent (unadjusted) | +0.11 | < 0.001 |
| C3 ' | [−0.22, +2.23] | 0.090 | 0.158 | not shown | −0.22 | < 0.001 |
| C4 ` | [−0.11, +2.08] | 0.064 | 0.158 | not shown | −0.11 | < 0.001 |
| C5 ʼ | [−0.45, +1.58] | 0.012 | 0.059 | equivalent (unadjusted) | −0.45 | < 0.001 |
| C6 mixed | [+0.00, +2.00] | 0.053 | 0.158 | not shown | +0.00 | < 0.001 |
| C7 Ö/Ğ (exploratory) | [−1.12, +2.22] | 0.082 | – | not shown | −1.12 | 0.007 (unadj.) |


The null-result criterion was met, but a point estimate inside ±2 pp does not show that the true effect is that small.
The equivalence analysis separates two claims. **No harm:** every apostrophe variant is non-inferior to C1 — its
accuracy is at most 2 pp lower with high confidence (lowest 90% bound −0.45 pp; all Holm p < 0.001). **No effect in
either direction:** equivalence within ±2 pp was shown for C2 and C5 before correction (TOST p = 0.036 and 0.012) and for
no variant after Holm correction; for C3, C4 and C6 the 90% CI reaches or exceeds +2 pp. The data therefore cannot rule
out that some variants *improve* accuracy by slightly more than 2 pp relative to the official form, but they make a
reduction of 2 pp or more very unlikely. With the observed cluster-robust standard errors (0.55–0.74 pp), the study had
about 80% power (two-sided α = 0.05) to detect true differences of roughly 1.6–2.1 pp.

| Hypothesis | Pre-registered criterion | Outcome |
| --- | --- | --- |
| H1 | flip associated with *b* and \|Δn\| (C2–C6) | Not supported; weak association with confidence shift only |
| H2 | N recovers ≥ 50% of C6 loss | Not testable as intended (no C6 loss) |
| H3 | C7 drop significant and larger than apostrophe drops | Not supported (no drop) |
| Null-result plan | all \|Δacc\| < 2 pp and flips ≤ NF | Met; non-inferiority shown, two-sided equivalence not established after correction |

## 11. Robustness and sensitivity analyses

**Machine labels.** Removing the 8 questions that contain one of the 4 exception site types (n = 892) changed every
accuracy difference and flip rate by at most 0.12 pp. Since only 8 occurrences were treated as exceptions, an error
in the opposite direction (an oʻ/gʻ that should have been left unchanged, or a tutuq that was changed) cannot be
bounded in this way; it requires the native-speaker validation in Supplement S4.

**Inference method.** Exact, cluster-adjusted and randomization-based tests lead to the same decisions in every family
(Table 4); bootstrap CIs from the original Python implementation and the re-implementation differ by about 0.1 pp at most
(Supplement S6).

**Tokenization measurement.** Field-level and complete-input measures lead to identical H1 conclusions (Table 5).

**Model choices.** H1 conclusions are unchanged when condition fixed effects are added (within-condition association of
*b* with flips: +0.19 [−0.05, +0.40]). An exploratory model using the token-identity change per occurrence found a small
positive association with flips (+0.19 [+0.06, +0.30] per SD); because this measure differs mainly between conditions
(C3 changes 1.31 tokens per occurrence, C5 exactly 1.00) and the analysis was not pre-specified, we do not interpret it
as evidence for H1.

## 12. Discussion

**Apostrophe variants.** For Qwen2.5-7B-Instruct on Uzbek reading comprehension, the character typed for oʻ/gʻ had no
detectable harmful effect: whichever of five common characters is used, or a mixture, accuracy is not lower than with
the official form, and fewer answers change than when a few spaces are doubled. This agrees with the independent
results of [5] on the same benchmark and extends them by showing that the absence of an accuracy effect is not merely
cancellation of many flips: flip rates and confidence shifts are also below the meaning-neutral control. For users and
developers, the practical implication is that normalising apostrophes before querying this model is unnecessary for
accuracy, although it can reduce token cost [6]. We cannot conclude that the variants are exactly equivalent to the
official spelling; if anything, the official character U+02BB, which is probably the least frequent of the forms in
web text, performed slightly worse than all others.

**Why tokenization did not predict flips.** Every apostrophe variant changes token identities, and C3 also changes
segmentation substantially, yet C3 changed no more answers than C5, which preserves segmentation exactly. One
interpretation is that the model has seen all these forms often enough to map them to similar representations, so that
the identity of the mark token matters little and its effect is of the same order as other meaning-neutral noise. We
did not test representations, so this remains a hypothesis.

**Ö/Ğ.** The 2026 alphabet letters did not change average accuracy but changed about one answer in eight, roughly
twice as often as the apostrophe variants and significantly more than the control. Our C7 covers only Ö/Ğ; the full
reform also replaces sh and ch, and [5] reports significant accuracy losses for the full reform, including for
Qwen2.5-7B. Our result therefore concerns the stability, not the accuracy, of answers under half of the reform. As text
in the new alphabet appears from 2027, models trained before the reform may answer less consistently on it.

## 13. Limitations

- **One model, one quantization, one prompt.** Only Qwen2.5-7B-Instruct was tested, in 4-bit NF4 form, with one English
  instruction and its chat template. Other models, tokenizers, precisions or prompts may behave differently; the pilot
  model tuned for Uzbek could not be evaluated because it did not pass the validity gate.
- **One task and scoring method.** Multiple-choice reading comprehension scored by next-token letter probabilities.
  Free generation, translation or summarisation may react differently to spelling.
- **Translated text.** Belebele passages are translations of English FLORES-200 sentences and may not reflect natural
  Uzbek usage, including its natural mixture of apostrophe forms.
- **Machine labels.** Apostrophe positions were labelled by a corpus vote and an AI review, not by native speakers. The
  validation set is prepared but not yet annotated.
- **Post-hoc reanalysis.** The passage-aware tests, equivalence and non-inferiority analyses, complete-input
  tokenization measures and family F4 were added after the results were known. They are reported next to the
  pre-registered analyses and do not change any pre-registered conclusion.
- **Statistical power.** With 900 questions, differences below about 2 pp cannot be detected reliably.
- **Design changes.** The main study replaced the pre-registered TUMLU design after the pilot's validity gate failed, as
  the protocol prescribed; the native-speaker annotation step was replaced by machine labels (a recorded deviation).

## 14. Conclusion

Changing the character used for Uzbek oʻ/gʻ did not reduce the accuracy of Qwen2.5-7B-Instruct on 900 Belebele
questions, changed fewer answers than a meaning-neutral control, and was non-inferior to the official spelling within a
pre-registered 2-pp margin; two-sided equivalence was not established after multiplicity correction. The amount by
which a spelling changes tokenization did not predict which answers changed. Writing oʻ/gʻ as Ö/Ğ left accuracy
unchanged but made answers markedly less stable. Replication with several models and tokenizers, native-speaker
validated labels, generation tasks and the full reformed alphabet is needed before these findings can be generalised.

## 15. Reproducibility and data availability

Code, protocol, decision log, raw model outputs and all analysis scripts are public at
<https://github.com/MirafzalBRO/research>. The main run is in `experiments/belebele/` (code version `d034ebb`; raw
outputs `outputs/run_d034ebb/`, unmodified since upload); the reanalysis in `analysis/` (`make reanalysis` regenerates
every table and figure of this paper on a CPU in about five minutes from the raw outputs, the pinned Belebele file and
the pinned Qwen tokenizer); the pilot in `experiments/pilot/`. The model run itself requires a GPU
(`experiments/belebele/belebele_colab.ipynb`, about 1.5 h on a T4); it was not repeated for this version because the
recorded outputs are sufficient for every analysis, and re-tokenization confirmed that the recorded inputs are exactly
those produced by the code. The Belebele data are not redistributed; derived annotation files are shared under CC BY-SA
4.0 as the dataset licence requires. Code is released under the MIT licence and the paper, figures, documentation and
outputs under CC BY 4.0 (`LICENSES.md`). No human participants took part and no personal data were collected.

### 15.1 Record of revisions

Version 1 of this paper (15 December 2026) stated that C5 "gives exactly the same tokens as C1"; this is incorrect:
C5 preserves token count and boundaries but changes token identities. Version 1 reported exact McNemar tests that ignore
passage clustering; version 2 adds cluster-adjusted and randomization tests (same conclusions), passage-cluster CIs for
balanced accuracy, complete-input tokenization measures (same conclusions), equivalence and non-inferiority analyses,
and the flip-rate test against the control. Version 1 also rendered the ASCII apostrophe (C3) and the TUMLU-mini mark
with typographic quotation marks; this is corrected. No pre-registered result changed. Supplement S6 lists every
original and revised value.


## References

[1] Isbarov, J., Akhundjanova, A., Hajili, M., Huseynova, K., Gaynullin, D., Rzayev, A., Tursun, O., Turdubaeva, A.,
Saetov, I., Kharisov, R., Belginova, S., Kenbayeva, A., Alisheva, A., Köksal, A., Rustamov, S., Ataman, D. (2025).
TUMLU: A unified and native language understanding benchmark for Turkic languages. In *Proceedings of the 63rd Annual
Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, pp. 22816–22838.
https://doi.org/10.18653/v1/2025.acl-long.1112

[2] Bandarkar, L., Liang, D., Muller, B., Artetxe, M., Shukla, S. N., Husa, D., Goyal, N., Krishnan, A., Zettlemoyer,
L., Khabsa, M. (2024). The Belebele benchmark: A parallel reading comprehension dataset in 122 language variants. In
*Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*,
pp. 749–775. https://doi.org/10.18653/v1/2024.acl-long.44

[3] Qwen Team (2024). Qwen2.5 technical report. arXiv:2412.15115. Model: Qwen/Qwen2.5-7B-Instruct, Hugging Face,
revision a09a35458c702b33eeacc393d103063234e8bc28, Apache-2.0.

[4] Dettmers, T., Pagnoni, A., Holtzman, A., Zettlemoyer, L. (2023). QLoRA: Efficient finetuning of quantized LLMs. In
*Advances in Neural Information Processing Systems 36* (NeurIPS 2023). arXiv:2305.14314.

[5] Yoldoshxojayev, B. (2026). One alphabet reform, six spellings: How Uzbekistan's 2026 Latin alphabet affects LLM
tokenization, accuracy and training. Unpublished paper draft with code, not peer reviewed.
https://github.com/BilolbekYoldoshxojayev/uzbek-alphabet-llm (accessed 15 December 2026).

[6] Gorgona AI (2026). One meaning, different prices: How much does Uzbek cost AI? Industry report, not peer reviewed;
consulted through press coverage only: https://uz.kursiv.media/2026-11-12/gorgona_ai/

[7] Galyukshev, I., Alimova, I. (2026). Processing inconsistency predicts language competence: LLM evaluation without
answer labels on Turkic languages. In *Proceedings of the 64th Annual Meeting of the Association for Computational
Linguistics (Volume 4: Student Research Workshop)*, pp. 1074–1086. https://aclanthology.org/2026.acl-srw.94/

[8] Norbaev, K., Matniyozov, J. (2026). UzBLiMP: A benchmark of linguistic minimal pairs for Uzbek in three alphabets.
arXiv:2612.01807 (preprint).

[9] deJonge, P., Chambers, N. (2026). LLMs are easily startled: Fragility testing with lookalike character noise. In
*Proceedings of the 11th Workshop on Noisy and User-generated Text (W-NUT 2026)*, pp. 167–181.
https://aclanthology.org/2026.wnut-1.12/

[10] Staffini, A. (2026). Tokenization cost, retention, and orthography robustness for Ladin and Italian varieties. In
*Proceedings of the Second Workshop on Language Models for Low-Resource Languages (LoResLM 2026)*, pp. 570–583.
https://aclanthology.org/2026.loreslm-1.49/

[11] Chiu, G.-M. (2026). TokLens: A multilingual lens on tokenizer quality for LLMs. In *Proceedings of the 64th Annual
Meeting of the Association for Computational Linguistics (Volume 4: Student Research Workshop)*, pp. 188–205.
https://aclanthology.org/2026.acl-srw.18/

[12] Lundin, J. M., Zhang, A., Karim, N., Louzan, H., Wei, G., Adelani, D. I., Carroll, C. (2026). The token tax:
Systematic bias in multilingual tokenization. In *Proceedings of the 7th Workshop on African Natural Language
Processing (AfricaNLP 2026)*, pp. 103–112. https://doi.org/10.18653/v1/2026.africanlp-main.10

[13] Kletz, D., Mitrović, S., Dolamić, L., Rinaldi, F. (2026). Are language models script-aware? arXiv:2610.08037
(accepted to AACL-IJCNLP 2026 according to the arXiv record; proceedings version not yet located).

[14] Law of the Republic of Uzbekistan No. OʻRQ-1184 of 21 October 2026 amending the Law "On the introduction of the
Uzbek alphabet based on the Latin script". https://lex.uz/acts/8548754 (enters into force six months after official
publication).

[15] Wikimedia Foundation. Wikipedia dump, Uzbek, 2023-11-01, as distributed in the Hugging Face dataset
`wikimedia/wikipedia` (configuration 20231101.uz, revision b04c8d1c), CC BY-SA 3.0 / GFDL.

[16] McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages.
*Psychometrika*, 12(2), 153–157. https://doi.org/10.1007/BF02295996

[17] Durkalski, V. L., Palesch, Y. Y., Lipsitz, S. R., Rust, P. F. (2003). Analysis of clustered matched-pair data.
*Statistics in Medicine*, 22(15), 2417–2428. https://doi.org/10.1002/sim.1438

[18] Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*,
6(2), 65–70.

[19] Zheng, C., Zhou, H., Meng, F., Zhou, J., Huang, M. (2024). Large language models are not robust multiple choice
selectors. In *The Twelfth International Conference on Learning Representations (ICLR 2024)*. arXiv:2309.03882.

[20] Roʻzimatov, X. (2026). The tokenization premium: Measuring Uzbek tokenization overhead in large language models
and evaluating the 2026 alphabet reform. Zenodo. https://doi.org/10.5281/zenodo.21872526

[21] Qodiraliyev, A. (2026). Does the new Uzbek alphabet make tokenization cheaper? Public code repository, not peer
reviewed. https://github.com/Abrorjon2009/uzbek-alphabet-tokenization (accessed 15 December 2026).

[22] TUMLU-mini dataset. Hugging Face `jafarisbarov/TUMLU-mini`, configuration `uzbek`, revision 3523de73, CC BY 4.0.

[23] Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing
the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics*, 15(6), 657–680.
https://doi.org/10.1007/BF01068419

[24] Liang, K.-Y., Zeger, S. L. (1986). Longitudinal data analysis using generalized linear models. *Biometrika*, 73(1),
13–22. https://doi.org/10.1093/biomet/73.1.13

Contribution and tool-use details are provided separately with the submission.
