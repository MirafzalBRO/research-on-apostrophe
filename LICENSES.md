# Licences in this repository

Approved by the author on 15 Dec 2026, subject to applicable ownership and third-party permissions. The copyright notice in `LICENSE` is limited to rights the author holds. Supporting confirmations and the component audit are supplied separately.

| Material | Licence | Why |
| --- | --- | --- |
| Source code (`*.py`, notebooks, `Makefile`, `manuscript/build.py`) | MIT (`LICENSE`) | Permissive, common for research code |
| Paper, supplement, figures, tables, documentation | CC BY 4.0 | Standard for preprints |
| Model outputs (`experiments/*/outputs/**/raw_*.jsonl`, summaries, logs) | CC BY 4.0 | Contain item ids, probabilities and token counts only, no dataset text |
| `experiments/annotation/sites.csv`, `machine_labels.csv`, `belebele_exceptions_machine.csv`, `*.xlsx`, `validation/*` | CC BY-SA 4.0 | Contain words and sentence excerpts from Belebele (CC BY-SA 4.0); `machine_labels.csv` also contains counts derived from Uzbek Wikipedia (CC BY-SA 3.0 / GFDL) |
| `analysis/results/tokenization_full.csv` and other results | CC BY 4.0 | Derived numbers only |

Third-party material that is **not** redistributed here: Belebele (CC BY-SA 4.0, Meta), TUMLU-mini (CC BY 4.0),
Uzbek Wikipedia (CC BY-SA 3.0 / GFDL), Qwen2.5-7B-Instruct weights and tokenizer (Apache-2.0),
Llama-3.1-8B-Instruct-Uz (Llama 3.1 Community License). Download them at the pinned revisions with
`analysis/fetch_inputs.py` or the Colab notebooks.
