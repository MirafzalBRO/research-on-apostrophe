# Literature review

Last updated: 2026-12-13. Full reference details and verification status: `references.md` (IDs in brackets).

## Summary

- The **token cost** of Uzbek, including apostrophe variants and Latin vs Cyrillic, is already measured [R3].
- The link between **tokenization and accuracy** is already tested across Turkic languages, including Uzbek
  Latin and Cyrillic, but only by comparing languages (correlational) [R2]. The same holds for TokLens [R9]
  and the Token Tax [R10].
- ~~**Open gap:** no study found tests whether changing only the oʻ/gʻ character, or using Ö/Ğ, changes an
  LLM's answers.~~ **Superseded 15 Dec 2026:** R21 (Yoldoshxojayev 2026, unpublished draft) tests exactly this on
  Belebele with six models. See "Update, 15 December 2026" below.

## Evidence comparison

| ID | Study | Status | What it tested | Main findings | Limitations | What it already covers for us |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | TUMLU, Isbarov et al. 2025 | Peer reviewed, ACL 2025 | Multiple choice in 8 Turkic languages; Uzbek in Latin and Cyrillic, 7 subjects incl. maths; Claude 3.5 Sonnet, Qwen2.5 72B, Gemma 2 27B, Llama 3.1 70B, others | Latin vs Cyrillic gaps small and inconsistent (Claude 68.6 vs 67.9; Gemma 2 36.9 vs 39.4). Chain-of-thought: Uzbek maths +9, literature −10 | No apostrophe variants; per-subject script effect not verified by us; models now old | Script vs accuracy incl. maths: partly covered |
| R2 | Galyukshev and Alimova 2026 | Peer reviewed, ACL 2026 SRW | Tokenizer features vs accuracy, 8 Turkic languages in 12 script varieties, incl. Uzbek Latin and Cyrillic (735 TUMLU items), plus Global MMLU | Fertility alone weak (R² = 0.09); subword-length spread r = +0.55; 3-feature proxy R² = 0.75 | Correlational, across languages; cross-model R² = 0.55 | Overhead vs accuracy across languages: covered |
| R3 | Gorgona AI 2026 | Industry report, not peer reviewed, authors not named; read via press only | Token counts, 15 tokenizers, 1,337 parallel texts; Latin, Cyrillic, apostrophe variants, new alphabet; checked on 7,808 real requests | Uzbek Latin 1.55–2.17× English tokens; consistent apostrophes save up to 5% (Qwen 4.2%, Claude 1.9%, OpenAI 0.6%, Gemini 0%); Cyrillic +7–23% except Claude; new alphabet changes counts 2–4% | Answer quality not tested (stated by authors) | Cost side: fully covered |
| R4 | Kurbanov 2026 | Unpublished; GitHub only | Tokenizers only (Qwen2.5-1.5B, Llama-3.2-1B, Gemma-2-2B): fertility, Latin/Cyrillic transliteration, oʻ/gʻ spelling, morpheme alignment | No numbers on the repository page | Labels made by an AI, not native-verified | Tokenizer-level apostrophe effect (once published) |
| R5 | UzBLiMP, Norbaev and Matniyozov 2026 | arXiv preprint; full text read | 2,400 grammar minimal pairs (16 phenomena) in current Latin, Cyrillic, reformed Latin; 43 open models scored by sentence log-probability + 10 chat models prompted | Single-script models lose 5.0–47.8 points in the other script; larger open models lose 6.8–18.0 on reformed Latin, more when only the correct sentence has a new letter; prompted chat models lose ≤0.4; models that know less grammar follow token counts and familiar spellings, sometimes below chance | Grammar only; apostrophe variants not tested; reformed Latin scored only where the tokenizer has no unknown token; validation partly non-independent | Reformed alphabet on grammar: covered. Token-count bias in likelihood scoring: shown. Apostrophe variants and exam QA: not covered |
| R6 | Yusupov, Salaev et al. 2026 | Submitted to IEEE Access; GitHub README | Morphology-aware tokenizers; news classification with small Transformer | Macro-F1 72.0 vs 69.8 for plain BPE | No LLMs; treats all apostrophe forms as equal | Tokenizer → downstream for Uzbek, outside LLMs |
| R7 | deJonge and Chambers 2026 | Peer reviewed, WNUT 2026; full PDF read | Homoglyph lookalikes for ASCII letters and digits (codebox/homoglyph set); letter/digit ID, word recovery, phone numbers, MMLU with 20% characters swapped; Gemma 3, Llama 3.2, OLMo 2, Qwen3, Mistral, GPT models | Large MMLU drops (Qwen almost 50%); tokenization plus log model size explain fragility across models (R² = 0.73) | English/ASCII only; no apostrophe or quotation-mark swaps; adversarial-style symbols rather than real spelling variants | Shows character noise can break LLMs and links it to tokenization across models. Does not cover natural Uzbek variants or within-model item-level tests |
| R8 | Staffini 2026 | Peer reviewed, LoResLM 2026 | Orthographic perturbations (diacritics, apostrophes) on Ladin variety identification | Diacritic stripping hurt most; apostrophe normalisation changed no sentences; fertility weakly linked to robustness | Classifiers, not LLM QA | Method template, other language |
| R11 | Kletz et al. 2026, "Are Language Models Script-Aware?" | arXiv 2610.08037 v1; comment says accepted to AACL-IJCNLP 2026 (proceedings not found); full text read | Output-script fidelity and script-instruction following; Crimean Tatar, Kazakh, Serbian, French, English; 1,000 items each; 5 open 7–8B + 7 API models; GlotLID | Latin input → Latin output ≥98.9%; Cyrillic fidelity 13.4%–98%; prompt language shifts results 10–12 points; LLM-judged quality stable within ~0–10 points across scripts | Measures output script, not correctness; quality on 10% sample by LLM judge; GlotLID errors; older models; no Uzbek, no apostrophes | Script affects behaviour; whole-script changes leave quality fairly stable. Does not cover within-script spelling or graded answers |

