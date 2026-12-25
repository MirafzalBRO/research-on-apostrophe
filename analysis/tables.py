"""Manuscript tables (Markdown) generated from the result files. Run after reanalyze.py.

    python analysis/tables.py   -> manuscript/tables/*.md

The manuscript includes these files at build time (manuscript/build.py), so table numbers cannot drift from results.
"""
from __future__ import annotations

import json

import common as K

OUT = K.ROOT / "manuscript" / "tables"
NAME = {"C2": "C2 ‘", "C3": "C3 '", "C4": "C4 `", "C5": "C5 ʼ", "C6": "C6 mixed", "C7": "C7 Ö/Ğ", "NF": "NF double spaces"}


def pp(x, d=1):
    return f"{100 * x:+.{d}f}".replace("-", "−")


def pc(x, d=1):
    return f"{100 * x:.{d}f}"


def ci(v, d=1, sign=True):
    f = pp if sign else pc
    return f"[{f(v[0], d)}, {f(v[1], d)}]"


def p(x):
    if x < 0.001:
        return "< 0.001"
    return f"{x:.3f}" if x < 0.995 else "1.000"


def table(head, rows):
    out = "| " + " | ".join(head) + " |\n| " + " | ".join("---" for _ in head) + " |\n"
    return out + "".join("| " + " | ".join(str(c) for c in r) + " |\n" for r in rows)


