"""Pilot pipeline (protocol v1.0, docs/proposal.md). Data loading, item selection,
condition building, prompting and letter scoring.

Nothing here downloads more than the pinned dataset revision and the pinned model revisions.
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

import uzorth

DATASET = "jafarisbarov/TUMLU-mini"
DATASET_REVISION = "3523de73e1d1d784118d328f40b49d53afd6f334"
DATASET_SHA256 = {  # of the parquet files at that revision, checked on load
    "test": "21db1ec685ceacaf0c94e612cb911f28bf2e0dc6ccfdb0bf3113bea5d7fe799e",
}
PILOT_MODELS = {
    "Qwen/Qwen2.5-7B-Instruct": "a09a35458c702b33eeacc393d103063234e8bc28",
    "behbudiy/Llama-3.1-8B-Instruct-Uz": "a3df2de52950c8f2427245acc7c18907c7d79964",
}
# Protocol §10: pilot conditions. "C1_repeat" is the determinism check (T2).
# C4 and C5 added 2026-12-13 (team decision) so that N can be chosen on pilot items as §3 requires.
PILOT_CONDITIONS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "NF", "C1_repeat"]
N_PILOT = 100
SEED = uzorth.SEED
LETTERS = ["A", "B", "C", "D"]

PROMPT = (
    "The following is a multiple-choice question in Uzbek. "
    "Answer with the letter of the correct option only.\n"
    "{question}\n"
    "A. {o0}\nB. {o1}\nC. {o2}\nD. {o3}\n"
    "Answer:"
)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_items(parquet_path):
    import pandas as pd

    got = sha256(parquet_path)
    assert got == DATASET_SHA256["test"], f"dataset file hash {got} does not match the pinned revision"
    df = pd.read_parquet(parquet_path)
    items = []
    for i, r in df.iterrows():
        fields = [r["question"], *list(r["choices"])]
        assert len(fields) == 5, f"item {i}: expected 4 options"
        assert r["answer"] in LETTERS, f"item {i}: gold {r['answer']!r}"
        for t in fields:  # tutuq marks never follow o/g in the source (see uzorth)
            for j in range(len(t) - 1):
                assert not (t[j] in "oOgG" and t[j + 1] in uzorth.SOURCE_TUTUQ_MARKS), (i, t[j:j + 2])
        items.append({"item_id": int(i), "subject": r["subject"], "gold": r["answer"], "fields": fields})
    return items


def select_pilot(items, n=N_PILOT, seed=SEED):
    """Protocol §10: 100 items containing oʻ/gʻ, stratified by subject (7 subjects:
    two get 15, five get 14), fixed seed. Which subjects get 15 is also drawn with the seed."""
    rng = random.Random(f"{seed}-pilot")
    by_subj = {}
    for it in items:
        if uzorth.find_sites(it["fields"]):
            by_subj.setdefault(it["subject"], []).append(it)
    subjects = sorted(by_subj)
    extra = set(rng.sample(subjects, n - 14 * len(subjects)))
    chosen = []
    for s in subjects:
        k = 15 if s in extra else 14
        chosen += rng.sample(sorted(by_subj[s], key=lambda x: x["item_id"]), k)
    return sorted(chosen, key=lambda x: x["item_id"])


def build_condition(item, cond):
    """Returns (fields, meta) for one condition. C1 is built from the source; NF from C1."""
    src, sites = item["fields"], uzorth.find_sites(item["fields"])
    if cond in ("C1", "C1_repeat", "C2", "C3", "C4", "C5"):
        c = "C1" if cond == "C1_repeat" else cond
        return uzorth.apostrophe(src, sites, c), {}
    if cond == "C6":
        f, choice = uzorth.mixed(src, sites, item["item_id"])
        return f, {"c6_forms": choice}
    if cond == "C7":
        return uzorth.new_alphabet_og(src, sites), {}
    if cond == "NF":
        c1 = uzorth.apostrophe(src, sites, "C1")
        f, chosen = uzorth.noise_floor(c1, len(sites), item["item_id"])
        return f, {"nf_boundaries": chosen, "k": len(sites)}
    raise ValueError(cond)


def render(fields):
    q, *o = fields
    return PROMPT.format(question=q, o0=o[0], o1=o[1], o2=o[2], o3=o[3])


def chat_ids(tok, text):
    """Token ids of the full chat prompt, ending where the assistant's first token goes."""
    msgs = [{"role": "user", "content": text}]
    s = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
    # the rendered template already contains BOS/special tokens as text
    return tok.encode(s, add_special_tokens=False)


