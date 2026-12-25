"""Publication figures (PDF + PNG) from the reanalysis results. Run after reanalyze.py.

    python analysis/figures.py

Fig. 1  Design and example tokenization of one sentence fragment in each condition
Fig. 2  Accuracy change vs C1 with 95% and 90% passage-cluster bootstrap CIs and the +/-2-point margin
Fig. 3  Answer-flip rate vs C1 (95% CI), harmful vs helpful flips, NF control as reference
Fig. 5  Tokenization change vs answer flips (condition level and question level)
Fig. 4  Distribution of absolute confidence shifts |p_gold(c) - p_gold(C1)|
"""
from __future__ import annotations

import csv
import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import common as K  # noqa: E402

FIG = K.ROOT / "manuscript" / "figures"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300, "figure.dpi": 100})
ORDER = ["C2", "C3", "C4", "C5", "C6", "C7", "NF"]
COL = {c: "#4C72B0" for c in K.APOS} | {"C7": "#C44E52", "NF": "#7F7F7F"}
SHORT = {"C2": "C2  ‘", "C3": "C3  '", "C4": "C4  `", "C5": "C5  ʼ", "C6": "C6  mixed", "C7": "C7  Ö/Ğ",
         "NF": "NF  double spaces"}


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def fig1(tok_audit):
    ex = tok_audit["word_examples_leading_space"]
    words = ["toʻgʻri", "koʻp", "togʻ"]
    conds = ["C1", "C2", "C3", "C4", "C5", "C7"]
    names = {"C1": "C1  ʻ U+02BB (official)", "C2": "C2  ‘ U+2018", "C3": "C3  ' U+0027", "C4": "C4  ` U+0060",
             "C5": "C5  ʼ U+02BC", "C7": "C7  Ö/Ğ (2026 alphabet)"}
    fig, ax = plt.subplots(figsize=(7.0, 2.9))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(-0.6, len(conds) + 0.2)
    ax.axis("off")
    x0 = {w: 3.0 + 2.45 * k for k, w in enumerate(words)}
    for k, w in enumerate(words):
        ax.text(x0[w], len(conds) - 0.05, f"“{w}”", fontsize=9, fontweight="bold", va="bottom")
    for r, c in enumerate(conds):
        y = len(conds) - 1 - r
        ax.text(0, y + 0.35, names[c], fontsize=8.5, va="center")
        for w in words:
            x = x0[w]
            for t in ex[w][c]:
                t = t.replace(" ", "␣")
                wdt = 0.13 * len(t) + 0.16
                ax.add_patch(plt.Rectangle((x, y + 0.12), wdt, 0.46, fc="#E8EEF7" if c != "C7" else "#F6E3E3",
                                           ec="#4C72B0" if c != "C7" else "#C44E52", lw=0.7))
                ax.text(x + wdt / 2, y + 0.35, t, ha="center", va="center", fontsize=8, family="DejaVu Sans Mono")
                x += wdt + 0.05
    ax.text(0, -0.5, "Each box is one Qwen2.5 token (␣ = leading space). C2–C5 keep the token count and boundaries of C1 "
                     "for these words but\nreplace the mark token by a different token id; C7 merges letter and mark "
                     "into one character and re-segments the word.", fontsize=7.5, va="center")
    save(fig, "fig1_tokenization_examples")


def fig2(re):
    e = re["effects"]
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    ax.axvspan(-2, 2, color="#EAEAEA", zorder=0, label="±2-point margin (pre-registered)")
    ax.axvline(0, color="k", lw=0.6)
    for k, c in enumerate(ORDER):
        y = len(ORDER) - 1 - k
        lo95, hi95 = [100 * v for v in e[c]["acc_diff_ci95"]]
        lo90, hi90 = [100 * v for v in e[c]["acc_diff_ci90"]]
        ax.plot([lo95, hi95], [y, y], color=COL[c], lw=1.0)
        ax.plot([lo90, hi90], [y, y], color=COL[c], lw=3.2, solid_capstyle="butt")
        ax.plot(100 * e[c]["acc_diff"], y, "o", color="white", mec=COL[c], ms=5, zorder=3)
    ax.set_yticks(range(len(ORDER)))
    ax.set_yticklabels([SHORT[c] for c in reversed(ORDER)])
    ax.set_xlabel("Accuracy minus C1 accuracy (percentage points)")
    ax.set_xlim(-3, 3.2)
    ax.plot([], [], color="k", lw=3.2, label="90% CI (equivalence test)")
    ax.plot([], [], color="k", lw=1.0, label="95% CI")
    ax.legend(loc="lower left", fontsize=7, frameon=False, bbox_to_anchor=(0, -0.32), ncol=3)
    save(fig, "fig2_accuracy_change")


