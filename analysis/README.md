# Reanalysis (paper version 2.0)

Post-hoc analyses of the recorded Belebele run. They read `experiments/belebele/outputs/run_d034ebb/` and never modify
it. Rationale: `../docs/reanalysis_plan.md`. Everything runs on a CPU.

| Script | Output (`results/`) | What it does |
| --- | --- | --- |
| `fetch_inputs.py` | `../data/` | Downloads the pinned Belebele file and Qwen tokenizer (and optionally Wikipedia) |
| `tokenization_audit.py` | `tokenization_full.csv`, `tokenization_audit.json` | Re-tokenizes all 7,200 model inputs; verifies recorded lengths and field-level measures; complete-input Δn, *b*, *d* |
| `annotation_audit.py` | `annotation_audit.json`, `../experiments/annotation/validation/` | Recounts apostrophe sites; decision basis of machine labels; stratified validation sheets |
| `reanalyze.py` | `reanalysis.json` | Accuracy, flips, cluster-adjusted and randomization tests, equivalence, non-inferiority, H1–H3, robustness |
| `figures.py` | `../manuscript/figures/` | Figures 1–5 (PDF and PNG) |
| `tables.py` | `../manuscript/tables/` | Markdown tables inserted into the paper at build time |
| `verify_manuscript.py` | – | Checks 73 numbers in the paper text against the result files; exits non-zero on any mismatch |
| `tests/` | – | Unit tests for the statistical functions |

Run everything with `make reanalysis verify test` from the repository root. Paths to inputs can be overridden with
`BELEBELE_UZN` and `QWEN_TOKENIZER`. Bootstrap resamples: 10,000 (seed 2027, numpy); regression bootstrap 2,000;
randomization tests 100,000 draws. Runtime about 5 minutes (tokenization audit 2.5 min).
