# Experimental protocol (v2.0)

Last updated: 2026-12-14. Status: v1.1 (§1–§11) governed the TUMLU pilot, which ended in NO-GO (14 Dec 2026,
`experiments/pilot/RESULTS.md`). §12 (v2.0) is the redesign that §10 prescribes and now governs the main study; it
was written before any Belebele data were run. Where §12 differs from §1–§11, §12 applies. Decision records: `decisions.md`.
Reference IDs [R#] are in `literature/references.md`.

## 1. Research question

When only the character used in Uzbek oʻ and gʻ changes, does a large language model change which answer it
chooses on the same multiple-choice question? Is the size of the change associated with how much
each spelling changes the model's tokenization? As a secondary condition: does writing these letters as the officially adopted Ö and Ğ change answers?

## 2. Hypotheses (pre-specified)

- **H1.** Within each model, items and apostrophe variants (C2–C6) with a larger tokenization change relative to C1
  (§8) show more answer flips and larger confidence shifts than those with a smaller change. This is a test of
  association, not of cause: spelling, token count, token boundaries and token identity change together.
  (Amended 13 Dec 2026. v1.0 said "more tokens", but in both pilot models no apostrophe variant adds tokens
  relative to C1, so the hypothesis now uses the size of the change, not its direction.)
- **H2.** Normalising mixed spelling (C6) to one form (N) recovers most of the C6 loss. Tested only on the 454
  TUMLU-mini items with oʻ/gʻ that are not pilot items (§8).
- **H3 (secondary).** Ö/Ğ (C7) lowers accuracy more than any apostrophe variant, because all selected models were
  released before the October 2026 alphabet law [R15], so these spellings are rare in their training data.

Null result plan: if differences stay within ±2 accuracy points and flips do not exceed NF, we report that Uzbek
apostrophe variation does not materially change these models' answers, with confidence intervals.

## 3. Official alphabet (verified)

Law OʻRQ-1184 of 21 October 2026, amending the 1993 Latin alphabet law [R15]. It enters into force six months
after official publication (press reports give 22 April 2027). The new alphabet has 28 letters plus the tutuq belgisi ʼ.

| Current | New | Affects oʻ/gʻ? | Role in this study |
| --- | --- | --- | --- |
| Oʻ oʻ | Ö ö | yes | Secondary condition C7 |
| Gʻ gʻ | Ğ ğ | yes | Secondary condition C7 |
| Sh sh | Ş ş | no | Exploratory only (C8) |
| Ch ch | Ç ç | no | Exploratory only (C8) |
| ng (listed as a letter combination) | removed from the letter list; spelling n+g unchanged | no | Not manipulated |
| ʼ tutuq belgisi | kept | no | Never changed in any condition |

Use precomposed NFC code points: Ö U+00D6, ö U+00F6, Ğ U+011E, ğ U+011F; for C8 Ş U+015E, ş U+015F, Ç U+00C7,
ç U+00E7. The Ş/Ç code points (cedilla, not comma-below) are taken from the printed letter forms and must be
confirmed by copying from the official text before C8 is run.

**Why primary vs secondary:**

- **Primary, C1–C6 (apostrophe variants).** Only the code point of one mark changes. Letters, word boundaries and
  morphology are identical, so any effect is purely orthographic noise of the kind users produce. The datasets
  themselves differ: TUMLU-mini uses ‘ (U+2018) in 2,310 of 2,361 oʻ/gʻ occurrences, while Belebele uzn_Latn uses
  ASCII ' (9,243 of 9,271). Variation is real, not hypothetical.
- **Secondary, C7 (Ö/Ğ).** It changes the same positions one-to-one, but replaces a letter+mark pair with a single
  new letter that postdates every selected model. It tests unseen orthography, a different mechanism from typing
  noise. That is why it is a secondary condition, as decided on 2026-12-13.
- **Exploratory, C8 (Ö, Ğ, Ş, Ç).** Ş/Ç change sh/ch, not oʻ/gʻ. In TUMLU-mini they occur 1,854 (sh) and 1,239 (ch)
  times in 599 of 700 items, so adding them would confound the apostrophe question. Their grammar-level effect is
  already partly measured by UzBLiMP [R5]. C8 is run only if time allows, on primary models, as a description, with no
  hypothesis test.

## 4. Conditions

All conditions use the same items, options, option order, prompt and scoring. Only the mark (or letter) at oʻ/gʻ
positions changes, in question and options.

| Code | oʻ / gʻ written as | Code point | Tier |
| --- | --- | --- | --- |
| C0 | Source text unchanged | as in dataset | Reference |
| C1 | oʻ gʻ | U+02BB | Primary baseline (official form) |
| C2 | o‘ g‘ | U+2018 | Primary (TUMLU's native form) |
| C3 | o' g' | U+0027 | Primary (Belebele's native form) |
| C4 | o\` g\` | U+0060 | Primary |
| C5 | oʼ gʼ | U+02BC (same character as the official tutuq belgisi) | Primary |
| C6 | Mixed: C1–C5 drawn per occurrence, seed 2027 | – | Primary |
| N | C6 normalised to one single form per model: the form among C1–C5 with the highest mean probability of the gold letter on the 100 pilot items (ties go to the earlier form, C1 first). Run and evaluated only on the 454 held-out items. For a model not in the pilot, the form is chosen from that model's own C1–C5 results on the same 100 pilot items in the full run, before H2 is evaluated on the remaining 454 | – | Primary (H2) |
| NF | C1 text plus k double spaces at random word boundaries (k = number of oʻ/gʻ in the item), seed 2027 | – | Control |
| C7 | Ö ö, Ğ ğ | U+00D6/F6, U+011E/1F | Secondary |
| C8 | Ö, Ğ, Ş, Ç | see §3 | Exploratory |

## 5. Datasets (verified 2026-12-13)

| Dataset | Version | Uzbek coverage | Licence | Use |
| --- | --- | --- | --- | --- |
| TUMLU-mini [R1, R16], Hugging Face `jafarisbarov/TUMLU-mini`, config `uzbek` | commit 3523de73e1d1d784118d328f40b49d53afd6f334 (2026-10-14) | 700 test + 35 dev items; Latin script only in this release; 7 subjects × 100; 554 of 700 test items contain oʻ/gʻ | CC BY 4.0 | **Primary** |
| Belebele [R17], `facebook/belebele`, config `uzn_Latn` | commit c8e56b6fb6e58e7000e648ffb8828375ac7c059b (2026-11-30) | 900 items, Northern Uzbek, Latin script; 898 contain oʻ/gʻ; no Uzbek Cyrillic config | CC BY-SA 4.0 (derived copies must keep this licence) | **Secondary**, full run only |

TUMLU-mini contains no item whose options differ only in the oʻ/gʻ mark (checked automatically), so no question is
invalidated by the manipulation. Belebele writes oʻ/gʻ with ASCII ', the same character often used for the tutuq
belgisi (for example moʼtabar). Belebele therefore needs a native-speaker word list to separate the two before use.

## 6. Models

All open weights, pinned by commit, run with the same code on Google Colab (T4, 16 GB). 7–9B models are loaded in
4-bit NF4 (bitsandbytes); 1.5B and 3B models in float16.

| Model (Hugging Face) | Commit | Licence | Access | Role |
| --- | --- | --- | --- | --- |
| Qwen/Qwen2.5-7B-Instruct | a09a35458c | Apache-2.0 | Open | Primary; pilot |
| behbudiy/Llama-3.1-8B-Instruct-Uz | a3df2de529 | Llama 3.1 | Open | Primary; pilot; Uzbek-tuned, same tokenizer as the next |
| meta-llama/Llama-3.1-8B-Instruct | 0e9e39f249 | Llama 3.1 | Gated (manual approval) | Primary; base for the Uzbek-tuned model |
| google/gemma-2-9b-it | 11c9b309ab | Gemma terms | Gated (manual approval) | Primary; third tokenizer family |
| Qwen/Qwen2.5-1.5B-Instruct | 989aa7980e | Apache-2.0 | Open | Size series |
| Qwen/Qwen2.5-3B-Instruct | aa8e725379 | Qwen research licence ("other") | Open | Size series |

Fallback if gated access is refused: Qwen/Qwen3-8B (b968826d9c, Apache-2.0, open) replaces Gemma-2-9B. If Llama-3.1-8B
is refused, the Uzbek-tuned model stays without its base comparison.
Excluded: API models (versions change silently, and tokenizers are not all public, so not reproducible); Llama-3.2
1B/3B (redundant with the Qwen size series). The Uzbek-tuned model's training data has not been verified from its card.

## 7. Prompting and scoring

**Zero-shot**, using each model's chat template, with an instruction in English (identical in all conditions):

> The following is a multiple-choice question in Uzbek. Answer with the letter of the correct option only.
> {question}
> A. {option 1} … D. {option 4}
> Answer:

The answer is read from the next-token probabilities of A, B, C and D, normalised over the four. There is one forward
pass per item and condition, with no sampling, so the result is deterministic.

Why zero-shot:

1. Few-shot examples would also need converting, which doubles the manipulated text and mixes example effects with
   item effects.
2. Only 35 dev items exist, so example choice would add variance.
3. Zero-shot matches how students actually use chatbots.
4. Effects are compared within each model across conditions, so low absolute accuracy is acceptable if above chance.

Chain-of-thought is excluded, because sampling makes it nondeterministic and it is too costly on free GPUs.

## 8. Measures and analysis

- **Flip rate** vs C1: harmful (correct→wrong) and helpful (wrong→correct) counted separately.
- **Confidence shift:** change in the probability of the gold option vs C1 (mean absolute and signed).
- **Accuracy** per condition, model and subject; 95% bootstrap intervals (10,000 resamples of items).
- **Tests:** McNemar (C2–C6 vs C1, C7 vs C1, each condition vs NF), with Holm correction within each model. N vs C6
  (H2) is a separate family, below.
- **Tokenization:** tokens per item per condition; extra tokens vs C1; tokens per affected word.
- **Tokenization change** of an item under condition c, relative to C1, computed per field (question and each
  option, tokenized without the chat template) and summed over fields:
  - Δn = tokens(c) − tokens(C1), and |Δn| (token count);
  - boundary change b = number of token-end positions present in one tokenization but not the other, after mapping
    the positions of c into C1 character coordinates (token boundaries; byte tokens inside one character share
    the character's end, so they do not count as extra boundaries);
  - identity change d = edit distance between the two token-id sequences (descriptive only; it registers a
    different token in the same place, which Δn and b miss).
- **Key test (H1):** per model, on records (item × condition) for C2–C6 and items with oʻ/gʻ: logistic regression
  of flip (vs C1) on b and |Δn|, with number of oʻ/gʻ and subject as covariates; 95% confidence intervals by
  bootstrap over items (all conditions of an item resampled together, 10,000 resamples, seed 2027). Reported as
  association only. Also Spearman ρ of b and of |Δn| with flip and with absolute confidence shift, same bootstrap.
  A model whose b or |Δn| barely varies across C2–C6 cannot test that part of H1; this is reported instead of a
  coefficient. Expected for Qwen2.5-7B: its C2 and C5 leave count and boundaries unchanged on ≥ 99 of 100 pilot
  items and change only token identity, so Qwen's apostrophe conditions test whether answers move when count and
  boundaries stay fixed.
- **H2 (N vs C6):** only on the 454 held-out items. Exact McNemar test N vs C6, one test per primary model (§6) in the full run. These tests
  form one Holm family **across models** (m = 2 if only the two open models run, up to 4 with the gated models;
  size-series models are reported without a test). They are not part of the per-model family; accuracy
  difference acc(N) − acc(C6) with paired bootstrap 95% CI; recovery R = (acc(N) − acc(C6)) / (acc(C1) − acc(C6)),
  reported only if the bootstrap CI of acc(C1) − acc(C6) excludes 0. "Most of the loss" = R ≥ 0.5 and McNemar
  significant after Holm. If N's form is C1, N's text equals C1 and R = 1 by construction, so only the McNemar test
  is informative. Pilot data are not used as evidence for H2.
- **NF comparisons:** the primary analysis uses only items where NF placed all k double spaces (NF-complete); the
  secondary analysis uses all items with the number of spaces actually placed. Both are reported. In TUMLU-mini the
  non-complete items are 516, 618 and 622. Comparisons that do not involve NF use all items.
- Items without oʻ/gʻ (146 in TUMLU-mini) are excluded from effect estimates and used as a check (must not change).

## 9. Controls

1. **Round trip:** every converted item, mapped back to C1, must be byte-identical to C1.
2. Only an apostrophe-like mark directly after o, O, g or G is replaced. TUMLU-mini writes its tutuq belgisi with ’ or ʼ,
   never after o/g, so no ambiguity arises there. Belebele needs the word list (§5).
3. Items without oʻ/gʻ must be identical across conditions and give identical outputs.
4. **Determinism:** run C1 twice per model; outputs must be identical.
5. **Noise floor (NF):** k double spaces at random word boundaries. This is a meaning-neutral, non-orthographic change
   that also adds tokens. It shows how much any small surface change moves answers. An apostrophe effect counts only
   if it exceeds NF. If an item has fewer eligible spaces than k, NF places as many as possible and the item is
   left out of the primary NF comparisons (§8); it is never given spaces at other kinds of positions.
6. Pinned dataset and model commits; library versions recorded in the run log.
7. A native speaker checks 30 random C7 items (and C8, if run).

## 10. Pilot and go/no-go

**Pilot:** 100 TUMLU-mini test items containing oʻ/gʻ, stratified about 14 or 15 per subject (seed 2027).
Models: Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct-Uz (both open, so the pilot is not blocked by gated access).
Conditions: C1, C2, C3, C4, C5, C6, C7, NF, plus a repeat of C1. (C4 and C5 added 13 Dec 2026 so that N's form can
be chosen on the pilot items, §4. The pilot reports no N-vs-C6 result. The effect criterion still uses C2, C3 and C6
only.)

**Technical gates** (all must pass; one fix attempt allowed):

- T1: round trip byte-identical for 100% of items.
- T2: repeat of C1 gives identical outputs.
- T3: every item has exactly 4 options and a parseable gold letter.
- T4: measured speed projects the full TUMLU run (700 items × 10 conditions) at no more than 3 hours per 7–9B model.

**Validity gate:** V1: at least one pilot model reaches a balanced accuracy ≥ 40% on C1. Each model is classified by
its C1 balanced accuracy (point estimate, unrounded): **≥ 40%: passes V1**, analysed as primary. **≥ 35% and < 40%:
does not pass V1 by itself**, but is analysed as primary and counts toward the effect criterion, provided at least one
model passes V1. **< 35%: exploratory**: reported, but excluded from the effect criterion and from all hypothesis
tests. Balanced accuracy = mean over the four gold letters of the share of that letter's items answered
correctly. Any strategy that ignores the question (always one letter, or random) scores 25%, whatever the answer
distribution; plain accuracy would not, because 49 of the 100 pilot items have gold answer B. Reported with it: class
counts (pilot: A 21, B 49, C 11, D 19), per-letter recall with Wilson 95% intervals, the confusion matrix, a 95%
interval for balanced accuracy (bootstrap within each gold letter, 10,000 resamples, seed 2027), plain accuracy and
the majority baseline (49%). The C recall rests on 11 items and is the least certain part. V1 uses the point
estimate. (Amended 13 Dec 2026; v1.0 used plain accuracy.)

**Decision (by 18 December 2026):**

- **GO, main framing:** T1–T4 and V1 pass, and in at least one model a primary condition's flip rate exceeds NF's
  by ≥ 3 percentage points, or its mean absolute confidence shift is ≥ 2× NF's, in the primary analysis
  (NF-complete items: 98 of the 100 pilot items, without 516 and 622). The secondary analysis on all 100 items
  is reported next to it but does not decide. Run the full protocol.
- **GO, null framing:** gates pass but the effect criterion is not met. Still run the full 700 items, because 100 items
  give low power, and frame the study as a robustness test with the null-result plan in §2.
- **NO-GO:** a technical gate still fails after one fix, or V1 fails for both models. Redesign: switch the primary
  dataset to Belebele (reading comprehension, which may be easier) with Qwen2.5-7B only.

## 11. Timeline

Pilot 15–17 Dec; decision 18 Dec; full run 19–24 Dec; analysis 25–28 Dec; write-up and English abstract
29 Dec – 2 Jan; submit by 3 Jan 2027.

## 12. Main study after the pilot NO-GO (v2.0, Belebele with Qwen2.5-7B)

Written 14 Dec 2026, before any Belebele inference. The redesign and subsequent methodological choices are recorded in `decisions.md`. Everything not mentioned here stays as in §1–§11.

**12.1 Data.** Belebele `uzn_Latn` (§5): all 900 questions; fields = passage, question, 4 answers; gold =
`correct_answer_num` (1–4 → A–D; 206/251/246/197). Item id = line number in the pinned file (0–899).
488 distinct passages; 1–2 questions share a passage, so passages are the unit of resampling (12.6).

**12.2 Separating oʻ/gʻ from other apostrophes — deviation.** §5 required a native-speaker word list. No native
annotation was done (`experiments/annotation/` keeps the materials for a later check). Instead, every site (o/g +
apostrophe, 1,695 word-position pairs, 9,271 occurrences) is labelled **by machine**:
(a) look-up in an independent corpus that distinguishes the characters, Uzbek Wikipedia
(`wikimedia/wikipedia` 20231101.uz, commit b04c8d1c; 3.67 million o/g + ʻ/‘ versus 16,856 o/g + ʼ/’); a site is OG
if the corpus spells that word with ʻ/‘ at that position more often than with ʼ/’;
(b) sites not in the corpus (86) and sites flagged by simple checks (capital letter after the mark, or a
foreign stem + suffix) were reviewed by Claude (an AI model, not a native speaker).
Result: 4 sites (8 occurrences) are not oʻ/gʻ — apostrophes in names (O'Shannessi, O'Flynn) and suffix separators
(Buffalo'dan, Radio'da) — and are never changed; all other sites are oʻ/gʻ. These are machine labels, reported as
such, with an error-impact bound in the results (12.7).

**12.3 Conditions.** The labelled source is first written in C1 form (every oʻ/gʻ site → U+02BB); exception sites
and all other apostrophes (978 ASCII ' and 4 ʼ after other letters, mostly tutuq) are left exactly as in the file.
C1–C7, NF and N are then built as in §4 from this C1 text (C6 and NF seeded per item id). Belebele's own spelling is
essentially C3. C8 is not run. The repeat of C1 (T2) is run on the selection items (12.5).

**12.4 Prompt and scoring.** As §7, with the passage: "The following is a passage in Uzbek, followed by a
multiple-choice question about it. Answer with the letter of the correct option only." then `Passage:`, `Question:`,
`A.`–`D.` and `Answer:`. Same chat template, single forward pass, softmax over A–D. Model: Qwen2.5-7B-Instruct
(pinned, NF4) only. Llama-3.1-8B-Instruct-Uz is not run (§10 NO-GO rule names Qwen only).

**12.5 Selection and evaluation split (for N).** Passages are shuffled with seed "2027-select" and taken in order
until at least 100 questions are covered; those questions form the selection set, the rest the evaluation set.
N's form = the C1–C5 form with the highest mean p_gold on the selection set (ties to the earlier form). N's text is
identical to that form's text, so N needs no extra inference. H2 is tested on the evaluation set only.

**12.6 Gates and analysis.**
- T1–T3 as §10 (T1 on all 900 items); T2 on the selection set; T4 not applicable (single run).
- V1: balanced accuracy on C1 over all 900 items ≥ 40% (bands as §10). If V1 fails, all results are reported as
  descriptive only and no hypothesis is declared supported.
- All §8 measures, with 95% confidence intervals by **passage-cluster bootstrap** (10,000 resamples, seed 2027),
  because questions on the same passage are not independent; McNemar tests as §8 (Holm within the model), noting
  that they ignore the clustering. Primary NF comparisons use NF-complete items (§8).
- H1: logistic regression of flip on boundary change b and |Δn| with number of sites as covariate (no subject in
  Belebele), cluster-bootstrap CIs; Spearman ρ as §8.
- H2: as §8 on the evaluation set (Holm family m = 1).
- H3: C7 accuracy change vs C1 compared with the largest apostrophe-variant change; supported only if C7's drop is
  significant (McNemar, Holm) and the cluster-bootstrap CI of (drop C7 − largest apostrophe drop) excludes 0.
- Null-result plan as §2.

**12.7 Robustness to the machine labels.** Report how many occurrences each label decision touches, and recompute
the main estimates without the questions whose passage, question or answers contain an exception site, to show the
conclusions do not hinge on those labels. If native-speaker labels become available later, compare them with the machine labels.

**12.8 Reporting the pilot.** The TUMLU pilot (100 items, Qwen and Llama-Uz) is reported in full as a
preliminary study whose pre-registered gate failed; its numbers are not pooled with Belebele.