def main():
    re = json.loads((K.RESULTS / "reanalysis.json").read_text(encoding="utf-8"))
    tok = json.loads((K.RESULTS / "tokenization_audit.json").read_text(encoding="utf-8"))
    orig = json.loads((K.RUN_DIR / "summary.json").read_text(encoding="utf-8"))
    e, acc = re["effects"], re["accuracy"]
    OUT.mkdir(parents=True, exist_ok=True)
    w = lambda n, s: (OUT / f"{n}.md").write_text(s, encoding="utf-8")  # noqa: E731

    tp = tok["per_condition"]
    w("tokenization", table(
        ["Condition", "Mean Δn", "Mean \\|Δn\\|", "Mean b", "Mean d", "Same count (%)", "Same boundaries (%)",
         "Identical ids (%)"],
        [[NAME[c], f"{tp[c]['mean_dn_full']:+.2f}".replace("-", "−"), f"{tp[c]['mean_abs_dn_full']:.2f}",
          f"{tp[c]['mean_b_full']:.2f}", f"{tp[c]['mean_d_full']:.2f}", pc(tp[c]["share_same_count"]),
          pc(tp[c]["share_same_bounds"]), pc(tp[c]["share_same_ids"])] for c in K.CONDS]))

    rows = [["C1 ʻ (baseline)", pc(acc["C1"]["accuracy"]), "–", "–", "–", "–", "–"]]
    for c in K.CONDS:
        x = e[c]
        rows.append([NAME[c], pc(acc[c]["accuracy"]), f"{pp(x['acc_diff'])} {ci(x['acc_diff_ci95'])}",
                     f"{pc(x['flip_rate'])} {ci(x['flip_ci95'], sign=False)}",
                     "–" if c == "NF" else f"{pp(x['flip_minus_NF'])} {ci(x['flip_minus_NF_ci95'])}",
                     f"{x['harmful']} / {x['helpful']}",
                     "1.00" if c == "NF" else f"{x['MACS_ratio_vs_NF']:.2f}"])
    w("effects", table(["Condition", "Accuracy (%)", "Δ accuracy vs C1 (pp) [95% CI]", "Flip rate (%) [95% CI]",
                        "Flip rate − NF (pp) [95% CI]", "Harmful / helpful", "MACS / MACS(NF)"], rows))

    rows = []
    for c in K.CONDS:
        x = e[c]
        rows.append([NAME[c], p(x["mcnemar_exact_p_vs_C1"]), p(x["durkalski_p_vs_C1"]), p(x["signflip_p_vs_C1"]),
                     p(x["holm_durkalski_p_vs_C1"]) if c != "NF" else "–",
                     "–" if c == "NF" else p(x["holm_durkalski_p_vs_NF"]),
                     "–" if c == "NF" else f"{x['flips_only_c']} / {x['flips_only_NF']}",
                     "–" if c == "NF" else p(x["holm_durkalski_p_flip_vs_NF"])])
    w("tests", table(["Condition", "Exact McNemar p (original)", "Cluster-adjusted p", "Sign-flip p",
                      "Holm p, accuracy vs C1 (F1)", "Holm p, accuracy vs NF (F1)",
                      "Flips only under c / only under NF", "Holm p, flip rate vs NF (F4)"], rows))

    eq, ni = re["F2_equivalence"]["per_condition"], re["noninferiority_harm"]
    rows = []
    for c in K.APOS + ["C7"]:
        x = e[c]
        if c in eq:
            dec = ("equivalent (unadjusted)" if eq[c]["equivalent_unadjusted"] else "not shown")
            rows.append([NAME[c], ci(x["acc_diff_ci90"], 2), p(eq[c]["tost_p"]), p(eq[c]["tost_p_holm"]), dec,
                         f"{pp(ni[c]['lower90'], 2)}", p(ni[c]["p_holm"])])
        else:
            rows.append([NAME[c] + " (exploratory)", ci(x["acc_diff_ci90"], 2), p(x["tost_p_normal"]), "–",
                         "not shown", f"{pp(ni[c]['lower90'], 2)}", p(ni[c]["p_one_sided"]) + " (unadj.)"])
    w("equivalence", table(["Condition", "Δ accuracy 90% CI (pp)", "TOST p", "TOST p, Holm (F2)",
                            "Equivalence within ±2 pp", "Lower 90% bound (pp)", "Non-inferiority p, Holm"], rows))

    h1 = re["H1"]
    names = [("boundary_change", "Boundary change b (per SD)"), ("abs_dn", "\\|Δn\\| (per SD)"),
             ("n_sites", "Number of oʻ/gʻ (per SD)")]
    o = orig["H1"]["logistic_flip"]
    okey = {"boundary_change": "boundary_change (per SD)", "abs_dn": "abs_dn (per SD)", "n_sites": "n_sites (per SD)"}
    f = lambda d: f"{d['log_odds_per_SD']:+.2f} [{d['ci95'][0]:+.2f}, {d['ci95'][1]:+.2f}]".replace("-", "−")  # noqa: E731
    rows = []
    for k, lab in names:
        g = h1["gee_exchangeable_full_input"][k]
        rows.append([lab, f({"log_odds_per_SD": o[okey[k]]["log_odds"], "ci95": o[okey[k]]["ci95"]}),
                     f(h1["prespecified_model_full_input"][k]),
                     f"{g['log_odds_per_SD']:+.2f} [{g['ci95_robust'][0]:+.2f}, {g['ci95_robust'][1]:+.2f}]".replace("-", "−")])
    w("h1_regression", table(["Predictor", "Original (field-level, Python RNG)", "Reanalysis (full input)",
                              "GEE, exchangeable (full input)"], rows))
    sp = h1["spearman_F3"]
    lab = {"b": "Boundary change b", "adn": "\\|Δn\\|", "d": "Token-id edit distance d"}
    rows = [[lab[x], f"{sp[x+'_vs_flip']['rho']:.3f} {ci(sp[x+'_vs_flip']['ci95'], sign=False).replace('[', '[').replace('%', '')}",
             p(sp[x + "_vs_flip"]["p_holm"]),
             f"{sp[x+'_vs_abs_shift']['rho']:.3f}", p(sp[x + "_vs_abs_shift"]["p_holm"])] for x in ("b", "adn", "d")]
    # print rho CI as plain numbers
    rows = [[lab[x], f"{sp[x+'_vs_flip']['rho']:.3f} [{sp[x+'_vs_flip']['ci95'][0]:.3f}, {sp[x+'_vs_flip']['ci95'][1]:.3f}]",
             p(sp[x + "_vs_flip"]["p_holm"]),
             f"{sp[x+'_vs_abs_shift']['rho']:.3f} [{sp[x+'_vs_abs_shift']['ci95'][0]:.3f}, {sp[x+'_vs_abs_shift']['ci95'][1]:.3f}]",
             p(sp[x + "_vs_abs_shift"]["p_holm"])] for x in ("b", "adn", "d")]
    w("h1_spearman", table(["Tokenization measure", "ρ with flip [95% CI]", "Holm p (F3)",
                            "ρ with absolute confidence shift [95% CI]", "Holm p (F3)"], [[r[0], r[1].replace("-", "−"), r[2], r[3].replace("-", "−"), r[4]] for r in rows]))

    # original vs revised record
    oe = orig["effects"]
    rows = []
    for c in K.CONDS:
        rows.append([NAME[c], f"{pp(oe[c]['acc_diff_vs_C1'])} {ci(oe[c]['acc_diff_vs_C1_ci95'])}",
                     f"{pp(e[c]['acc_diff'])} {ci(e[c]['acc_diff_ci95'])}",
                     p(oe[c].get("holm_p_vs_C1", float("nan"))) if c != "NF" else "–",
                     p(e[c]["holm_durkalski_p_vs_C1"]) if c != "NF" else "–"])
    w("original_vs_revised", table(["Condition", "Δ accuracy, original analysis", "Δ accuracy, reanalysis",
                                    "Holm p, original (exact McNemar)", "Holm p, reanalysis (cluster-adjusted)"], rows))
    print("tables written to", OUT)


if __name__ == "__main__":
    main()
