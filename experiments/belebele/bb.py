"""Belebele uzn_Latn items, oʻ/gʻ canonicalisation and conditions (protocol §12).

Reuses the TUMLU pilot code (../pilot) for the transformations, scoring and tokenization measures,
so both studies apply exactly the same conditions.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pilot"))
import pipeline as P  # noqa: E402
import uzorth as U  # noqa: E402

DATASET = "facebook/belebele"
DATASET_FILE = "data/uzn_Latn.jsonl"
DATASET_REVISION = "c8e56b6fb6e58e7000e648ffb8828375ac7c059b"
DATASET_SHA256 = "4dfc231dbda70767f5e2e7b033cd0fe7ed23e9b9694d560cc1ce248206519202"
MODEL = "Qwen/Qwen2.5-7B-Instruct"
FIELDS = ["flores_passage", "question", "mc_answer1", "mc_answer2", "mc_answer3", "mc_answer4"]
EXCEPTIONS_CSV = HERE.parent / "annotation" / "belebele_exceptions_machine.csv"
SEED = 2027
N_SELECT_MIN = 100
CONDITIONS = ["C1", "C1_repeat", "C2", "C3", "C4", "C5", "C6", "C7", "NF"]  # C1_repeat: selection set only

# same word tokenisation as experiments/annotation/prepare_annotation.py (site ids depend on it)
MARKS = "'‘’ʻʼ`"
WORD = re.compile(r"[^\s.,;:!?()\"«»“”\-–—/]+")
SITE = re.compile(r"[oOgG][" + re.escape(MARKS) + "]")

PROMPT = ("The following is a passage in Uzbek, followed by a multiple-choice question about it. "
          "Answer with the letter of the correct option only.\n"
          "Passage: {passage}\nQuestion: {question}\nA. {o0}\nB. {o1}\nC. {o2}\nD. {o3}\nAnswer:")


def load_exceptions(path=EXCEPTIONS_CSV):
    return {(r["word"], int(r["mark_index"])) for r in csv.DictReader(open(path, encoding="utf-8"))}


def canonicalise(text, exceptions):
    """Write every oʻ/gʻ site as U+02BB (C1). Exception sites and all other apostrophes stay as they are.
    Returns (text, n_og_sites, n_exception_sites)."""
    out, n_og, n_exc, last = [], 0, 0, 0
    for w in WORD.finditer(text):
        word = w.group(0)
        for m in SITE.finditer(word):
            pos = w.start() + m.start() + 1  # position of the mark in text
            if (word.lower(), m.start() + 1) in exceptions:
                n_exc += 1
                continue
            out.append(text[last:pos])
            out.append("ʻ")
            last = pos + 1
            n_og += 1
    out.append(text[last:])
    return "".join(out), n_og, n_exc


def load_items(path, exceptions=None):
    data = Path(path).read_bytes()
    got = hashlib.sha256(data).hexdigest()
    assert got == DATASET_SHA256, f"dataset file hash {got} does not match the pinned revision"
    exceptions = load_exceptions() if exceptions is None else exceptions
    items = []
    for i, line in enumerate(l for l in data.decode("utf-8").splitlines() if l.strip()):
        r = json.loads(line)
        fields, n_og, n_exc = [], 0, 0
        for f in FIELDS:
            t, a, b = canonicalise(r[f], exceptions)
            fields.append(t)
            n_og, n_exc = n_og + a, n_exc + b
        assert len(U.find_sites(fields)) == n_og, i
        gold = "ABCD"[int(r["correct_answer_num"]) - 1]
        items.append({"item_id": i, "passage": r["flores_passage"], "gold": gold, "fields": fields,
                      "source_fields": [r[f] for f in FIELDS], "n_exception_sites": n_exc})
    # passage id: index of the distinct passage text, in order of first appearance
    pid = {}
    for it in items:
        it["passage_id"] = pid.setdefault(it.pop("passage"), len(pid))
    return items


def split(items, seed=SEED, n_min=N_SELECT_MIN):
    """§12.5: whole passages, shuffled with a fixed seed, until >= n_min questions. Returns (selection, evaluation) ids."""
    pids = sorted({it["passage_id"] for it in items})
    random.Random(f"{seed}-select").shuffle(pids)
    by = {}
    for it in items:
        by.setdefault(it["passage_id"], []).append(it["item_id"])
    sel = []
    for p in pids:
        if len(sel) >= n_min:
            break
        sel += by[p]
    sel = sorted(sel)
    ev = sorted(set(it["item_id"] for it in items) - set(sel))
    return sel, ev


def render(fields):
    p, q, *o = fields
    return PROMPT.format(passage=p, question=q, o0=o[0], o1=o[1], o2=o[2], o3=o[3])


def build_condition(item, cond):
    return P.build_condition(item, cond)
