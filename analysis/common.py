"""Shared helpers for the post-hoc reanalysis (analysis/). Reads the ORIGINAL raw outputs; never writes to them.

All paths are relative to the repository root. The Belebele file and the Qwen tokenizer are not redistributed
here; see analysis/README.md for how to download the pinned revisions.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BELEBELE_DIR = ROOT / "experiments" / "belebele"
RUN_DIR = BELEBELE_DIR / "outputs" / "run_d034ebb"
RAW = RUN_DIR / "raw_Qwen__Qwen2.5-7B-Instruct.jsonl"
RESULTS = Path(__file__).resolve().parent / "results"
sys.path.insert(0, str(BELEBELE_DIR))
sys.path.insert(0, str(ROOT / "experiments" / "pilot"))
import bb  # noqa: E402

SEED = 2027
APOS = ["C2", "C3", "C4", "C5", "C6"]
CONDS = ["C2", "C3", "C4", "C5", "C6", "C7", "NF"]
LABEL = {"C1": "C1 ʻ (U+02BB)", "C2": "C2 ‘ (U+2018)", "C3": "C3 ' (U+0027)", "C4": "C4 ` (U+0060)",
         "C5": "C5 ʼ (U+02BC)", "C6": "C6 mixed", "C7": "C7 Ö/Ğ", "NF": "NF double spaces"}


def data_path():
    p = os.environ.get("BELEBELE_UZN", str(ROOT / "data" / "belebele" / "uzn_Latn.jsonl"))
    if not Path(p).exists():
        sys.exit(f"Belebele file not found at {p}. Set BELEBELE_UZN or see analysis/README.md")
    return p


def tokenizer_path():
    p = os.environ.get("QWEN_TOKENIZER", str(ROOT / "data" / "qwen_tokenizer"))
    if not Path(p).exists():
        sys.exit(f"Qwen tokenizer not found at {p}. Set QWEN_TOKENIZER or see analysis/README.md")
    return p


def load_raw(path=RAW):
    by = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            by.setdefault(r["condition"], {})[r["item_id"]] = r
    return by


def write_json(name, obj):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
