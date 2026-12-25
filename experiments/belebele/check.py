"""Checks before the Belebele run that need no GPU (protocol §12.3, §9). Run:
    python check.py --data uzn_Latn.jsonl [--tokenizer DIR] --out outputs/check_report.json

T1 for every item and condition: changes only at oʻ/gʻ sites (difflib), the round trip maps the
converted text back to C1, exception sites and all other apostrophes are untouched, NF adds exactly
k doubled spaces (or records a shortfall). T3: 4 options and a gold letter for every item.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import bb

sys.path.insert(0, str(bb.HERE.parent / "pilot"))
from prep_check import nf_exact  # noqa: E402

CONDS = ["C2", "C3", "C4", "C5", "C6", "C7"]


def check_item(it):
    probs = []
    src, sites = it["fields"], bb.U.find_sites(it["fields"])
    c1, _ = bb.build_condition(it, "C1")
    if c1 != src:
        probs.append("C1 differs from the canonical source")
    ref = [bb.U.round_trip(a) for a in c1]
    for cond in CONDS:
        f, _ = bb.build_condition(it, cond)
        probs += [f"{cond}: {p}" for p in bb.U.diff_only_at_sites(src, f, sites, 1 if cond == "C7" else 2)]
        if [bb.U.round_trip(a) for a in f] != ref:
            probs.append(f"{cond}: round trip differs")
    # canonical text differs from the original file only at oʻ/gʻ marks (and only by mark -> U+02BB)
    for a, b in zip(it["source_fields"], src):
        if len(a) != len(b) or any(x != y and not (y == "ʻ" and x in bb.MARKS) for x, y in zip(a, b)):
            probs.append("canonicalisation changed something other than an oʻ/gʻ mark")
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--tokenizer", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items = bb.load_items(a.data)
    sel, ev = bb.split(items)
    rep = {"n_items": len(items), "n_passages": len({i["passage_id"] for i in items}),
           "gold": Counter(i["gold"] for i in items), "selection_ids": sel, "n_evaluation": len(ev),
           "items_without_sites": [i["item_id"] for i in items if not bb.U.find_sites(i["fields"])],
           "items_with_exception_sites": [i["item_id"] for i in items if i["n_exception_sites"]],
           "og_sites": sum(len(bb.U.find_sites(i["fields"])) for i in items),
           "problems": {}, "nf_shortfalls": []}
    for it in items:
        p = check_item(it)
        if not nf_exact(it):
            f, meta = bb.build_condition(it, "NF")
            rep["nf_shortfalls"].append({"item_id": it["item_id"], "k": meta["k"],
                                         "achieved": len(meta["nf_boundaries"])})
        if p:
            rep["problems"][it["item_id"]] = p
    if a.tokenizer:
        from transformers import AutoTokenizer

        tok = AutoTokenizer.from_pretrained(a.tokenizer)
        rep["letter_ids"] = bb.P.letter_token_ids(tok)
        lens = sorted(len(bb.P.chat_ids(tok, bb.render(i["fields"]))) for i in items)
        rep["prompt_tokens_C1"] = {"median": lens[len(lens) // 2], "max": lens[-1]}
        ch = {}
        for cond in ["C2", "C3", "C4", "C5", "C6", "C7", "NF"]:
            r = [bb.P.tokenization_change(tok, i["fields"], bb.build_condition(i, cond)[0]) for i in items]
            ch[cond] = {k: sum(x[k] for x in r) / len(r) for k in ("dn", "boundary_change", "id_change")}
        rep["mean_tokenization_change_vs_C1"] = ch
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rep, indent=1, default=dict), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("n_items", "og_sites", "nf_shortfalls", "items_with_exception_sites")}),
          "problems:", len(rep["problems"]))


if __name__ == "__main__":
    main()
