# Pilot run 2 (13 Dec 2026, Colab T4)

Unmodified contents of the uploaded `pilot_outputs.zip`.

- **Code actually run: 31b27c3** (the tracebacks show the fixed `load_model`, and the script path
  `/content/research/experiments/pilot/research/...` shows the repository was cloned inside the run-1 checkout,
  because the Colab runtime was reused). `pipeline_commit.txt` says 93226c1: it is the stale file left by run 1,
  not the commit of this run.
- Qwen2.5-7B-Instruct: completed. All 900 predictions and probabilities are identical to run 1
  (largest probability difference 0.0).
- Llama-3.1-8B-Instruct-Uz: **did not run**. The reused runtime's Hugging Face cache still held
  `adapter_config.json` from run 1, so transformers tried to load `adapter_model.safetensors`, which the fix
  had (correctly) not downloaded. Reproduced locally; fix proposed on branch `fix/stale-adapter-cache`.
- No `pilot_summary.*`: the notebook skipped the decision because one model did not finish.
