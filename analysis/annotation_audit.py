"""Annotation audit (reanalysis R-C). CPU only.

    python analysis/annotation_audit.py

1. Recounts, from the pinned Belebele file, every place where o/O/g/G is followed by an apostrophe-like mark:
   site types (distinct lower-cased word + mark position), occurrences, marks used, and the questions involved.
2. Checks these counts against experiments/annotation/sites.csv and machine_labels.csv, and checks that
   occurrences = changed oʻ/gʻ occurrences + exception occurrences (9,271 = 9,263 + 8).
3. Counts the apostrophe-like marks that do NOT follow o/g (mostly tutuq belgisi), which are never changed.
4. Classifies each machine decision by its evidential basis (Wikipedia majority with its margin, default rule for
   words absent from Wikipedia, individual AI review) and flags site types whose label is least certain.
5. Writes a stratified native-speaker validation sample (experiments/annotation/validation/), see
   experiments/annotation/VALIDATION.md. No native-speaker labels exist yet; nothing here claims they do.
"""
from __future__ import annotations

import csv
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import common as K

ANN = K.ROOT / "experiments" / "annotation"
VAL = ANN / "validation"
MARKS = K.bb.MARKS
WORD, SITE = K.bb.WORD, K.bb.SITE
FIELDS = K.bb.FIELDS
N_RANDOM = 100  # random Wikipedia-decided site types for an unbiased error estimate