Less direct: TokLens [R9], Token Tax [R10], UzbekPER [R12], Saidzoda et al. [R13], UzLiB [R14].

## Gap check

| Possible gap | Status | Evidence |
| --- | --- | --- |
| Apostrophe variation changes model answers, not just token counts | Open | R3, R4 measure tokens only; R12 speech only; R7 general, not Uzbek |
| Normalisation improves accuracy consistently across models | Open for Uzbek | No Uzbek study; R8 found no effect of apostrophe normalisation in Ladin |
| Latin/Cyrillic differences affect reasoning and maths | Partly covered | R1 (exam incl. maths), R5 (grammar). New alphabet on reasoning: not tested |
| Tokenization overhead vs downstream accuracy | Covered across languages | R2, R9, R10; within-language controlled test missing |
| Effects differ between Uzbek and comparable languages | Partly covered | R1, R2 on overall accuracy; apostrophe effects not compared; low priority |

## Second pass (2026-12-13): what changed

- **R5 read in full.** UzBLiMP warns that likelihood scoring of whole sentences favours the version with fewer tokens.
  Our design avoids this: all four options are converted identically and we read only the answer-letter probability.
  Its reformed-alphabet losses (6.8–18 points for likelihood-scored open models, ≤0.4 for prompted chat models) make
  H3 plausible for open models.
- **R7 read in full.** It uses exotic lookalike symbols in English, not real spelling variants, and links fragility to
  tokenization across models. Our contribution stays distinct: natural Uzbek variants, within-model and item-level.
- **R10 verified:** peer reviewed at AfricaNLP 2026.
- **R3:** the full report was located but could not be read here; press sources agree answer quality was not tested.
- **Datasets inspected (R16, R17):** TUMLU-mini writes oʻ/gʻ almost always with ‘ (U+2018); Belebele almost always with ASCII '.
  The benchmark data themselves are inconsistent, which supports the study's relevance.

## Not yet searched

Google Scholar, Russian- and Uzbek-language journals.

## Update, 15 December 2026 (paper version 2.0)

- **Closest prior work: R21.** Apostrophe variants, a random mix, the full 2026 alphabet and each half of it, Cyrillic;
  six open models; Belebele and FLORES-200; letter log-probability scoring; McNemar + Holm; passage-cluster bootstrap.
  No significant apostrophe effect; full new alphabet −3.1 to −9.6 points; Qwen2.5-7B Ö/Ğ alone −1.2 (n.s.).
  Not peer reviewed.
- **New token-cost studies:** Roʻzimatov 2026 (Zenodo, R27) and Qodiraliyev 2026 (GitHub, R28) measure tokenization
  overhead of current and reformed alphabets; neither evaluates answers.
- **Method references added:** clustered matched-pair test (Durkalski et al. 2003, R24), TOST (Schuirmann 1987, R29),
  GEE (Liang and Zeger 1986, R30), Holm (1979, R25), MCQ selection bias (Zheng et al. 2024, R26), NF4 (QLoRA, R22).
- **Venues checked:** Kletz et al. (R11) still arXiv-only; Yusupov et al. (R6) still submitted; Belebele paper verified.
- **Revised gap statement:** what remains new is the matched meaning-neutral control, flip/confidence measures, the
  tokenization-size test and equivalence/non-inferiority inference, on one model. See `references.md`, verification pass.
