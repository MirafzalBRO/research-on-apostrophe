"""Run the pilot for one model (protocol v1.0 §10). Writes raw outputs and a log.

    python run_pilot.py --data test.parquet --model Qwen/Qwen2.5-7B-Instruct --out outputs/

Each output line = one (item, condition): probabilities over A-D, prediction, gold,
token count of the item text, letter mass, top-1 token and timing. Nothing is
aggregated here; see analyze.py.
"""
from __future__ import annotations

import argparse
import os
import json
import platform
import time
from pathlib import Path

import pipeline as P
import uzorth as U


def load_model(name, revision, quant):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from huggingface_hub import snapshot_download

    # Download the pinned revision without any LoRA adapter files. Some repositories (e.g.
    # behbudiy/Llama-3.1-8B-Instruct-Uz) ship full merged weights plus a leftover adapter_config.json;
    # with peft installed, transformers would then try to load the adapter's gated base model instead.
    # The files go to a dedicated folder rather than the shared Hugging Face cache, because a cache
    # snapshot can still hold an adapter_config.json from an earlier attempt in the same session.
    path = snapshot_download(name, revision=revision, ignore_patterns=["adapter_config.json", "adapter_model.*"],
                             local_dir=os.path.join("models", f"{name.replace('/', '__')}@{revision}"))
    stray = [f for f in os.listdir(path) if f.startswith("adapter_")]
    assert not stray, f"adapter files present in {path}: {stray}"
    tok = AutoTokenizer.from_pretrained(path)
    kw = {"device_map": "auto"}
    if quant == "nf4":
        from transformers import BitsAndBytesConfig

        kw["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
    elif quant == "fp16":
        kw["dtype"] = torch.float16
    else:  # fp32, CPU validation only
        kw["dtype"] = torch.float32
    model = AutoModelForCausalLM.from_pretrained(path, **kw)
    model.eval()
    return model, tok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--revision", default=None, help="defaults to the pinned revision for pilot models")
    ap.add_argument("--quant", default="nf4", choices=["nf4", "fp16", "fp32"])
    ap.add_argument("--conditions", nargs="*", default=P.PILOT_CONDITIONS)
    ap.add_argument("--limit", type=int, default=None, help="validation only: first N pilot items")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    import torch
    import transformers

    rev = a.revision or P.PILOT_MODELS[a.model]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = a.model.replace("/", "__")
    torch.manual_seed(P.SEED)

    items = P.select_pilot(P.load_items(a.data))
    if a.limit:
        items = items[: a.limit]
    model, tok = load_model(a.model, rev, a.quant)
    letters = P.letter_token_ids(tok)

    log = {
        "model": a.model, "revision": rev, "quant": a.quant, "conditions": a.conditions,
        "n_items": len(items), "item_ids": [it["item_id"] for it in items],
        "dataset": P.DATASET, "dataset_revision": P.DATASET_REVISION,
        "torch": torch.__version__, "transformers": transformers.__version__,
        "cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "python": platform.python_version(), "letter_ids": letters,
        "nf_shortfalls": [], "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    try:
        import bitsandbytes
        log["bitsandbytes"] = bitsandbytes.__version__
    except ImportError:
        pass

    rows = []
    t_all = time.time()
    for cond in a.conditions:
        for it in items:
            fields, meta = P.build_condition(it, cond)
            if cond == "NF" and len(meta["nf_boundaries"]) < meta["k"]:
                log["nf_shortfalls"].append({"item_id": it["item_id"], "k": meta["k"],
                                             "achieved": len(meta["nf_boundaries"])})
            ids = P.chat_ids(tok, P.render(fields))
            t0 = time.time()
            r = P.score(model, tok, ids, letters)
            dt = time.time() - t0
            pred = max(r["probs"], key=r["probs"].get)
            rows.append({
                "item_id": it["item_id"], "subject": it["subject"], "condition": cond,
                "gold": it["gold"], "pred": pred, "correct": pred == it["gold"],
                "probs": r["probs"], "p_gold": r["probs"][it["gold"]],
                "letter_mass": r["letter_mass"], "top_token": r["top_token"],
                "n_item_tokens": P.item_token_count(tok, fields), "n_prompt_tokens": len(ids),
                "n_sites": len(U.find_sites(it["fields"])), "seconds": dt,
                **P.tokenization_change(tok, P.build_condition(it, "C1")[0], fields), **meta,
            })
        print(f"{cond}: done ({len(items)} items)", flush=True)
    log["total_seconds"] = time.time() - t_all
    log["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    P.write_jsonl(out / f"raw_{tag}.jsonl", rows)
    (out / f"log_{tag}.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: log[k] for k in ("model", "total_seconds", "nf_shortfalls")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
