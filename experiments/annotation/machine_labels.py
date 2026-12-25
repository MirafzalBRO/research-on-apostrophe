"""Machine labels for the Belebele apostrophe sites (protocol §12.2). NOT native-speaker annotation.

    python machine_labels.py --wiki uz.parquet --sites sites.csv --out .

(a) Uzbek Wikipedia look-up: for each (word, mark position) the corpus counts of o/g + ʻ/‘ (oʻ/gʻ) and
    o/g + ʼ/’ (tutuq-style apostrophe); ASCII ' and ` are ignored because they are ambiguous.
(b) Sites the corpus does not contain, or that simple checks flag, were reviewed by Claude (an AI model);
    those decisions are listed in REVIEWED below with their reason.
Outputs machine_labels.csv (all sites) and belebele_exceptions_machine.csv (sites that are not oʻ/gʻ).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
from collections import defaultdict
from pathlib import Path

WIKI = "wikimedia/wikipedia 20231101.uz, commit b04c8d1ceb2f5cd4588862100d08de323dccfbaa"
WIKI_SHA256 = "363727064ab06ec69e2446690dff76052430f8d63816cc509cf97e5b743bac9a"
OG, TQ, ALL = "ʻ‘", "ʼ’", "'`ʻ‘ʼ’"
WORD = re.compile(r"[A-Za-z" + ALL + "]+")
SITE = re.compile(r"[oOgG][" + ALL + "]")

# Claude's review (AI, not a native speaker). Key: site_id -> (label, reason)
REVIEWED = {
    "S0674": ("NOT_OG", "apostrophe separating a suffix from a foreign name: Buffalo'dan (from Buffalo)"),
    "S1105": ("NOT_OG", "apostrophe separating a suffix from a foreign name: Radio'da (TogiNet Radio)"),
    "S0862": ("NOT_OG", "apostrophe inside an Irish surname: O'Flynn (o'Flinning)"),
    "S0923": ("NOT_OG", "apostrophe inside an Irish surname: O'Shaughnessy (O'Shannessi)"),
}


def lexicon(path):
    import pyarrow.parquet as pq

    h = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert h == WIKI_SHA256, f"unexpected Wikipedia file {h}"
    cnt = defaultdict(lambda: [0, 0])
    for b in pq.ParquetFile(path).iter_batches(columns=["text"], batch_size=2000):
        for t in b.column(0).to_pylist():
            for w in WORD.findall(t):
                if not SITE.search(w):
                    continue
                norm = re.sub("[" + ALL + "]", "'", w.lower())
                for m in SITE.finditer(w):
                    c = w[m.start() + 1]
                    if c in OG:
                        cnt[(norm, m.start() + 1)][0] += 1
                    elif c in TQ:
                        cnt[(norm, m.start() + 1)][1] += 1
    return cnt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wiki", required=True)
    ap.add_argument("--sites", default=str(Path(__file__).with_name("sites.csv")))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lex = lexicon(a.wiki)
    sites = list(csv.DictReader(open(a.sites, encoding="utf-8")))
    out = []
    for s in sites:
        norm = re.sub("[" + ALL + "]", "'", s["word"])
        og, tq = lex.get((norm, int(s["mark_index"])), (0, 0))
        if s["site_id"] in REVIEWED:
            label, method = REVIEWED[s["site_id"]][0], "claude-review: " + REVIEWED[s["site_id"]][1]
        elif og + tq == 0:
            label, method = "OG", "claude-review: not in corpus; inflected or misspelt form of an oʻ/gʻ word"
        elif og >= tq:
            label, method = "OG", "wikipedia"
        else:
            label, method = "NOT_OG", "wikipedia"
        out.append({**{k: s[k] for k in ("site_id", "word", "mark_index", "count")},
                    "wiki_og": og, "wiki_tutuq": tq, "machine_label": label, "method": method})
    cols = list(out[0])
    with (Path(a.out) / "machine_labels.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(out)
    exc = [r for r in out if r["machine_label"] != "OG"]
    with (Path(a.out) / "belebele_exceptions_machine.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(exc)
    by = defaultdict(int)
    for r in out:
        by[(r["machine_label"], r["method"].split(":")[0])] += 1
    print(dict(by), "exceptions:", [(r["word"], r["mark_index"]) for r in exc])


if __name__ == "__main__":
    main()
