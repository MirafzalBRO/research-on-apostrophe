"""Download the pinned third-party inputs needed by the reanalysis (not redistributed in this repository).

    python analysis/fetch_inputs.py [--wikipedia]

- Belebele uzn_Latn (facebook/belebele @ c8e56b6f, CC BY-SA 4.0) -> data/belebele/uzn_Latn.jsonl (SHA-256 checked)
- Qwen2.5-7B-Instruct tokenizer files only (@ a09a3545, Apache-2.0) -> data/qwen_tokenizer/
- optional: Uzbek Wikipedia 20231101.uz parquet (@ b04c8d1c, ~210 MB) -> data/wikipedia/, to re-run machine_labels.py
If downloads fail behind a proxy, try HF_HUB_DISABLE_XET=1.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BELEBELE = ("facebook/belebele", "data/uzn_Latn.jsonl", "c8e56b6fb6e58e7000e648ffb8828375ac7c059b",
            "4dfc231dbda70767f5e2e7b033cd0fe7ed23e9b9694d560cc1ce248206519202")
QWEN = ("Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28",
        ["tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt"])
WIKI = ("wikimedia/wikipedia", "20231101.uz/train-00000-of-00001.parquet", "b04c8d1ceb2f5cd4588862100d08de323dccfbaa",
        "363727064ab06ec69e2446690dff76052430f8d63816cc509cf97e5b743bac9a")


def get(repo, fname, rev, dest, sha=None, repo_type="dataset"):
    from huggingface_hub import hf_hub_download

    dest.parent.mkdir(parents=True, exist_ok=True)
    p = hf_hub_download(repo, fname, revision=rev, repo_type=repo_type)
    shutil.copyfile(p, dest)
    if sha:
        got = hashlib.sha256(dest.read_bytes()).hexdigest()
        assert got == sha, f"{dest}: sha256 {got} != {sha}"
    print("ok", dest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wikipedia", action="store_true")
    a = ap.parse_args()
    get(BELEBELE[0], BELEBELE[1], BELEBELE[2], ROOT / "data/belebele/uzn_Latn.jsonl", BELEBELE[3])
    for f in QWEN[2]:
        get(QWEN[0], f, QWEN[1], ROOT / "data/qwen_tokenizer" / f, repo_type="model")
    if a.wikipedia:
        get(WIKI[0], WIKI[1], WIKI[2], ROOT / "data/wikipedia/uz.parquet", WIKI[3])


if __name__ == "__main__":
    main()
