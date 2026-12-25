"""Pilot metrics and the pre-specified GO/NO-GO decision (protocol v1.0 §10).

    python analyze.py --data test.parquet --runs outputs/ --out outputs/pilot_summary.json

Definitions used (see README.md in this folder for the reasoning):
  flip_rate(c)  = share of the pilot items whose predicted letter under condition c differs
                  from the prediction under C1 (same model, same items).
  delta(c)      = flip_rate(c) - flip_rate(NF), in percentage points.
  MACS(c)       = mean over items of |p_gold(c) - p_gold(C1)|, where p_gold is the probability
                  the model gives the correct letter (softmax over A-D).
  Effect criterion (main framing): for at least one non-exploratory model and at least one
  primary pilot condition c in {C2, C3, C6}: delta(c) >= 3 points OR MACS(c) >= 2 * MACS(NF).
  Primary analysis for everything that involves NF uses the NF-complete items only (NF placed all
  k double spaces); the secondary analysis uses all items. The decision uses the primary analysis.
  V1 (amended 13 Dec 2026): balanced accuracy on C1 = mean of the four per-gold-letter recalls.
  N: single form C1-C5 with the highest mean p_gold on the pilot items, ties to the earlier form.
  The pilot reports no N-vs-C6 comparison: H2 is tested only on the 454 held-out items.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import Counter
from pathlib import Path

import pipeline as P
import uzorth as U

PRIMARY_PILOT = ["C2", "C3", "C6"]
SECONDARY_PILOT = ["C7"]
FULL_RUN_PASSES = 700 * 10   # protocol T4: 700 items x 10 conditions
T4_LIMIT_HOURS = 3.0
T2_PROB_TOL = 1e-3           # "identical outputs": same letter everywhere, probs within this


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value from discordant counts b, c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def boot_ci(xs, reps=10000, seed=P.SEED):
    rng = random.Random(seed)
    n = len(xs)
    means = sorted(sum(xs[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def balanced_accuracy(pairs):
    """pairs: list of (gold, pred). Mean recall over the gold letters present."""
    rec = []
    for L in P.LETTERS:
        g = [p for gd, p in pairs if gd == L]
        if g:
            rec.append(sum(p == L for p in g) / len(g))
    return sum(rec) / len(rec)


def stratified_boot_ba(pairs, reps=10000, seed=P.SEED):
    """95% CI for balanced accuracy, resampling items within each gold letter (class counts fixed)."""
    rng = random.Random(seed)
    groups = {L: [x for x in pairs if x[0] == L] for L in P.LETTERS}
    vals = []
    for _ in range(reps):
        sample = [g[rng.randrange(len(g))] for g in groups.values() if g for _ in range(len(g))]
        vals.append(balanced_accuracy(sample))
    vals.sort()
    return [vals[int(0.025 * reps)], vals[int(0.975 * reps) - 1]]


def _ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = _ranks(x), _ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None


def cluster_boot_spearman(recs, xkey, ykey, reps=2000, seed=P.SEED):
    """Spearman rho over (item, condition) records, 95% CI by resampling items (all of an item's
    conditions together, because they share the item)."""
    by_item = {}
    for r in recs:
        by_item.setdefault(r["item_id"], []).append(r)
    keys = sorted(by_item)
    rho = spearman([r[xkey] for r in recs], [r[ykey] for r in recs])
    rng = random.Random(seed)
    vals = []
    for _ in range(reps):
        smp = [r for _ in keys for r in by_item[keys[rng.randrange(len(keys))]]]
        v = spearman([r[xkey] for r in smp], [r[ykey] for r in smp])
        if v is not None:
            vals.append(v)
    vals.sort()
    ci = [vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]] if vals else [None, None]
    return {"rho": rho, "ci95": ci, "n_records": len(recs), "n_items": len(keys)}


def effects(by, ids, acc):
    """Flip and confidence-shift metrics vs C1 on the item set ids, with deltas vs NF."""
    c1 = by["C1"]
    eff = {}
    for cond in [c for c in by if c not in ("C1", "C1_repeat")]:
        d = by[cond]
        flips = [i for i in ids if d[i]["pred"] != c1[i]["pred"]]
        b = sum(1 for i in ids if c1[i]["correct"] and not d[i]["correct"])
        c = sum(1 for i in ids if not c1[i]["correct"] and d[i]["correct"])
        eff[cond] = {
            "n_items": len(ids),
            "flip_rate": len(flips) / len(ids),
            "harmful": sum(1 for i in flips if c1[i]["correct"] and not d[i]["correct"]),
            "helpful": sum(1 for i in flips if not c1[i]["correct"] and d[i]["correct"]),
            "MACS": sum(abs(d[i]["p_gold"] - c1[i]["p_gold"]) for i in ids) / len(ids),
            "mean_signed_shift": sum(d[i]["p_gold"] - c1[i]["p_gold"] for i in ids) / len(ids),
            "acc_diff_vs_C1": (sum(d[i]["correct"] for i in ids) - sum(c1[i]["correct"] for i in ids)) / len(ids),
            "mcnemar_p_vs_C1": mcnemar_exact(b, c),
            "mean_extra_tokens_vs_C1": sum(d[i]["n_item_tokens"] - c1[i]["n_item_tokens"] for i in ids) / len(ids),
        }
    nf = eff.get("NF")
    for cond, e in eff.items():
        if nf and cond != "NF":
            e["delta_vs_NF_points"] = 100 * (e["flip_rate"] - nf["flip_rate"])
            e["MACS_ratio_vs_NF"] = (e["MACS"] / nf["MACS"]) if nf["MACS"] > 0 else None
            e["meets_effect_criterion"] = (e["delta_vs_NF_points"] >= 3.0) or (e["MACS"] >= 2 * nf["MACS"])
    return eff


def analyze_model(rows, log):
    by = {}
    for r in rows:
        by.setdefault(r["condition"], {})[r["item_id"]] = r
    ids = sorted(by["C1"])
    c1 = by["C1"]
    res = {"model": log["model"], "revision": log["revision"], "n_items": len(ids)}

    # T2 determinism
    rep = by.get("C1_repeat", {})
    same_letter = all(rep[i]["pred"] == c1[i]["pred"] for i in ids) if rep else False
    max_diff = max(abs(rep[i]["probs"][L] - c1[i]["probs"][L]) for i in ids for L in P.LETTERS) if rep else None
    res["T2_same_letters"] = same_letter
    res["T2_max_prob_diff"] = max_diff
    res["T2_pass"] = bool(same_letter and max_diff is not None and max_diff <= T2_PROB_TOL)

    # T4 runtime projection (median seconds per forward pass)
    secs = sorted(r["seconds"] for r in rows)
    med = secs[len(secs) // 2]
    res["T4_median_seconds_per_pass"] = med
    res["T4_projected_hours_full_tumlu"] = med * FULL_RUN_PASSES / 3600
    res["T4_pass"] = res["T4_projected_hours_full_tumlu"] <= T4_LIMIT_HOURS

    # accuracy and validity
    acc = {}
    for cond, d in by.items():
        xs = [1.0 if d[i]["correct"] else 0.0 for i in ids]
        lo, hi = boot_ci(xs)
        acc[cond] = {"acc": sum(xs) / len(xs), "ci95": [lo, hi],
                     "mean_letter_mass": sum(d[i]["letter_mass"] for i in ids) / len(ids),
                     "top_token_is_letter": sum(d[i]["top_token"].strip() in P.LETTERS for i in ids) / len(ids),
                     "pred_distribution": Counter(d[i]["pred"] for i in ids)}
    res["accuracy"] = acc
    gold_counts = Counter(c1[i]["gold"] for i in ids)
    res["majority_baseline"] = max(gold_counts.values()) / len(ids)
    res["V1_acc_C1"] = acc["C1"]["acc"]
    pairs = [(c1[i]["gold"], c1[i]["pred"]) for i in ids]
    res["V1_class_counts"] = {L: gold_counts.get(L, 0) for L in P.LETTERS}
    res["V1_recall_by_gold"] = {
        L: {"correct": sum(1 for g, p in pairs if g == L and p == L), "n": gold_counts.get(L, 0),
            "recall": (sum(1 for g, p in pairs if g == L and p == L) / gold_counts[L]) if gold_counts.get(L) else None,
            "wilson95": wilson(sum(1 for g, p in pairs if g == L and p == L), gold_counts.get(L, 0))}
        for L in P.LETTERS}
    res["V1_confusion_gold_x_pred"] = {g: {p: sum(1 for a, b in pairs if a == g and b == p) for p in P.LETTERS}
                                       for g in P.LETTERS}
    res["V1_balanced_acc_C1"] = balanced_accuracy(pairs)
    res["V1_balanced_acc_ci95"] = stratified_boot_ba(pairs)
    res["V1_pass"] = res["V1_balanced_acc_C1"] >= 0.40
    res["exploratory_only"] = res["V1_balanced_acc_C1"] < 0.35

    # flips and confidence shifts vs C1. Primary: NF-complete items; secondary: all items.
    nf_rows = by.get("NF", {})
    incomplete = sorted(i for i in ids if i in nf_rows and len(nf_rows[i]["nf_boundaries"]) < nf_rows[i]["k"])
    complete = [i for i in ids if i not in incomplete]
    res["NF_incomplete_items"] = incomplete
    res["effects_primary_NF_complete"] = effects(by, complete, acc)
    res["effects_secondary_all_items"] = effects(by, ids, acc)
    res["effect_met_primary"] = [c for c in PRIMARY_PILOT
                                 if res["effects_primary_NF_complete"].get(c, {}).get("meets_effect_criterion")]
    res["effect_met_secondary_all_items"] = [c for c in PRIMARY_PILOT
                                             if res["effects_secondary_all_items"].get(c, {}).get("meets_effect_criterion")]

    # N: chosen on these pilot items only; not evaluated here (H2 uses the 454 held-out items).
    singles = [c for c in ["C1", "C2", "C3", "C4", "C5"] if c in by]
    mean_pg = {c: sum(by[c][i]["p_gold"] for i in ids) / len(ids) for c in singles}
    res["N_selection_mean_p_gold"] = mean_pg
    res["N_best_form"] = max(singles, key=lambda c: (mean_pg[c], -singles.index(c)))

    # Tokenization change vs answer change: association only, descriptive in the pilot.
    recs = []
    for cond in ["C2", "C3", "C4", "C5", "C6"]:
        for i in ids:
            r = by.get(cond, {}).get(i)
            if r is None or "boundary_change" not in r:
                continue
            recs.append({"item_id": i, "flip": int(r["pred"] != c1[i]["pred"]),
                         "abs_shift": abs(r["p_gold"] - c1[i]["p_gold"]),
                         "abs_dn": abs(r["dn"]), "boundary_change": r["boundary_change"],
                         "id_change": r["id_change"]})
    if recs:
        res["tokenization_association"] = {
            f"{x}_vs_{y}": cluster_boot_spearman(recs, x, y)
            for x in ("abs_dn", "boundary_change", "id_change") for y in ("flip", "abs_shift")}
        res["tokenization_variance"] = {x: len({r[x] for r in recs}) for x in ("abs_dn", "boundary_change", "id_change")}
    res["nf_shortfalls"] = log.get("nf_shortfalls", [])
    return res


def t1_check(data_path, item_ids):
    """T1: round trip byte-identical (and no change outside sites) for every pilot item."""
    items = {it["item_id"]: it for it in P.load_items(data_path)}
    bad = []
    for i in item_ids:
        it = items[i]
        sites = U.find_sites(it["fields"])
        c1, _ = P.build_condition(it, "C1")
        for cond in ["C2", "C3", "C4", "C5", "C6", "C7"]:
            f, _ = P.build_condition(it, cond)
            if [U.round_trip(x) for x in f] != c1 or U.diff_only_at_sites(it["fields"], f, sites, 1 if cond == "C7" else 2):
                bad.append((i, cond))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    models = []
    for raw in sorted(Path(a.runs).glob("raw_*.jsonl")):
        tag = raw.stem[4:]
        rows = [json.loads(l) for l in raw.open(encoding="utf-8")]
        log = json.loads((Path(a.runs) / f"log_{tag}.json").read_text(encoding="utf-8"))
        models.append(analyze_model(rows, log))
    assert models, "no raw_*.jsonl files found"

    item_ids = json.loads(next(Path(a.runs).glob("log_*.json")).read_text(encoding="utf-8"))["item_ids"]
    t1_bad = t1_check(a.data, item_ids)
    t3_pass = True  # load_items() asserts 4 options and a parseable gold letter for every item

    tech_fail = [f"T1 ({len(t1_bad)} failures)"] if t1_bad else []
    for m in models:
        if not m["T2_pass"]:
            tech_fail.append(f"T2 {m['model']}")
        if not m["T4_pass"]:
            tech_fail.append(f"T4 {m['model']}")

    v1_any = any(m["V1_pass"] for m in models)
    effect_models = [m["model"] for m in models if not m["exploratory_only"] and m["effect_met_primary"]]
    if tech_fail:
        decision = "NO-GO (technical gate failed; one fix attempt allowed): " + ", ".join(tech_fail)
    elif not v1_any:
        decision = "NO-GO (V1: no model reached 40% balanced accuracy on C1): redesign per protocol §10"
    elif effect_models:
        decision = "GO, main framing (effect criterion met by: " + ", ".join(effect_models) + ")"
    else:
        decision = "GO, null framing (gates pass; effect criterion not met)"
    secondary = [m["model"] for m in models if not m["exploratory_only"] and m["effect_met_secondary_all_items"]]

    summary = {"decision": decision, "effect_met_secondary_all_items_by": secondary, "T1_failures": t1_bad, "T3_pass": t3_pass, "models": models}
    Path(a.out).write_text(json.dumps(summary, ensure_ascii=False, indent=1, default=dict), encoding="utf-8")
    print(decision)
    for m in models:
        lo, hi = m["V1_balanced_acc_ci95"]
        print(f"\n{m['model']}: C1 balanced acc {m['V1_balanced_acc_C1']:.2f} [{lo:.2f}, {hi:.2f}], "
              f"plain acc {m['V1_acc_C1']:.2f} (majority baseline {m['majority_baseline']:.2f}); "
              f"class counts {m['V1_class_counts']}; T2 {m['T2_pass']}; "
              f"T4 {m['T4_projected_hours_full_tumlu']:.2f} h; N = {m['N_best_form']}")
        print(f"  primary analysis (NF-complete items; excluded: {m['NF_incomplete_items']}):")
        for c, e in m["effects_primary_NF_complete"].items():
            print(f"  {c}: flips {e['flip_rate']:.2f} (harmful {e['harmful']}, helpful {e['helpful']}), "
                  f"delta vs NF {e.get('delta_vs_NF_points', float('nan')):.1f} pts, MACS {e['MACS']:.4f}, "
                  f"acc diff {e['acc_diff_vs_C1']:+.2f}, extra tokens {e['mean_extra_tokens_vs_C1']:+.2f}")


if __name__ == "__main__":
    main()
