# Pilot run 1 (13 Dec 2026, Colab T4, code at 93226c1)

Unmodified contents of `pilot_outputs.zip` uploaded by the team.

- Qwen2.5-7B-Instruct: completed (100 items × 9 conditions).
- Llama-3.1-8B-Instruct-Uz: **did not run**. Loading failed with a 401 for the gated
  meta-llama/Llama-3.1-8B-Instruct (`stdout_llama_uz.txt`). The pinned repository revision contains full merged
  weights and also a LoRA `adapter_config.json`; with peft installed (Colab), transformers follows the adapter to its
  gated base model.
- `pilot_summary.*` were produced from the Qwen run alone, so its decision line is not the pilot decision.