def fig3(re):
    e = re["effects"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.8), gridspec_kw={"width_ratios": [1.15, 1]})
    nf = e["NF"]
    a.axvspan(100 * nf["flip_ci95"][0], 100 * nf["flip_ci95"][1], color="#EAEAEA", zorder=0)
    a.axvline(100 * nf["flip_rate"], color="#7F7F7F", lw=0.8, ls="--")
    for k, c in enumerate(ORDER):
        y = len(ORDER) - 1 - k
        lo, hi = [100 * v for v in e[c]["flip_ci95"]]
        a.plot([lo, hi], [y, y], color=COL[c], lw=1.6)
        a.plot(100 * e[c]["flip_rate"], y, "o", color=COL[c], ms=4.5)
    a.set_yticks(range(len(ORDER)))
    a.set_yticklabels([SHORT[c] for c in reversed(ORDER)])
    a.set_xlabel("Answers changed vs C1 (%)")
    a.set_title("(a) Flip rate; band = NF control 95% CI", fontsize=8.5, loc="left")
    for k, c in enumerate(ORDER):
        y = len(ORDER) - 1 - k
        b.barh(y, -e[c]["harmful"], color="#C44E52" if c == "C7" else "#DD8452", height=0.6)
        b.barh(y, e[c]["helpful"], color="#55A868", height=0.6)
        b.text(-e[c]["harmful"] - 1, y, str(e[c]["harmful"]), ha="right", va="center", fontsize=7)
        b.text(e[c]["helpful"] + 1, y, str(e[c]["helpful"]), ha="left", va="center", fontsize=7)
    b.axvline(0, color="k", lw=0.6)
    b.set_yticks(range(len(ORDER)))
    b.set_yticklabels([])
    b.set_xlim(-60, 60)
    b.set_xlabel("Questions: correct→wrong | wrong→correct")
    b.set_title("(b) Harmful vs helpful flips", fontsize=8.5, loc="left")
    fig.tight_layout()
    save(fig, "fig3_flip_rates")


def fig4(re, rows, raw):
    e = re["effects"]
    tk = {}
    for r in rows:
        tk.setdefault(r["condition"], []).append(r)
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.9))
    for c in ORDER:
        rs = tk[c]
        mb = np.mean([int(r["b_full"]) for r in rs])
        a.plot(mb, 100 * e[c]["flip_rate"], "o", color=COL[c], ms=5)
        off = {"C2": (6, -7), "C5": (7, 3), "C6": (6, -4), "C4": (5, 5)}.get(c, (5, 0))
        a.annotate(c, (mb, 100 * e[c]["flip_rate"]), xytext=off, textcoords="offset points", fontsize=7.5,
                   va="center")
    a.set_xlabel("Mean token-boundary change per question (b)")
    a.set_ylabel("Answers changed vs C1 (%)")
    a.set_title("(a) Condition level", fontsize=8.5, loc="left")
    a.set_ylim(0, 16)
    # question level, C2-C6 pooled: bins of b
    c1 = raw["C1"]
    recs = [(int(r["b_full"]), int(raw[r["condition"]][int(r["item_id"])]["pred"] != c1[int(r["item_id"])]["pred"]))
            for r in rows if r["condition"] in K.APOS]
    bins = [(0, 0, "0"), (1, 2, "1–2"), (3, 5, "3–5"), (6, 10, "6–10"), (11, 999, "≥11")]
    for k, (lo, hi, lab) in enumerate(bins):
        sel = [f for bb_, f in recs if lo <= bb_ <= hi]
        n, kf = len(sel), sum(sel)
        wl, wh = wilson(kf, n)
        b.plot([k, k], [100 * wl, 100 * wh], color="#4C72B0", lw=1.6)
        b.plot(k, 100 * kf / n, "o", color="#4C72B0", ms=4.5)
        b.text(k, 0.8, f"n={n}", ha="center", fontsize=6.5)
    b.set_xticks(range(len(bins)))
    b.set_xticklabels([x[2] for x in bins])
    b.set_xlabel("Boundary change b of the question (C2–C6 pooled)")
    b.set_ylabel("Flip rate (%), Wilson 95% CI")
    b.set_title("(b) Question level (descriptive)", fontsize=8.5, loc="left")
    b.set_ylim(0, 22)
    fig.tight_layout()
    save(fig, "fig5_tokenization_vs_flips")


def fig5(raw):
    c1 = raw["C1"]
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    for c in ORDER:
        v = np.sort([abs(raw[c][i]["p_gold"] - c1[i]["p_gold"]) for i in c1])
        surv = 1 - np.arange(1, len(v) + 1) / len(v)
        ax.step(v, surv, where="post", color=COL[c], lw=1.6 if c in ("C7", "NF") else 0.9,
                ls="--" if c == "NF" else "-", alpha=1 if c in ("C7", "NF") else 0.7,
                label={"C2": "C2–C6 (apostrophe variants)", "C7": "C7 Ö/Ğ", "NF": "NF double spaces"}.get(c))
    ax.set_xscale("log")
    ax.set_xlim(1e-4, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("|p_gold(condition) − p_gold(C1)|  (log scale)")
    ax.set_ylabel("Share of questions with a larger shift")
    ax.legend(frameon=False, fontsize=7.5)
    save(fig, "fig4_confidence_shift")


def main():
    re = json.loads((K.RESULTS / "reanalysis.json").read_text(encoding="utf-8"))
    tok = json.loads((K.RESULTS / "tokenization_audit.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(K.RESULTS / "tokenization_full.csv", encoding="utf-8")))
    raw = K.load_raw()
    fig1(tok)
    fig2(re)
    fig3(re)
    fig4(re, rows, raw)
    fig5(raw)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
