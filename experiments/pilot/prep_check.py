"""Pre-pilot checks that need no GPU. Run:
    python prep_check.py --data test.parquet --tokenizers DIR1 DIR2 --out outputs/prep_report.json

Checks (protocol §9): transformations change nothing outside oʻ/gʻ sites; round trip to C1
is byte-identical; NF adds exactly k doubled spaces and nothing else; letters A-D are single
tokens; and per-condition token counts for each pilot tokenizer.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict

import pipeline as P
import uzorth as U

CONDS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "NF"]


def check_item(it):
    probs = []
    src, sites = it["fields"], U.find_sites(it["fields"])
    c1, _ = P.build_condition(it, "C1")
    for cond in CONDS:
        f, meta = P.build_condition(it, cond)
        if cond == "NF":
            continue  # checked exactly in nf_exact()
        new_len = 1 if cond == "C7" else 2
        probs += [f"{cond}: {p}" for p in U.diff_only_at_sites(src, f, sites, new_len)]
        if [U.round_trip(a) for a in f] != c1:
            probs.append(f"{cond}: round trip to C1 not byte-identical")
    return probs


def nf_exact(it):
    """Stronger NF check: remove the inserted spaces at the recorded boundaries and compare."""
    c1, _ = P.build_condition(it, "C1")
    f, meta = P.build_condition(it, "NF")
    out = list(f)
    # boundaries are in C1 coordinates; in the NF text each earlier insertion in the same
    # field shifts later ones by one character
    shifted, seen = [], Counter()
    for fi, pos in sorted(meta["nf_boundaries"]):
        shifted.append((fi, pos + seen[fi]))
        seen[fi] += 1
    for fi, pos in sorted(shifted, reverse=True):
        assert out[fi][pos:pos + 2] == "  ", "NF boundary is not a doubled space"
        out[fi] = out[fi][:pos] + out[fi][pos + 1:]
    return out == c1 and len(meta["nf_boundaries"]) == meta["k"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--tokenizers", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    items = P.load_items(a.data)
    pilot = P.select_pilot(items)
    pilot_ids = {it["item_id"] for it in pilot}
    report = {"n_items": len(items), "n_with_og": sum(1 for it in items if U.find_sites(it["fields"])),
              "pilot_item_ids": sorted(pilot_ids),
              "pilot_subjects": Counter(it["subject"] for it in pilot),
              "pilot_gold": Counter(it["gold"] for it in pilot),
              "all_gold": Counter(it["gold"] for it in items)}

    problems = {}
    for it in items:
        p = check_item(it)
        if not nf_exact(it) and U.find_sites(it["fields"]):
            p.append("NF exact check failed")
        if p:
            problems[it["item_id"]] = p
    report["transformation_problems"] = problems
    report["sites_per_pilot_item"] = Counter(len(U.find_sites(it["fields"])) for it in pilot)

    tok_report = {}
    for d in a.tokenizers:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(d)
        letters = P.letter_token_ids(tok)
        per = defaultdict(list)
        for it in pilot:
            for cond in CONDS:
                f, _ = P.build_condition(it, cond)
                per[cond].append(P.item_token_count(tok, f))
        base = per["C1"]
        tok_report[d] = {
            "letter_ids": letters,
            "mean_tokens": {c: sum(v) / len(v) for c, v in per.items()},
            "mean_extra_vs_C1": {c: sum(x - y for x, y in zip(v, base)) / len(v) for c, v in per.items()},
            "items_with_any_change_vs_C1": {c: sum(1 for x, y in zip(v, base) if x != y) for c, v in per.items()},
            "prompt_example_tail": repr(tok.decode(P.chat_ids(tok, P.render(P.build_condition(pilot[0], "C1")[0]))[-12:])),
        }
    report["tokenizers"] = tok_report
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1, default=dict)
    print(json.dumps({k: v for k, v in report.items() if k != "pilot_item_ids"}, ensure_ascii=False, indent=1, default=dict))


if __name__ == "__main__":
    main()
