"""Tokenization audit (reanalysis R-A). CPU only; needs the pinned Qwen2.5-7B-Instruct tokenizer files.

    python analysis/tokenization_audit.py

What it does
1. Rebuilds every (question, condition) text exactly as run_belebele.py did and re-tokenizes it.
2. Verifies the recorded run measures: the full chat-template input length (n_prompt_tokens) and the original
   field-level measures (dn, boundary_change, id_change), in which passage, question and the four options are
   each tokenized in isolation, without the chat template, the field labels ("Passage:", "A." ...) and the space
   that precedes every field in the real prompt.
3. Recomputes the three measures on the exact complete model input (chat template applied, as fed to the model):
     dn_full   = len(ids_c) - len(ids_C1)
     b_full    = |token-end positions of C1  XOR  token-end positions of c mapped into C1 character coordinates|
     d_full    = Levenshtein distance between the two token-id sequences
     same_ids  = token-id sequences identical
     same_count, same_bounds = dn_full == 0, b_full == 0
4. Shows how one word is tokenized in every condition (table for the paper).

Outputs: results/tokenization_full.csv (one row per question x condition) and results/tokenization_audit.json.
"""
from __future__ import annotations

import csv
import difflib
import statistics as st
from collections import defaultdict

from rapidfuzz.distance import Levenshtein
from transformers import AutoTokenizer

import common as K

P = K.bb.P


def ends(tok, text):
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    return enc["input_ids"], {e for _, e in enc["offset_mapping"]}


def posmap(a, b):
    """Map character positions of b into a (same rule as pipeline._c1_position_map)."""
    m = [0] * (len(b) + 1)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        for j in range(j1, j2 + 1):
            m[j] = i1 + (j - j1 if op == "equal" else min(j - j1, i2 - i1))
    return m


def template(tok, text):
    return tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, tokenize=False)


def main():
    tok = AutoTokenizer.from_pretrained(K.tokenizer_path())
    items = K.bb.load_items(K.data_path())
    raw = K.load_raw()
    rows, problems = [], defaultdict(int)
    for it in items:
        i = it["item_id"]
        c1_fields, _ = K.bb.build_condition(it, "C1")
        s1 = template(tok, K.bb.render(c1_fields))
        ids1, e1 = ends(tok, s1)
        if len(ids1) != raw["C1"][i]["n_prompt_tokens"]:
            problems["C1 n_prompt_tokens mismatch"] += 1
        for c in K.CONDS:
            fields, _ = K.bb.build_condition(it, c)
            r = raw[c][i]
            s = template(tok, K.bb.render(fields))
            ids, e = ends(tok, s)
            if len(ids) != r["n_prompt_tokens"]:
                problems[f"{c} n_prompt_tokens mismatch"] += 1
            # original field-level measures, recomputed with the original function
            orig = P.tokenization_change(tok, c1_fields, fields)
            for k in ("dn", "boundary_change", "id_change"):
                if orig[k] != r[k]:
                    problems[f"{c} field-level {k} mismatch"] += 1
            m = posmap(s1, s)
            b_full = len(e1 ^ {m[x] for x in e})
            d_full = Levenshtein.distance(ids1, ids)
            rows.append({"item_id": i, "passage_id": it["passage_id"], "condition": c, "n_sites": r["n_sites"],
                         "n_tokens_C1_full": len(ids1), "n_tokens_full": len(ids),
                         "dn_field": r["dn"], "b_field": r["boundary_change"], "d_field": r["id_change"],
                         "dn_full": len(ids) - len(ids1), "b_full": b_full, "d_full": d_full,
                         "same_ids": int(ids == ids1), "same_count": int(len(ids) == len(ids1)),
                         "same_bounds": int(b_full == 0)})
    K.RESULTS.mkdir(exist_ok=True)
    with open(K.RESULTS / "tokenization_full.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summ = {}
    for c in K.CONDS:
        rs = [r for r in rows if r["condition"] == c]
        n = len(rs)
        f = lambda k: sum(r[k] for r in rs) / n  # noqa: E731
        summ[c] = {
            "n": n,
            "mean_dn_field": f("dn_field"), "mean_dn_full": f("dn_full"),
            "mean_abs_dn_full": sum(abs(r["dn_full"]) for r in rs) / n,
            "mean_b_field": f("b_field"), "mean_b_full": f("b_full"),
            "mean_d_field": f("d_field"), "mean_d_full": f("d_full"),
            "median_d_full": st.median(r["d_full"] for r in rs),
            "share_same_ids": f("same_ids"), "share_same_count": f("same_count"), "share_same_bounds": f("same_bounds"),
            "items_dn_full_differs_from_field": sum(r["dn_full"] != r["dn_field"] for r in rs),
            "items_b_full_differs_from_field": sum(r["b_full"] != r["b_field"] for r in rs),
            "mean_d_per_site": sum(r["d_full"] / r["n_sites"] for r in rs if r["n_sites"]) / sum(1 for r in rs if r["n_sites"]),
            "distinct_values": {k: len({r[k] for r in rs}) for k in ("dn_full", "b_full", "d_full")},
        }
    # how single words are tokenized under each form
    forms = {"C1": "ʻ", "C2": "‘", "C3": "'", "C4": "`", "C5": "ʼ"}
    examples = {}
    for w in ["koʻp", "boʻlgan", "oʻzbek", "toʻgʻri", "togʻ"]:
        ex = {}
        for c, mk in forms.items():
            t = " " + w.replace("ʻ", mk)
            ex[c] = [tok.decode([x]) for x in tok.encode(t, add_special_tokens=False)]
        t7 = " " + w.replace("oʻ", "ö").replace("gʻ", "ğ")
        ex["C7"] = [tok.decode([x]) for x in tok.encode(t7, add_special_tokens=False)]
        examples[w] = ex
    marks = {c: tok.encode(mk, add_special_tokens=False) for c, mk in forms.items()}
    out = {"n_rows": len(rows), "verification_problems": dict(problems),
           "verified": {"n_prompt_tokens_match_run": not any("n_prompt" in k for k in problems),
                        "field_level_measures_match_run": not any("field-level" in k for k in problems)},
           "per_condition": summ, "word_examples_leading_space": examples, "mark_token_ids": marks}
    K.write_json("tokenization_audit.json", out)
    print("problems:", dict(problems))
    for c, s in summ.items():
        print(f"{c}: dn field {s['mean_dn_field']:+.2f} full {s['mean_dn_full']:+.2f} | b field {s['mean_b_field']:.2f} "
              f"full {s['mean_b_full']:.2f} | d field {s['mean_d_field']:.2f} full {s['mean_d_full']:.2f} | "
              f"same ids {s['share_same_ids']:.3f} count {s['share_same_count']:.3f} bounds {s['share_same_bounds']:.3f}")
    for w, ex in examples.items():
        print(w, {c: "|".join(t) for c, t in ex.items()})


if __name__ == "__main__":
    main()
