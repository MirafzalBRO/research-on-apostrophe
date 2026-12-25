"""Orthographic conditions for the pilot (protocol v1.0, docs/proposal.md §4).

Only the mark after o/O/g/G (or the letter pair, for C7) is changed. Everything else
is left byte-for-byte as in the source. No Unicode normalisation is applied.
"""
from __future__ import annotations

import difflib
import random
import re
from dataclasses import dataclass

# Marks that the SOURCE dataset (TUMLU-mini) uses for oʻ/gʻ. Verified on the pinned
# revision: 2,310 x U+2018 and 51 x U+02BB after o/g; no other mark follows o/g there.
SOURCE_OG_MARKS = "‘ʻ"
# Marks that the source uses for the tutuq belgisi. They must never follow o/g in the
# source; load_items() asserts this.
SOURCE_TUTUQ_MARKS = "’ʼ'`"

APOSTROPHE_FORMS = {
    "C1": "ʻ",  # modifier letter turned comma (official)
    "C2": "‘",  # left single quotation mark
    "C3": "'",       # ASCII apostrophe
    "C4": "`",       # grave accent
    "C5": "ʼ",  # modifier letter apostrophe
}
C7_LETTERS = {"o": "ö", "O": "Ö", "g": "ğ", "G": "Ğ"}
SEED = 2027

_OG = re.compile("([oOgG])([" + re.escape(SOURCE_OG_MARKS) + "])")


@dataclass(frozen=True)
class Site:
    field: int   # index into the item's text fields (0 = question, 1..4 = options)
    pos: int     # index of the letter o/O/g/G in that field (source text)
    letter: str


def find_sites(fields: list[str]) -> list[Site]:
    """All oʻ/gʻ occurrences in the source fields."""
    return [Site(f, m.start(1), m.group(1)) for f, t in enumerate(fields) for m in _OG.finditer(t)]


def _apply(fields: list[str], sites: list[Site], repl) -> list[str]:
    """Replace letter+mark at each site with repl(site, index_in_item)."""
    out = list(fields)
    by_field: dict[int, list[tuple[int, Site]]] = {}
    for k, s in enumerate(sites):
        by_field.setdefault(s.field, []).append((k, s))
    for f, lst in by_field.items():
        t = out[f]
        for k, s in sorted(lst, key=lambda x: -x[1].pos):  # right to left keeps positions valid
            assert t[s.pos] == s.letter and t[s.pos + 1] in SOURCE_OG_MARKS, (f, s, t[s.pos:s.pos + 2])
            t = t[: s.pos] + repl(s, k) + t[s.pos + 2:]
        out[f] = t
    return out


def apostrophe(fields, sites, cond):
    mark = APOSTROPHE_FORMS[cond]
    return _apply(fields, sites, lambda s, k: s.letter + mark)


def mixed(fields, sites, item_id, seed=SEED):
    """C6: each occurrence gets one of C1-C5 at random. RNG seeded per item so the
    result does not depend on item order."""
    rng = random.Random(f"{seed}-C6-{item_id}")
    choice = [rng.choice(["C1", "C2", "C3", "C4", "C5"]) for _ in sites]
    return _apply(fields, sites, lambda s, k: s.letter + APOSTROPHE_FORMS[choice[k]]), choice


def new_alphabet_og(fields, sites):
    """C7: oʻ->ö, gʻ->ğ (precomposed, NFC code points). sh/ch untouched."""
    return _apply(fields, sites, lambda s, k: C7_LETTERS[s.letter])


def normalised(fields, sites, best_cond):
    """N: C6 text normalised to one form. Equals the apostrophe() output for best_cond."""
    return apostrophe(fields, sites, best_cond)


def noise_floor(c1_fields, k, item_id, seed=SEED):
    """NF: C1 text with k single spaces (word boundaries) doubled, chosen at random.
    Boundaries are single U+0020 characters with a non-space on both sides, pooled over
    the question and all options. Returns new fields and the chosen boundaries."""
    cands = [(f, i) for f, t in enumerate(c1_fields) for i, ch in enumerate(t)
             if ch == " " and 0 < i < len(t) - 1 and t[i - 1] != " " and t[i + 1] != " "]
    rng = random.Random(f"{seed}-NF-{item_id}")
    chosen = sorted(rng.sample(cands, min(k, len(cands))))
    out = list(c1_fields)
    for f, i in sorted(chosen, reverse=True):
        out[f] = out[f][:i] + " " + out[f][i:]
    return out, chosen


# ---------------------------------------------------------------- checks

def diff_only_at_sites(src_fields, new_fields, sites, new_len_per_site):
    """Independent check (difflib, not the conversion code): every difference between
    source and converted text lies inside an oʻ/gʻ site, and nothing else changed.
    Returns a list of problems (empty = OK)."""
    problems = []
    site_spans = {}
    for s in sites:
        site_spans.setdefault(s.field, []).append((s.pos, s.pos + 2))
    # adjacent sites (e.g. to‘g‘ri) can appear as one diff block: merge touching spans
    merged = {}
    for f, spans in site_spans.items():
        out = []
        for lo, hi in sorted(spans):
            if out and lo <= out[-1][1]:
                out[-1] = (out[-1][0], max(hi, out[-1][1]))
            else:
                out.append((lo, hi))
        merged[f] = out
    for f, (a, b) in enumerate(zip(src_fields, new_fields)):
        spans = merged.get(f, [])
        expected_delta = sum(new_len_per_site - 2 for _ in site_spans.get(f, []))
        if len(b) - len(a) != expected_delta:
            problems.append(f"field {f}: length change {len(b) - len(a)} != {expected_delta}")
        sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            if not any(lo <= i1 and i2 <= hi for lo, hi in spans):
                problems.append(f"field {f}: change outside sites at {i1}-{i2}: {a[i1:i2]!r}->{b[j1:j2]!r}")
    return problems


def round_trip(converted):
    """Generic inverse: replace every o/g followed by ANY apostrophe-like mark, and every
    ö/ğ, with the C1 form. Used to check that converted text maps back to C1 exactly."""
    t = re.sub("([oOgG])[ʻ‘'`ʼ]", lambda m: m.group(1) + "ʻ", converted)
    inv = {v: k for k, v in C7_LETTERS.items()}
    return re.sub("[öÖğĞ]", lambda m: inv[m.group(0)] + "ʻ", t)
