"""Belebele main run, one model (protocol §12). Resumable: rows already in raw_<model>.jsonl are skipped.

    python run_belebele.py --data uzn_Latn.jsonl --out outputs/run
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import bb

sys.path.insert(0, str(bb.HERE.parent / "pilot"))
from run_pilot import load_model  # noqa: E402  (same loading code as the pilot, incl. the adapter fix)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default=bb.MODEL)
    ap.add_argument("--revision", default=None)
    ap.add_argument("--quant", default="nf4", choices=["nf4", "fp16", "fp32"])
    ap.add_argument("--conditions", nargs="*", default=bb.CONDITIONS)
    ap.add_argument("--limit", type=int, default=None, help="validation only: first N items")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import torch
    import transformers

    rev = a.revision or bb.P.PILOT_MODELS[a.model]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = a.model.replace("/", "__")
    raw = out / f"raw_{tag}.jsonl"
    done = set()
    if raw.exists():
        for l in raw.open(encoding="utf-8"):
            r = json.loads(l)
            done.add((r["item_id"], r["condition"]))
    items = bb.load_items(a.data)
    sel, _ = bb.split(items)
    if a.limit:
        items = items[: a.limit]
    model, tok = load_model(a.model, rev, a.quant)
    letters = bb.P.letter_token_ids(tok)
    log_path = out / f"log_{tag}.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {"sessions": []}
    log.update({"model": a.model, "revision": rev, "quant": a.quant, "conditions": a.conditions,
                "dataset": bb.DATASET, "dataset_revision": bb.DATASET_REVISION, "n_items": len(items),
                "selection_ids": sel, "letter_ids": letters})
    log["sessions"].append({"torch": torch.__version__, "transformers": transformers.__version__,
                            "cuda": torch.version.cuda, "python": platform.python_version(),
                            "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                            "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "rows_already_done": len(done)})
    try:
        import bitsandbytes
        log["sessions"][-1]["bitsandbytes"] = bitsandbytes.__version__
    except ImportError:
        pass
    log_path.write_text(json.dumps(log, indent=1), encoding="utf-8")
    sel_set = set(sel)
    t_all = time.time()
    with raw.open("a", encoding="utf-8") as fh:
        for cond in a.conditions:
            n = 0
            for it in items:
                if (it["item_id"], cond) in done or (cond == "C1_repeat" and it["item_id"] not in sel_set):
                    continue
                fields, meta = bb.build_condition(it, cond)
                ids = bb.P.chat_ids(tok, bb.render(fields))
                t0 = time.time()
                r = bb.P.score(model, tok, ids, letters)
                dt = time.time() - t0
                pred = max(r["probs"], key=r["probs"].get)
                row = {"item_id": it["item_id"], "passage_id": it["passage_id"], "condition": cond,
                       "gold": it["gold"], "pred": pred, "correct": pred == it["gold"], "probs": r["probs"],
                       "p_gold": r["probs"][it["gold"]], "letter_mass": r["letter_mass"],
                       "top_token": r["top_token"], "n_item_tokens": bb.P.item_token_count(tok, fields),
                       "n_prompt_tokens": len(ids), "n_sites": len(bb.U.find_sites(it["fields"])),
                       "seconds": dt, **bb.P.tokenization_change(tok, it["fields"], fields), **meta}
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                n += 1
                if n % 50 == 0:
                    fh.flush()
                    print(f"{cond}: {n} new rows ({time.time() - t_all:.0f} s)", flush=True)
            fh.flush()
            print(f"{cond}: done ({n} new rows)", flush=True)
    log["sessions"][-1]["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    log["sessions"][-1]["seconds"] = time.time() - t_all
    log_path.write_text(json.dumps(log, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
