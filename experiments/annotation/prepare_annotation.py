"""Build the Belebele (uzn_Latn) tutuq annotation sheets.

    python prepare_annotation.py --data uzn_Latn.jsonl --out .

Every place where o, O, g or G is directly followed by an apostrophe-like mark is an annotation
"site". Sites are grouped by lower-cased word type and position of the mark in the word, so each
distinct spelling is labelled once. Output:
  sites.csv            all sites with frequency and one example (no labels)
  annotator_A.xlsx     sheet for annotator A (label column empty)
  annotator_B.xlsx     identical sheet for annotator B
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import OrderedDict
from pathlib import Path

DATASET = "facebook/belebele"
REVISION = "c8e56b6fb6e58e7000e648ffb8828375ac7c059b"
SHA256 = "4dfc231dbda70767f5e2e7b033cd0fe7ed23e9b9694d560cc1ce248206519202"  # data/uzn_Latn.jsonl
FIELDS = ["flores_passage", "question", "mc_answer1", "mc_answer2", "mc_answer3", "mc_answer4"]
MARKS = "'‘’ʻʼ`"
WORD = re.compile(r"[^\s.,;:!?()\"«»“”\-–—/]+")
SITE = re.compile(r"[oOgG][" + re.escape(MARKS) + "]")
LABELS = ["OG", "TUTUQ", "QUOTE", "UNSURE"]


def load(path):
    data = Path(path).read_bytes()
    got = hashlib.sha256(data).hexdigest()
    assert got == SHA256, f"unexpected file: sha256 {got}"
    return [json.loads(l) for l in data.decode("utf-8").splitlines() if l.strip()]


def extract(rows):
    """Return OrderedDict keyed by (word_lower, mark_index_in_word) -> info, most frequent first."""
    sites = {}
    for r in rows:
        for f in FIELDS:
            text = r[f]
            for w in WORD.finditer(text):
                word = w.group(0)
                for m in SITE.finditer(word):
                    key = (word.lower(), m.start() + 1)
                    s = sites.setdefault(key, {"word": word.lower(), "mark_index": m.start() + 1,
                                               "letter": word[m.start()].lower(), "marks": set(),
                                               "count": 0, "example": None})
                    s["count"] += 1
                    s["marks"].add(f"U+{ord(word[m.start() + 1]):04X}")
                    if s["example"] is None:
                        a, b = max(0, w.start() - 60), min(len(text), w.end() + 60)
                        s["example"] = ("…" if a else "") + text[a:w.start()] + "[[" + word + "]]" + \
                                       text[w.end():b] + ("…" if b < len(text) else "")
    ordered = sorted(sites.values(), key=lambda s: (-s["count"], s["word"], s["mark_index"]))
    out = OrderedDict()
    for i, s in enumerate(ordered, 1):
        s["site_id"] = f"S{i:04d}"
        s["marks"] = " ".join(sorted(s["marks"]))
        # show which mark is meant when a word has more than one
        w, k = s["word"], s["mark_index"]
        s["word_marked"] = w[:k] + "⟦" + w[k] + "⟧" + w[k + 1:]
        out[s["site_id"]] = s
    return out


def write_sheet(sites, path, annotator):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "labels"
    head = ["site_id", "word (mark in ⟦ ⟧)", "count", "example (word in [[ ]])", "label", "note"]
    ws.append(head)
    for s in sites.values():
        ws.append([s["site_id"], s["word_marked"], s["count"], s["example"], None, None])
    for c in ws[1]:
        c.font = Font(bold=True)
    for col, width in zip("ABCDEF", (9, 22, 7, 90, 10, 30)):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
        row[0].alignment = Alignment(wrap_text=True, vertical="top")
    fill = PatternFill("solid", fgColor="FFF2CC")
    dv = DataValidation(type="list", formula1='"' + ",".join(LABELS) + '"', allow_blank=True,
                        showErrorMessage=True, error="Choose OG, TUTUQ, QUOTE or UNSURE")
    ws.add_data_validation(dv)
    rng = f"E2:E{len(sites) + 1}"
    dv.add(rng)
    for row in ws[rng]:
        row[0].fill = fill
    ws.freeze_panes = "B2"
    info = wb.create_sheet("about")
    for line in [
        f"Annotator {annotator}. Work alone: do not look at the other annotator's sheet or discuss items.",
        "For each row, decide what the marked apostrophe ⟦ ⟧ after o or g is in this word:",
        "OG = part of the letter oʻ or gʻ (e.g. ko'p, to'g'ri, tog')",
        "TUTUQ = tutuq belgisi (glottal stop sign ʼ) that happens to follow o or g",
        "QUOTE = a quotation mark or other punctuation, not part of the word",
        "UNSURE = you cannot decide; write why in the note column",
        "You may use the official spelling dictionary (O'zbek tilining imlo lug'ati); write the dictionary form in note if a word is doubtful.",
        f"Source: {DATASET} uzn_Latn, revision {REVISION} (CC BY-SA 4.0).",
    ]:
        info.append([line])
    info.column_dimensions["A"].width = 120
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sites = extract(load(a.data))
    with (out / "sites.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "word", "mark_index", "letter", "marks_seen", "count", "example"])
        for s in sites.values():
            w.writerow([s["site_id"], s["word"], s["mark_index"], s["letter"], s["marks"], s["count"], s["example"]])
    for who in ("A", "B"):
        write_sheet(sites, out / f"annotator_{who}.xlsx", who)
    print(json.dumps({"sites": len(sites), "occurrences": sum(s["count"] for s in sites.values()),
                      "word_types": len({s["word"] for s in sites.values()})}))


if __name__ == "__main__":
    main()
