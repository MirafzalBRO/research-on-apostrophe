"""Agreement, adjudication and the final exception list for the Belebele tutuq annotation.

Step 1 (after both annotators finish):
    python agreement.py --a annotator_A.xlsx --b annotator_B.xlsx --out .
  -> agreement.json (statistics) and adjudication.xlsx (every disagreement or UNSURE, to settle)

Step 2 (after adjudication.xlsx has a final label and reason on every row):
    python agreement.py --a annotator_A.xlsx --b annotator_B.xlsx --adjudicated adjudication.xlsx --out .
  -> belebele_tutuq_exceptions.csv: every site whose final label is not OG, and final_labels.csv for all sites

Statistics (pre-specified in experiments/pilot/README.md, Belebele section):
  raw agreement      share of sites with the same label
  Cohen's kappa      over the four labels (OG, TUTUQ, QUOTE, UNSURE), sites unweighted
  occurrence-weighted agreement   the same, each site weighted by how often it occurs in Belebele
  positive agreement per label    2 * both / (A + B); the key one is TUTUQ, because OG dominates and can make
                                  kappa low even when agreement is high
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

LABELS = ["OG", "TUTUQ", "QUOTE", "UNSURE"]


def read_sheet(path, label_col="label"):
    from openpyxl import load_workbook

    ws = load_workbook(path, read_only=True)["labels"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    out = {}
    for r in rows[1:]:
        if not r or r[0] is None:
            continue
        d = dict(zip(head, r))
        lab = (d.get(label_col) or "").strip().upper() if isinstance(d.get(label_col), str) else d.get(label_col)
        out[d["site_id"]] = {**d, "label": lab}
    return out


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[l] * cb[l] for l in set(ca) | set(cb)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def stats(A, B, counts):
    ids = sorted(A)
    pairs = [(A[i]["label"], B[i]["label"]) for i in ids]
    total = sum(counts[i] for i in ids)
    res = {
        "sites": len(ids),
        "raw_agreement": sum(a == b for a, b in pairs) / len(pairs),
        "cohen_kappa": kappa(pairs),
        "occurrence_weighted_agreement": sum(counts[i] for i in ids if A[i]["label"] == B[i]["label"]) / total,
        "label_counts_A": dict(Counter(a for a, _ in pairs)),
        "label_counts_B": dict(Counter(b for _, b in pairs)),
        "positive_agreement": {},
    }
    for l in LABELS:
        both = sum(a == l and b == l for a, b in pairs)
        na, nb = sum(a == l for a, _ in pairs), sum(b == l for _, b in pairs)
        res["positive_agreement"][l] = (2 * both / (na + nb)) if na + nb else None
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--adjudicated")
    ap.add_argument("--sites", default=str(Path(__file__).with_name("sites.csv")))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)

    sites = {r["site_id"]: r for r in csv.DictReader(open(a.sites, encoding="utf-8"))}
    counts = {i: int(s["count"]) for i, s in sites.items()}
    A, B = read_sheet(a.a), read_sheet(a.b)
    assert set(A) == set(B) == set(sites), "sheets do not match sites.csv (rows added, removed or renamed?)"
    bad = [(who, i, d["label"]) for who, S in (("A", A), ("B", B)) for i, d in S.items() if d["label"] not in LABELS]
    assert not bad, f"{len(bad)} rows without a valid label, first ones: {bad[:10]}"

    res = stats(A, B, counts)
    todo = [i for i in sorted(sites) if A[i]["label"] != B[i]["label"] or "UNSURE" in (A[i]["label"], B[i]["label"])]
    res["rows_to_adjudicate"] = len(todo)
    (out / "agreement.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))

    if not a.adjudicated:
        from openpyxl import Workbook
        from openpyxl.worksheet.datavalidation import DataValidation

        wb = Workbook()
        ws = wb.active
        ws.title = "labels"
        ws.append(["site_id", "word", "count", "example", "label_A", "note_A", "label_B", "note_B",
                   "final", "reason"])
        for i in todo:
            s = sites[i]
            ws.append([i, s["word"], counts[i], s["example"], A[i]["label"], A[i].get("note"),
                       B[i]["label"], B[i].get("note"), None, None])
        dv = DataValidation(type="list", formula1='"OG,TUTUQ,QUOTE"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"I2:I{len(todo) + 1}")
        wb.save(out / "adjudication.xlsx")
        print(f"adjudication.xlsx: {len(todo)} rows to settle")
        return

    J = read_sheet(a.adjudicated, label_col="final")
    assert set(J) == set(todo), "adjudication sheet rows differ from the disagreements"
    missing = [i for i, d in J.items() if d["label"] not in ("OG", "TUTUQ", "QUOTE") or not d.get("reason")]
    assert not missing, f"{len(missing)} adjudication rows need a final label and a reason: {missing[:10]}"
    final = {i: (J[i]["label"] if i in J else A[i]["label"]) for i in sites}
    with (out / "final_labels.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["site_id", "word", "mark_index", "count", "label_A", "label_B", "final", "reason"])
        for i in sorted(sites):
            w.writerow([i, sites[i]["word"], sites[i]["mark_index"], counts[i], A[i]["label"], B[i]["label"],
                        final[i], J[i]["reason"] if i in J else "agreed"])
    exc = [i for i in sorted(sites) if final[i] != "OG"]
    with (out / "belebele_tutuq_exceptions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["word", "mark_index", "final", "count", "label_A", "label_B", "reason"])
        for i in exc:
            w.writerow([sites[i]["word"], sites[i]["mark_index"], final[i], counts[i], A[i]["label"],
                        B[i]["label"], J[i]["reason"] if i in J else "agreed"])
    print(f"final labels: {dict(Counter(final.values()))}; exceptions written: {len(exc)}")


if __name__ == "__main__":
    main()