def letter_token_ids(tok):
    """Single-token ids for A-D as the assistant's first token (no leading space).
    Fails loudly if any letter is not a single token."""
    ids = {}
    for L in LETTERS:
        enc = tok.encode(L, add_special_tokens=False)
        assert len(enc) == 1, f"{L} is {len(enc)} tokens"
        ids[L] = enc[0]
    return ids


def item_token_count(tok, fields):
    """Tokens of the item text itself (question + options, no template)."""
    return sum(len(tok.encode(f, add_special_tokens=False)) for f in fields)


def _c1_position_map(c1, new):
    """Map each character position 0..len(new) of a converted field to a position in the C1 field.
    Unchanged text maps one to one; inside a changed span, position j maps to
    start_in_C1 + min(j - start_in_new, length_of_C1_span), so inserted spaces (NF) collapse onto
    the C1 position where they were inserted and o + mark -> single letter (C7) maps to the span edges."""
    import difflib
    m = [0] * (len(new) + 1)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, c1, new, autojunk=False).get_opcodes():
        for j in range(j1, j2 + 1):
            m[j] = i1 + (j - j1 if op == "equal" else min(j - j1, i2 - i1))
    return m


def _boundaries(tok, text):
    """Character positions where a token ends (byte tokens inside one character share an end)."""
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    return {end for _, end in enc["offset_mapping"]}


def _edit_distance(x, y):
    prev = list(range(len(y) + 1))
    for i, a in enumerate(x, 1):
        cur = [i]
        for j, b in enumerate(y, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a != b)))
        prev = cur
    return prev[-1]


def tokenization_change(tok, c1_fields, new_fields):
    """Tokenization change of a converted item relative to C1, summed over question and options.
    dn             = tokens(condition) - tokens(C1)   (signed count change)
    boundary_change = size of the symmetric difference between the sets of token-end positions,
                      with the condition's positions mapped into C1 character coordinates.
    id_change      = edit distance between the token-id sequences (descriptive; catches a different
                      token in the same place, which the other two miss).
    All are 0 for an unchanged item."""
    dn = bc = ed = 0
    for a, b in zip(c1_fields, new_fields):
        ta, tb = tok.encode(a, add_special_tokens=False), tok.encode(b, add_special_tokens=False)
        dn += len(tb) - len(ta)
        ed += _edit_distance(ta, tb)
        m = _c1_position_map(a, b)
        bc += len(_boundaries(tok, a) ^ {m[e] for e in _boundaries(tok, b)})
    return {"dn": dn, "boundary_change": bc, "id_change": ed}


def score(model, tok, ids, letter_ids):
    """One forward pass, batch size 1, no padding. Returns probabilities over A-D
    (softmax restricted to the four letter logits), the total probability mass the full
    softmax puts on A-D (a validity diagnostic), and the overall top-1 token."""
    import torch

    with torch.no_grad():
        x = torch.tensor([ids], device=model.device)
        logits = model(input_ids=x).logits[0, -1].float()
    full = torch.softmax(logits, dim=-1)
    lid = [letter_ids[L] for L in LETTERS]
    sub = torch.softmax(logits[lid], dim=-1)
    top = int(torch.argmax(logits))
    return {
        "probs": {L: float(p) for L, p in zip(LETTERS, sub)},
        "letter_mass": float(full[lid].sum()),
        "top_token": tok.decode([top]),
    }


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
