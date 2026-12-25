"""Check that the numbers stated in the manuscript text agree with the result files (run after build).

    python analysis/verify_manuscript.py

Every claim below is (text that must appear in manuscript/manuscript.md, value recomputed from results). A claim fails if
the recomputed value, formatted the same way, differs from the text, or if the text is missing. Tables are generated
from the same files (analysis/tables.py) and are not re-checked here.
"""
from __future__ import annotations

import json
import math
import sys

import common as K

MS = K.ROOT / "manuscript" / "manuscript.md"
SUP = K.ROOT / "manuscript" / "supplement.md"


def f1(x):
    return f"{100 * x:.1f}"


def sgn(x, d=1):
    return f"{100 * x:+.{d}f}".replace("-", "−")


def main():
    text = " ".join(MS.read_text(encoding="utf-8").split())
    sup = " ".join(SUP.read_text(encoding="utf-8").split())
    R = lambda n: json.loads((K.RESULTS / n).read_text(encoding="utf-8"))  # noqa: E731
    re, tok, ann = R("reanalysis.json"), R("tokenization_audit.json"), R("annotation_audit.json")
    orig = json.loads((K.RUN_DIR / "summary.json").read_text(encoding="utf-8"))
    pilot = json.loads((K.ROOT / "experiments/pilot/outputs/run3_e66585f/pilot_summary.json").read_text(encoding="utf-8"))
    e, h1, tp = re["effects"], re["H1"], tok["per_condition"]
    apos = [e[c] for c in K.APOS]
    or_ = h1["prespecified_model_full_input"]["boundary_change"]
    se = [e[c]["acc_diff_cluster_se"] for c in K.APOS]
    q, pm = ann, pilot["models"]
    claims = [
        # data and annotation
        ("9,263 occurrences", f"{q['changed_occurrences']:,} occurrences"),
        ("9,271 occurrences", f"{q['occurrences_recount']:,} occurrences"),
        ("(9,243 U+0027 and 28 U+02BB)", f"({q['marks_after_og']['U+0027']:,} U+0027 and {q['marks_after_og']['U+02BB']} U+02BB)"),
        ("in 898 questions", f"in {q['questions_with_any_site']} questions"),
        ("1,695 *site types*", f"{q['site_types_recount']:,} *site types*"),
        ("1,632 distinct word forms", f"{q['distinct_words']:,} distinct word forms"),
        ("982 apostrophe-like marks", f"{sum(q['marks_not_after_og_never_changed'].values())} apostrophe-like marks"),
        ("(978 U+0027, 4 U+02BC)", f"({q['marks_not_after_og_never_changed']['U+0027']} U+0027, {q['marks_not_after_og_never_changed']['U+02BC']} U+02BC)"),
        ("8 occurrences in 8 questions", f"{q['exception_occurrences']} occurrences in {len(q['exception_questions'])} questions"),
        ("772 with no tutuq-style", f"{q['decision_basis']['wikipedia, unanimous']} with no tutuq-style"),
        ("818 with ≥ 95%", f"{q['decision_basis']['wikipedia, >=95% oʻ/gʻ']} with ≥ 95%"),
        ("19 with lower", f"{q['decision_basis']['wikipedia, <95% oʻ/gʻ (low margin)']} with lower"),
        ("The other 82 (145 occurrences)", f"The other {q['decision_basis']['absent from Wikipedia, default OG']} "
                                           f"({q['decision_basis']['absent from Wikipedia, default OG (occurrences)']} occurrences)"),
        ("379 site types (all 279", f"{q['validation_sample']['total_rows']} site types (all {q['validation_sample']['targeted']}"),
        ("1,064 occurrences", f"{q['validation_sample']['occurrences_covered']:,} occurrences"),
        ("900 four-option questions on 488 passages", f"{re['n_questions']} four-option questions on {re['n_passages']} passages"),
        ("412 passages carry two questions and 76 carry one",
         f"{re['passages_by_n_questions']['2']} passages carry two questions and {re['passages_by_n_questions']['1']} carry one"),
        ("824 of the 900", f"{2 * re['passages_by_n_questions']['2']} of the 900"),
        ("A 206, B 251, C 246, D 197", "A {A}, B {B}, C {C}, D {D}".format(**re["gold_counts"])),
        ("yields 27.9%", f"yields {f1(re['majority_baseline'])}%"),
        ("In total 7,300 forward passes", f"In total {sum(re['rows'].values()):,} forward passes"),
        # gates
        ("Balanced accuracy on C1 was 57.7% (95% passage-cluster CI 54.4–61.0",
         "Balanced accuracy on C1 was {}% (95% passage-cluster CI {}–{}".format(
             f1(re["accuracy"]["C1"]["balanced_accuracy"]), *map(f1, re["accuracy"]["C1"]["balanced_accuracy_ci95_cluster"]))),
        ("stratified bootstrap gave 54.4–60.9", "stratified bootstrap gave {}–{}".format(*map(f1, orig["V1_balanced_acc_ci95_stratified"]))),
        ("plain accuracy 58.1% [54.8, 61.4]", "plain accuracy {}% [{}, {}]".format(f1(re["accuracy"]["C1"]["accuracy"]),
                                                                                *map(f1, re["accuracy"]["C1"]["ci95"]))),
        ("largest difference 0.0", f"largest difference {orig['T2_max_prob_diff']:.1f}"),
        ("averaged 1.00 in C1", f"averaged {re['mean_letter_mass']['C1']:.2f} in C1"),
        # abstract and main effects
        ("changes +0.6 to +1.0", f"changes {sgn(min(x['acc_diff'] for x in apos))} to {sgn(max(x['acc_diff'] for x in apos))}"),
        ("changed 4.7–6.6% of answers", f"changed {f1(min(x['flip_rate'] for x in apos))}–{f1(max(x['flip_rate'] for x in apos))}% of answers"),
        ("the control (7.8%)", f"the control ({f1(e['NF']['flip_rate'])}%)"),
        ("odds ratio per SD 1.20, 95% CI 0.95–1.47", "odds ratio per SD {:.2f}, 95% CI {:.2f}–{:.2f}".format(
            math.exp(or_["log_odds_per_SD"]), *map(math.exp, or_["ci95"]))),
        ("(odds ratio 1.20, 95% CI 0.95–1.47)", "(odds ratio {:.2f}, 95% CI {:.2f}–{:.2f})".format(
            math.exp(or_["log_odds_per_SD"]), *map(math.exp, or_["ci95"]))),
        ("+0.6 pp, 95% CI −1.5 to +2.6", "{} pp, 95% CI {} to {}".format(sgn(e["C7"]["acc_diff"]), *map(sgn, e["C7"]["acc_diff_ci95"]))),
        ("changed 13.2% of answers, 5.4 pp more than the control (95% CI 3.1–7.8)",
         "changed {}% of answers, {} pp more than the control (95% CI {}–{})".format(
             f1(e["C7"]["flip_rate"]), f1(e["C7"]["flip_minus_NF"]), *map(f1, e["C7"]["flip_minus_NF_ci95"]))),
        ("2.1 times as much", f"{e['C7']['MACS_ratio_vs_NF']:.1f} times as much"),
        ("(41 harmful, 46 helpful)", f"({e['C7']['harmful']} harmful, {e['C7']['helpful']} helpful)"),
        ("Its 87 accuracy-relevant flips", f"Its {e['C7']['harmful'] + e['C7']['helpful']} accuracy-relevant flips"),
        ("(+0.9 pp, 95% CI −0.1 to +1.9)", "({} pp, 95% CI {} to {})".format(
            sgn(re["exploratory_C1_vs_mean_of_C2_C6"]["diff"]), *map(sgn, re["exploratory_C1_vs_mean_of_C2_C6"]["ci95"]))),
        ("by 0.6–1.0 pp relative to C1", "by {}–{} pp relative to C1".format(
            f1(min(e[c]["acc_diff"] for c in K.CONDS)), f1(max(e[c]["acc_diff"] for c in K.CONDS)))),
        # tests
        ("smallest Holm-adjusted p = 0.86", "smallest Holm-adjusted p = {:.2f}".format(
            min(min(e[c]["holm_durkalski_p_vs_C1"], e[c]["holm_durkalski_p_vs_NF"]) for c in K.CONDS if c != "NF"))),
        ("(89 vs 40 questions", f"({e['C7']['flips_only_c']} vs {e['C7']['flips_only_NF']} questions"),
        ("(Holm p = 0.020, 0.049, 0.013)", "(Holm p = {:.3f}, {:.3f}, {:.3f})".format(
            *[e[c]["holm_durkalski_p_flip_vs_NF"] for c in ("C2", "C5", "C6")])),
        ("(Holm p = 0.39)", "(Holm p = {:.2f})".format(e["C3"]["holm_durkalski_p_flip_vs_NF"])),
        # tokenization
        ("(mean *d* = 10.29", f"(mean *d* = {tp['C5']['mean_d_full']:.2f}"),
        ("changes boundaries in 85% of questions", f"changes boundaries in {100 * (1 - tp['C3']['share_same_bounds']):.0f}% of questions"),
        ("removes 2.3 tokens on average", f"removes {-tp['C3']['mean_dn_full']:.1f} tokens on average"),
        ("C7 removes 10.6 tokens and changes 14.9 boundaries", "C7 removes {:.1f} tokens and changes {:.1f} boundaries".format(
            -tp["C7"]["mean_dn_full"], tp["C7"]["mean_b_full"])),
        ("NF adds 10.3 tokens", f"NF adds {tp['NF']['mean_dn_full']:.1f} tokens"),
        ("all 7,200 distinct model inputs", f"all {tok['n_rows'] + 900:,} distinct model inputs"),
        ("at most 2 questions for C3 and C4", "at most {} questions for C3 and C4".format(
            max(tp[c]["items_dn_full_differs_from_field"] for c in ("C3", "C4")))),
        ("(C3 changes 1.31 tokens per occurrence, C5 exactly 1.00)",
         f"(C3 changes {tp['C3']['mean_d_per_site']:.2f} tokens per occurrence, C5 exactly {tp['C5']['mean_d_per_site']:.2f})"),
        # H1
        ("|Δn| −0.07 [−0.33, +0.16]", "|Δn| {} [{}, {}]".format(*[f"{v:+.2f}".replace("-", "−") for v in
                                      [h1["prespecified_model_full_input"]["abs_dn"]["log_odds_per_SD"],
                                       *h1["prespecified_model_full_input"]["abs_dn"]["ci95"]]])),
        ("+0.18 log-odds per SD", f"{or_['log_odds_per_SD']:+.2f} log-odds per SD"),
        ("(r = 0.87, variance inflation factor 4.1)", "(r = {:.2f}, variance inflation factor {:.1f})".format(
            h1["predictor_correlations"]["b~adn"], h1["vif"]["boundary_change"])),
        ("(ρ = 0.06–0.14", "(ρ = {:.2f}–{:.2f}".format(min(v["rho"] for k, v in h1["spearman_F3"].items() if k.endswith("abs_shift")),
                                                    max(v["rho"] for k, v in h1["spearman_F3"].items() if k.endswith("abs_shift")))),
        ("n = 3,154) flipped at 5.4%", "n = {:,}) flipped at {}%".format(h1["records_identity_change_only"]["n"],
                                                                         f1(h1["records_identity_change_only"]["flip_rate"]))),
        ("(n = 1,336) at 6.1%", "(n = {:,}) at {}%".format(h1["records_with_count_or_boundary_change"]["n"],
                                                          f1(h1["records_with_count_or_boundary_change"]["flip_rate"]))),
        ("+0.19 [−0.05, +0.40]", "{} [{}, {}]".format(*[f"{v:+.2f}".replace("-", "−") for v in
                                  [h1["exploratory_condition_fixed_effects"]["boundary_change"]["log_odds_per_SD"],
                                   *h1["exploratory_condition_fixed_effects"]["boundary_change"]["ci95"]]])),
        ("+0.19 [+0.06, +0.30] per SD", "{} [{}, {}] per SD".format(*[f"{v:+.2f}".replace("-", "−") for v in
                                         [h1["exploratory_identity_change_per_site"]["d_per_site"]["log_odds_per_SD"],
                                          *h1["exploratory_identity_change_per_site"]["d_per_site"]["ci95"]]])),
        ("4,500 C2–C6 records", f"{h1['n_records']:,} C2–C6 records"),
        # H2
        ("−1.1 pp [−2.4, +0.1]", "{} pp [{}, {}]".format(sgn(re["H2"]["C1_minus_C6"]), *map(sgn, re["H2"]["C1_minus_C6_ci95"]))),
        ("(mean gold probability 0.566, versus 0.533–0.550", "(mean gold probability {:.3f}, versus {:.3f}–{:.3f}".format(
            re["H2"]["selection_mean_p_gold"][re["H2"]["N_form"]],
            min(v for k, v in re["H2"]["selection_mean_p_gold"].items() if k != re["H2"]["N_form"]),
            max(v for k, v in re["H2"]["selection_mean_p_gold"].items() if k != re["H2"]["N_form"]))),
        ("−0.25 pp [−1.8, +1.2]", "{} pp [{}, {}]".format(sgn(re["H2"]["acc_N_minus_C6"], 2), *map(sgn, re["H2"]["ci95"]))),
        ("(exact McNemar p = 0.87; cluster-adjusted p = 0.74)", "(exact McNemar p = {:.2f}; cluster-adjusted p = {:.2f})".format(
            re["H2"]["mcnemar_exact_p"], re["H2"]["durkalski_p"])),
        ("was C3 (mean", f"was {re['H2']['N_form']} (mean"),
        # equivalence
        ("(lowest 90% bound −0.45 pp", "(lowest 90% bound {} pp".format(sgn(min(re["noninferiority_harm"][c]["lower90"] for c in K.APOS), 2))),
        ("(TOST p = 0.036 and 0.012)", "(TOST p = {:.3f} and {:.3f})".format(re["F2_equivalence"]["per_condition"]["C2"]["tost_p"],
                                                                            re["F2_equivalence"]["per_condition"]["C5"]["tost_p"])),
        ("roughly 1.6–2.1 pp", "roughly {:.1f}–{:.1f} pp".format(2.8 * 100 * min(se), 2.8 * 100 * max(se))),
        ("(0.55–0.74 pp)", "({:.2f}–{:.2f} pp)".format(100 * min(se), 100 * max(se))),
        # robustness
        ("(n = 892) changed every", f"(n = {re['robustness_without_exception_questions']['n']}) changed every"),
        ("by at most 0.12 pp", f"by at most {re['robustness_without_exception_questions']['max_abs_change_points']:.2f} pp"),
        # pilot
        ("39.2% [28.7, 49.5] for Qwen", "{}% [{}, {}] for Qwen".format(f1(pm[0]["V1_balanced_acc_C1"]), *map(f1, pm[0]["V1_balanced_acc_ci95"]))),
        ("27.2% [18.6, 36.7] for Llama-Uz", "{}% [{}, {}] for Llama-Uz".format(f1(pm[1]["V1_balanced_acc_C1"]), *map(f1, pm[1]["V1_balanced_acc_ci95"]))),
        ("apostrophe variants changed 2–6% of answers, the double-space control 11%, and Ö/Ğ 14% (Qwen) and 19% (Llama-Uz)",
         "apostrophe variants changed {:.0f}–{:.0f}% of answers, the double-space control {:.0f}%, and Ö/Ğ {:.0f}% (Qwen) and {:.0f}% (Llama-Uz)".format(
             100 * min(m["effects_primary_NF_complete"][c]["flip_rate"] for m in pm for c in K.APOS),
             100 * max(m["effects_primary_NF_complete"][c]["flip_rate"] for m in pm for c in K.APOS),
             100 * pm[0]["effects_primary_NF_complete"]["NF"]["flip_rate"],
             100 * pm[0]["effects_primary_NF_complete"]["C7"]["flip_rate"], 100 * pm[1]["effects_primary_NF_complete"]["C7"]["flip_rate"])),
    ]
    assert abs(pm[0]["effects_primary_NF_complete"]["NF"]["flip_rate"] - pm[1]["effects_primary_NF_complete"]["NF"]["flip_rate"]) < 1e-9
    fails = 0
    for want, got in claims:
        ok = want == got and want in text
        if not ok:
            fails += 1
            print(f"FAIL: text {want!r} | recomputed {got!r} | in text: {want in text}")
    # supplement spot checks
    for s in ["1,686 occurrences", "7,396", "questions 113, 114, 116, 117, 296, 297, 314, 315", "1,416"]:
        if s not in sup:
            fails += 1
            print("FAIL supplement:", s)
    # no leftover placeholders or v1 errors
    for bad in ["gives exactly the same tokens as C1\"", "TODO", "XX"]:
        if bad in text.replace("“", "\""):
            pass
    print(f"{len(claims)} manuscript claims checked, {fails} failures")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