def main():
    import json

    data = Path(K.data_path()).read_bytes().decode("utf-8")
    rows = [json.loads(line) for line in data.splitlines() if line.strip()]
    types, occ_marks, q_by_type = Counter(), Counter(), defaultdict(set)
    other_marks = Counter()
    for qi, r in enumerate(rows):
        for f in FIELDS:
            t = r[f]
            for w in WORD.finditer(t):
                word = w.group(0)
                for m in SITE.finditer(word):
                    key = (word.lower(), m.start() + 1)
                    types[key] += 1
                    occ_marks[word[m.start() + 1]] += 1
                    q_by_type[key].add(qi)
            # every apostrophe-like mark not directly after o/O/g/G
            for j, ch in enumerate(t):
                if ch in MARKS and not (j > 0 and t[j - 1] in "oOgG"):
                    other_marks[ch] += 1
    sites = list(csv.DictReader(open(ANN / "sites.csv", encoding="utf-8")))
    labels = {r["site_id"]: r for r in csv.DictReader(open(ANN / "machine_labels.csv", encoding="utf-8"))}
    key_of = {s["site_id"]: (s["word"], int(s["mark_index"])) for s in sites}
    exc = [r for r in labels.values() if r["machine_label"] != "OG"]
    exc_occ = sum(int(r["count"]) for r in exc)
    exc_q = sorted(set().union(*[q_by_type[key_of[r["site_id"]]] for r in exc]))
    checks = {
        "site_types_recount": len(types), "site_types_sites_csv": len(sites),
        "occurrences_recount": sum(types.values()), "occurrences_sites_csv": sum(int(s["count"]) for s in sites),
        "sites_csv_counts_match": all(types[key_of[s["site_id"]]] == int(s["count"]) for s in sites),
        "exception_types": len(exc), "exception_occurrences": exc_occ, "exception_questions": exc_q,
        "changed_occurrences": sum(types.values()) - exc_occ,
        "marks_after_og": {f"U+{ord(k):04X}": v for k, v in occ_marks.items()},
        "marks_not_after_og_never_changed": {f"U+{ord(k):04X}": v for k, v in other_marks.items()},
        "distinct_words": len({w for w, _ in types}),
        "questions_with_any_site": len(set().union(*q_by_type.values())),
    }
    # basis of each decision
    basis = Counter()
    flagged = []
    for sid, r in labels.items():
        og, tq, n = int(r["wiki_og"]), int(r["wiki_tutuq"]), int(r["count"])
        if r["method"] == "wikipedia":
            share = og / (og + tq)
            cat = "wikipedia, unanimous" if tq == 0 else ("wikipedia, >=95% oʻ/gʻ" if share >= 0.95 else
                                                         "wikipedia, <95% oʻ/gʻ (low margin)")
            if share < 0.95 or og + tq < 5:
                flagged.append(sid)
        elif r["machine_label"] == "OG":
            cat = "absent from Wikipedia, default OG"
            flagged.append(sid)
        else:
            cat = "individual AI review, NOT oʻ/gʻ"
            flagged.append(sid)
        basis[cat] += 1
        basis[cat + " (occurrences)"] += n
    # site types that look like names or loanwords: capitalised in every occurrence in the source text
    caps = defaultdict(lambda: [0, 0])
    for r in rows:
        for f in FIELDS:
            for w in WORD.finditer(r[f]):
                word = w.group(0)
                for m in SITE.finditer(word):
                    k = (word.lower(), m.start() + 1)
                    caps[k][0] += 1
                    caps[k][1] += word[0].isupper()
    always_cap = [sid for sid, k in key_of.items() if caps[k][0] == caps[k][1] and caps[k][0] > 0]
    checks["site_types_always_capitalised"] = len(always_cap)

    # ---- stratified validation sample
    rng = random.Random(f"{K.SEED}-validation")
    flagged_set = set(flagged) | set(always_cap)
    rest = sorted(sid for sid in labels if sid not in flagged_set)
    rnd = sorted(rng.sample(rest, N_RANDOM))
    sample = [(sid, "targeted") for sid in sorted(flagged_set)] + [(sid, "random") for sid in rnd]
    rng.shuffle(sample)  # annotators must not see the stratum or the machine label
    VAL.mkdir(exist_ok=True)
    by_id = {s["site_id"]: s for s in sites}
    key_rows = []
    blind = []
    for k, (sid, stratum) in enumerate(sample, 1):
        s, lab = by_id[sid], labels[sid]
        w, mi = s["word"], int(s["mark_index"])
        blind.append({"row": k, "site_id": sid, "word (mark in ⟦ ⟧)": w[:mi] + "⟦" + w[mi] + "⟧" + w[mi + 1:],
                      "count": s["count"], "example (word in [[ ]])": s["example"], "label": "", "note": ""})
        key_rows.append({"row": k, "site_id": sid, "stratum": stratum, "machine_label": lab["machine_label"],
                         "method": lab["method"], "wiki_og": lab["wiki_og"], "wiki_tutuq": lab["wiki_tutuq"],
                         "count": s["count"], "always_capitalised": int(sid in always_cap),
                         "stratum_size": len(flagged_set) if stratum == "targeted" else len(rest)})
    with open(VAL / "validation_key.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, list(key_rows[0]))
        wr.writeheader()
        wr.writerows(key_rows)
    for who in ("A", "B"):
        write_sheet(blind, VAL / f"validation_annotator_{who}.xlsx")
    checks["validation_sample"] = {"targeted": len(flagged_set), "random": N_RANDOM, "random_from": len(rest),
                                   "total_rows": len(sample),
                                   "occurrences_covered": sum(int(by_id[s]["count"]) for s, _ in sample)}
    checks["decision_basis"] = dict(basis)
    K.write_json("annotation_audit.json", checks)
    for k, v in checks.items():
        print(k, ":", v)


def write_sheet(rows, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "labels"
    head = list(rows[0])
    ws.append(head)
    for r in rows:
        ws.append([r[h] for h in head])
    for c in ws[1]:
        c.font = Font(bold=True)
    dv = DataValidation(type="list", formula1='"OG,TUTUQ,NAME,SUFFIX_SEP,QUOTE,UNSURE"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F2:F{len(rows) + 1}")
    for col, wdt in zip("ABCDEFG", (6, 9, 22, 7, 90, 12, 30)):
        ws.column_dimensions[col].width = wdt
    for row in ws.iter_rows(min_row=2):
        row[4].alignment = Alignment(wrap_text=True)
    about = wb.create_sheet("about")
    for line in [
        "Native-speaker validation of apostrophe labels (Belebele uzn_Latn). Read experiments/annotation/VALIDATION.md.",
        "Label the apostrophe shown in ⟦ ⟧ in column C, using the example sentence in column E.",
        "OG = part of the letter oʻ or gʻ (ko'p, to'g'ri, tog').",
        "TUTUQ = the tutuq belgisi ʼ that happens to follow o or g.",
        "NAME = apostrophe inside a foreign proper name (O'Flynn).",
        "SUFFIX_SEP = apostrophe separating an Uzbek suffix from a foreign word or name (Radio'da).",
        "QUOTE = quotation mark or other punctuation.  UNSURE = cannot decide (explain in note).",
        "Work alone. Do not look at the other annotator's sheet or at any machine label before you finish.",
    ]:
        about.append([line])
    about.column_dimensions["A"].width = 120
    wb.save(path)


if __name__ == "__main__":
    main()
