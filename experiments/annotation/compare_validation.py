"""Compare native-speaker validation labels with the machine labels (supplement S4). Run only once real labels exist.

    python compare_validation.py --a validation/validation_annotator_A.xlsx --b validation/validation_annotator_B.xlsx \
        [--adjudicated validation/adjudicated.xlsx] --out validation/

Inputs: the two filled sheets (column "label": OG, TUTUQ, NAME, SUFFIX_SEP, QUOTE, UNSURE) and optionally an adjudicated
sheet with the same layout whose "label" column holds the final label for every row where A and B differ or either
said UNSURE. Output: validation_report.json (agreement; machine-label error rate per stratum with Wilson 95% CIs; a
stratum-weighted estimate for all 1,695 site types; occurrence-weighted error) and, if any machine label is contradicted,
exceptions_after_validation.csv for a re-analysis. This script never edits the original machine labels.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = {"OG", "TUTUQ", "NAME", "SUFFIX_SEP", "QUOTE", "UNSURE"}


def read(path):
    from openpyxl import load_workbook

    ws = load_workbook(path, read_only=True)["labels"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    out = {}
    for r in rows[1:]:
        if not r or r[0] is None:
            continue
        d = dict(zip(head, r))
        lab = str(d.get("label") or "").strip().upper()
        out[d["site_id"]] = lab
    return out


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def kappa(a, b):
    keys = sorted(set(a) & set(b))
    n = len(keys)
    po = sum(a[k] == b[k] for k in keys) / n
    ca, cb = Counter(a[k] for k in keys), Counter(b[k] for k in keys)
    pe = sum(ca[l] * cb[l] for l in set(ca) | set(cb)) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--adjudicated")
    ap.add_argument("--key", default=str(HERE / "validation" / "validation_key.csv"))
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    key = {r["site_id"]: r for r in csv.DictReader(open(a_.key, encoding="utf-8"))}
    A, B = read(a_.a), read(a_.b)
    bad = {k: v for k, v in {**A, **B}.items() if v not in LABELS}
    missing = [k for k in key if k not in A or k not in B]
    if bad or missing:
        raise SystemExit(f"invalid labels {list(bad.items())[:5]} or unlabelled rows {missing[:5]}")
    adj = read(a_.adjudicated) if a_.adjudicated else {}
    final, unresolved = {}, []
    for k in key:
        if A[k] == B[k] and A[k] != "UNSURE":
            final[k] = A[k]
        elif adj.get(k) in LABELS - {"UNSURE"}:
            final[k] = adj[k]
        else:
            unresolved.append(k)
    raw, kap = kappa(A, B)
    rep = {"n_rows": len(key), "raw_agreement": raw, "cohen_kappa": kap,
           "label_counts_A": Counter(A.values()), "label_counts_B": Counter(B.values()),
           "unresolved_rows": unresolved}
    if unresolved:
        rep["note"] = "adjudicate every unresolved row before error rates are computed"
    else:
        strata = {}
        for s in ("targeted", "random"):
            rows = [k for k in key if key[k]["stratum"] == s]
            err = [k for k in rows if (final[k] == "OG") != (key[k]["machine_label"] == "OG")]
            occ = sum(int(key[k]["count"]) for k in rows)
            occ_err = sum(int(key[k]["count"]) for k in err)
            strata[s] = {"n": len(rows), "errors": len(err), "error_rate": len(err) / len(rows),
                         "wilson95": wilson(len(err), len(rows)), "stratum_size": int(key[rows[0]]["stratum_size"]),
                         "occurrences": occ, "occurrence_errors": occ_err, "error_site_ids": err}
        tot = sum(v["stratum_size"] for v in strata.values())
        rep["strata"] = strata
        rep["weighted_type_error_rate"] = sum(v["error_rate"] * v["stratum_size"] for v in strata.values()) / tot
        changed = [k for k in key if (final[k] == "OG") != (key[k]["machine_label"] == "OG")]
        rep["machine_labels_contradicted"] = changed
        if changed:
            with open(Path(a_.out) / "exceptions_after_validation.csv", "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["site_id", "machine_label", "validated_label"])
                for k in changed:
                    w.writerow([k, key[k]["machine_label"], final[k]])
    Path(a_.out, "validation_report.json").write_text(json.dumps(rep, indent=1, default=dict), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in rep if k not in ("strata",)}, indent=1, default=dict)[:2000])


if __name__ == "__main__":
    main()
