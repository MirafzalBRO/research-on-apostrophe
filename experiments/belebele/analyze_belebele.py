"""Pre-specified analysis of the Belebele main run (protocol §12.6).

    python analyze_belebele.py --data uzn_Latn.jsonl --runs outputs/run --out outputs/run/summary.json

Confidence intervals: passage-cluster bootstrap (whole passages resampled with all their questions),
seed 2027. McNemar tests are exact and ignore clustering (as pre-specified); Holm within the model.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

import bb

sys.path.insert(0, str(bb.HERE.parent / "pilot"))
from analyze import balanced_accuracy, mcnemar_exact, spearman, stratified_boot_ba, wilson  # noqa: E402
from check import check_item  # noqa: E402,F401  (imported lazily below)

APOS = ["C2", "C3", "C4", "C5", "C6"]
SINGLE = ["C1", "C2", "C3", "C4", "C5"]
SEED = 2027
B_MAIN = 10000   # bootstrap resamples for estimates (protocol)
B_REG = 2000     # for regression coefficients (computational limit; stated in the output)
T2_TOL = 1e-3


class Clusters:
    """Passage-cluster bootstrap over a fixed list of item ids."""

    def __init__(self, ids, pid, reps, seed=SEED):
        self.ids = list(ids)
        groups = {}
        for i in self.ids:
            groups.setdefault(pid[i], []).append(i)
        self.groups = list(groups.values())
        rng = random.Random(seed)
        g = len(self.groups)
        self.samples = [[i for _ in range(g) for i in self.groups[rng.randrange(g)]] for _ in range(reps)]

    def ci(self, stat):
        vals = sorted(v for v in (stat(s) for s in self.samples) if v is not None and not math.isnan(v))
        if not vals:
            return [None, None]
        return [vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]]


def holm(pvals):
    """dict name -> p  =>  dict name -> Holm-adjusted p."""
    items = sorted(pvals.items(), key=lambda x: x[1])
    m, adj, run = len(items), {}, 0.0
    for k, (name, p) in enumerate(items):
        run = max(run, min(1.0, (m - k) * p))
        adj[name] = run
    return adj


def logit_fit(X, y, iters=50):
    """Logistic regression by Newton-Raphson (IRLS). Returns coefficients or None if it fails."""
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None]) + 1e-8 * np.eye(X.shape[1])
        g = X.T @ (y - p)
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return None
        beta = beta + step
        if np.max(np.abs(step)) < 1e-8:
            break
    return beta if np.all(np.isfinite(beta)) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-t1", action="store_true", help="validation only")
    a = ap.parse_args()

    items = bb.load_items(a.data)
    sel, ev = bb.split(items)
    pid = {it["item_id"]: it["passage_id"] for it in items}
    exc_items = {it["item_id"] for it in items if it["n_exception_sites"]}
    raw = next(Path(a.runs).glob("raw_*.jsonl"))
    log = json.loads(next(Path(a.runs).glob("log_*.json")).read_text(encoding="utf-8"))
    by = {}
    for l in raw.open(encoding="utf-8"):
        r = json.loads(l)
        by.setdefault(r["condition"], {})[r["item_id"]] = r
    ids = sorted(by["C1"])
    sel = [i for i in sel if i in by["C1"]]
    ev = [i for i in ev if i in by["C1"]]
    complete = all(len(by.get(c, {})) == len(ids) for c in bb.CONDITIONS if c != "C1_repeat")
    c1 = by["C1"]
    res = {"model": log["model"], "revision": log["revision"], "n_items": len(ids),
           "all_conditions_complete": complete, "rows_per_condition": {c: len(d) for c, d in by.items()}}

    # ---- gates
    if not a.skip_t1:
        bad = {it["item_id"]: check_item(it) for it in items if it["item_id"] in set(ids)}
        res["T1_problems"] = {k: v for k, v in bad.items() if v}
    rep = by.get("C1_repeat", {})
    rids = sorted(rep)
    res["T2_n"] = len(rids)
    res["T2_same_letters"] = all(rep[i]["pred"] == c1[i]["pred"] for i in rids) if rids else None
    res["T2_max_prob_diff"] = max(abs(rep[i]["probs"][L] - c1[i]["probs"][L]) for i in rids for L in "ABCD") if rids else None
    res["T2_pass"] = bool(rids and res["T2_same_letters"] and res["T2_max_prob_diff"] <= T2_TOL)
    res["T3_pass"] = True  # bb.load_items asserts a gold letter; 4 answer fields by construction

    pairs = [(c1[i]["gold"], c1[i]["pred"]) for i in ids]
    gold_counts = Counter(g for g, _ in pairs)
    res["V1_class_counts"] = dict(gold_counts)
    res["V1_balanced_acc_C1"] = balanced_accuracy(pairs)
    res["V1_balanced_acc_ci95_stratified"] = stratified_boot_ba(pairs)
    res["V1_recall_by_gold"] = {L: {"correct": sum(1 for g, p in pairs if g == L == p), "n": gold_counts[L],
                                    "wilson95": wilson(sum(1 for g, p in pairs if g == L == p), gold_counts[L])}
                                for L in "ABCD"}
    res["accuracy_C1"] = sum(c1[i]["correct"] for i in ids) / len(ids)
    res["majority_baseline"] = max(gold_counts.values()) / len(ids)
    ba = res["V1_balanced_acc_C1"]
    res["V1_band"] = "pass" if ba >= 0.40 else ("primary, not passing" if ba >= 0.35 else "exploratory")
    res["V1_pass"] = ba >= 0.40
    res["mean_letter_mass_C1"] = sum(c1[i]["letter_mass"] for i in ids) / len(ids)

    # ---- per-condition effects vs C1 and vs NF, cluster CIs
    boot = Clusters(ids, pid, B_MAIN)
    nf = by.get("NF", {})
    nf_complete = [i for i in ids if i in nf and len(nf[i]["nf_boundaries"]) >= nf[i]["k"]]
    res["NF_incomplete_items"] = sorted(set(ids) - set(nf_complete))
    conds = [c for c in ["C2", "C3", "C4", "C5", "C6", "C7", "NF"] if c in by]
    acc = {c: (lambda s, d=by[c]: sum(d[i]["correct"] for i in s) / len(s)) for c in ["C1"] + conds}
    flip = {c: (lambda s, d=by[c]: sum(d[i]["pred"] != c1[i]["pred"] for i in s) / len(s)) for c in conds}
    eff, pv = {}, {}
    for c in conds:
        d = by[c]
        b = sum(1 for i in ids if c1[i]["correct"] and not d[i]["correct"])
        cc = sum(1 for i in ids if not c1[i]["correct"] and d[i]["correct"])
        e = {
            "accuracy": acc[c](ids), "accuracy_ci95": boot.ci(acc[c]),
            "acc_diff_vs_C1": acc[c](ids) - acc["C1"](ids),
            "acc_diff_vs_C1_ci95": boot.ci(lambda s, c=c: acc[c](s) - acc["C1"](s)),
            "flip_rate": flip[c](ids), "flip_rate_ci95": boot.ci(flip[c]),
            "harmful": b, "helpful": cc,
            "MACS": sum(abs(d[i]["p_gold"] - c1[i]["p_gold"]) for i in ids) / len(ids),
            "mean_dn": sum(d[i]["dn"] for i in ids) / len(ids),
            "mean_boundary_change": sum(d[i]["boundary_change"] for i in ids) / len(ids),
            "mcnemar_p_vs_C1": mcnemar_exact(b, cc),
        }
        pv[f"{c} vs C1"] = e["mcnemar_p_vs_C1"]
        if c != "NF" and nf:
            s = nf_complete
            e["delta_flip_vs_NF_points"] = 100 * (flip[c](s) - flip["NF"](s))
            e["delta_flip_vs_NF_ci95_points"] = [None if x is None else 100 * x for x in
                                                 Clusters(s, pid, 2000).ci(lambda t, c=c: flip[c](t) - flip["NF"](t))]
            b2 = sum(1 for i in s if nf[i]["correct"] and not d[i]["correct"])
            c2 = sum(1 for i in s if not nf[i]["correct"] and d[i]["correct"])
            e["mcnemar_p_vs_NF"] = mcnemar_exact(b2, c2)
            pv[f"{c} vs NF"] = e["mcnemar_p_vs_NF"]
            e["MACS_ratio_vs_NF"] = (e["MACS"] / (sum(abs(nf[i]["p_gold"] - c1[i]["p_gold"]) for i in ids) / len(ids))
                                     if any(nf[i]["p_gold"] != c1[i]["p_gold"] for i in ids) else None)
        eff[c] = e
    adj = holm({k: v for k, v in pv.items() if not k.startswith("NF")})
    for k, p in adj.items():
        c, what = k.split(" vs ")
        eff[c][f"holm_p_vs_{what}"] = p
    res["effects"] = eff
    res["holm_family"] = sorted(adj)

    # ---- H1: association of tokenization change with answer change (C2-C6)
    recs = [{"item_id": i, "pid": pid[i], "flip": int(by[c][i]["pred"] != c1[i]["pred"]),
             "abs_shift": abs(by[c][i]["p_gold"] - c1[i]["p_gold"]), "b": by[c][i]["boundary_change"],
             "adn": abs(by[c][i]["dn"]), "d": by[c][i]["id_change"], "n_sites": by[c][i]["n_sites"]}
            for c in APOS if c in by for i in ids]
    h1 = {"n_records": len(recs), "distinct_values": {k: len({r[k] for r in recs}) for k in ("b", "adn", "d")}}
    if recs:
        rng = random.Random(SEED)
        groups = {}
        for r in recs:
            groups.setdefault(r["pid"], []).append(r)
        gl = list(groups.values())

        def design(rs):
            X = np.array([[1.0, r["b"], r["adn"], r["n_sites"]] for r in rs])
            mu, sd = X[:, 1:].mean(0), X[:, 1:].std(0)
            sd[sd == 0] = 1
            X[:, 1:] = (X[:, 1:] - mu) / sd
            return X, np.array([r["flip"] for r in rs], float)

        X, y = design(recs)
        beta = logit_fit(X, y)
        bs = []
        for _ in range(B_REG):
            smp = [r for _ in gl for r in gl[rng.randrange(len(gl))]]
            Xb, yb = design(smp)
            bb_ = logit_fit(Xb, yb)
            if bb_ is not None:
                bs.append(bb_)
        bs = np.array(bs)
        names = ["intercept", "boundary_change (per SD)", "abs_dn (per SD)", "n_sites (per SD)"]
        h1["logistic_flip"] = {n: {"log_odds": None if beta is None else float(beta[k]),
                                   "ci95": [float(np.percentile(bs[:, k], 2.5)), float(np.percentile(bs[:, k], 97.5))]
                                   if len(bs) else [None, None]}
                               for k, n in enumerate(names)}
        h1["bootstrap_reps_used"] = len(bs)

        def sp(x, yk):
            rho = spearman([r[x] for r in recs], [r[yk] for r in recs])
            r2 = random.Random(SEED)
            vals = []
            for _ in range(B_REG):
                smp = [r for _ in gl for r in gl[r2.randrange(len(gl))]]
                v = spearman([r[x] for r in smp], [r[yk] for r in smp])
                if v is not None:
                    vals.append(v)
            vals.sort()
            return {"rho": rho, "ci95": [vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]] if vals else None}

        h1["spearman"] = {f"{x}_vs_{yk}": sp(x, yk) for x in ("b", "adn", "d") for yk in ("flip", "abs_shift")}
    res["H1"] = h1

    # ---- H2: N chosen on selection, tested on evaluation
    singles = [c for c in SINGLE if c in by]
    mpg = {c: sum(by[c][i]["p_gold"] for i in sel) / len(sel) for c in singles}
    n_form = max(singles, key=lambda c: (mpg[c], -singles.index(c)))
    evb = Clusters(ev, pid, B_MAIN)
    h2 = {"selection_n": len(sel), "evaluation_n": len(ev), "selection_mean_p_gold": mpg, "N_form": n_form}
    if "C6" in by:
        N, C6 = by[n_form], by["C6"]
        b = sum(1 for i in ev if N[i]["correct"] and not C6[i]["correct"])  # N right, C6 wrong
        cc = sum(1 for i in ev if not N[i]["correct"] and C6[i]["correct"])
        accN = lambda s: sum(N[i]["correct"] for i in s) / len(s)  # noqa: E731
        accC6 = lambda s: sum(C6[i]["correct"] for i in s) / len(s)  # noqa: E731
        accC1 = lambda s: sum(c1[i]["correct"] for i in s) / len(s)  # noqa: E731
        h2.update({"acc_N": accN(ev), "acc_C6": accC6(ev), "acc_C1": accC1(ev),
                   "acc_diff_N_minus_C6": accN(ev) - accC6(ev),
                   "acc_diff_N_minus_C6_ci95": evb.ci(lambda s: accN(s) - accC6(s)),
                   "C6_loss_C1_minus_C6": accC1(ev) - accC6(ev),
                   "C6_loss_ci95": evb.ci(lambda s: accC1(s) - accC6(s)),
                   "mcnemar_p_N_vs_C6": mcnemar_exact(b, cc), "holm_m": 1})
        lo, hi = h2["C6_loss_ci95"]
        if lo is not None and (lo > 0 or hi < 0):
            h2["recovery_R"] = h2["acc_diff_N_minus_C6"] / h2["C6_loss_C1_minus_C6"]
        else:
            h2["recovery_R"] = None
            h2["recovery_note"] = "not reported: the C6 loss CI includes 0 (protocol §8)"
        h2["supported"] = bool(h2["recovery_R"] is not None and h2["recovery_R"] >= 0.5 and h2["mcnemar_p_N_vs_C6"] < 0.05)
    res["H2"] = h2

    # ---- H3: C7 vs the largest apostrophe drop
    if "C7" in by:
        drop = {c: (lambda s, c=c: acc["C1"](s) - acc[c](s)) for c in APOS + ["C7"] if c in by}

        def diff(s):
            return drop["C7"](s) - max(drop[c](s) for c in APOS if c in by)

        h3 = {"drop_C7": drop["C7"](ids), "largest_apostrophe_drop": max(drop[c](ids) for c in APOS if c in by),
              "diff": diff(ids), "diff_ci95": boot.ci(diff), "holm_p_C7_vs_C1": eff["C7"].get("holm_p_vs_C1")}
        h3["supported"] = bool(h3["drop_C7"] > 0 and (h3["holm_p_C7_vs_C1"] or 1) < 0.05 and
                               h3["diff_ci95"][0] is not None and h3["diff_ci95"][0] > 0)
        res["H3"] = h3

    # ---- null-result plan (§2) and robustness (§12.7)
    res["null_plan_check"] = {
        "all_apostrophe_acc_diffs_within_2_points": all(abs(eff[c]["acc_diff_vs_C1"]) <= 0.02 for c in APOS if c in eff),
        "no_apostrophe_flip_rate_above_NF": all(eff[c].get("delta_flip_vs_NF_points", 0) <= 0 for c in APOS if c in eff)}
    keep = [i for i in ids if i not in exc_items]
    res["robustness_without_exception_items"] = {
        "n": len(keep),
        **{c: {"acc_diff_vs_C1": acc[c](keep) - acc["C1"](keep), "flip_rate": flip[c](keep)} for c in conds}}
    res["V1_note"] = ("V1 failed: all results are descriptive only (§12.6)" if not res["V1_pass"] else "V1 passed")

    Path(a.out).write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("n_items", "all_conditions_complete", "T2_pass", "V1_balanced_acc_C1",
                                          "V1_band")}, default=float))
    for c, e in eff.items():
        print(f"{c}: acc {e['accuracy']:.3f} diff {e['acc_diff_vs_C1']:+.3f} {e['acc_diff_vs_C1_ci95']}, "
              f"flips {e['flip_rate']:.3f}, dNF {e.get('delta_flip_vs_NF_points', float('nan')):+.1f} pts, "
              f"holm p vs C1 {e.get('holm_p_vs_C1', float('nan')):.3f}")
    print("H2:", json.dumps({k: h2.get(k) for k in ("N_form", "acc_diff_N_minus_C6", "mcnemar_p_N_vs_C6", "supported")}))
    if "H3" in res:
        print("H3:", json.dumps(res["H3"]))


if __name__ == "__main__":
    main()
