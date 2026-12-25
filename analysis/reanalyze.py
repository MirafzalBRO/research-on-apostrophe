"""Post-hoc statistical reanalysis of the Belebele main run (reanalysis R-B; docs/reanalysis_plan.md).

    python analysis/reanalyze.py            (needs results/tokenization_full.csv from tokenization_audit.py)

Reads the original raw outputs (experiments/belebele/outputs/run_d034ebb/) and never modifies them.
Writes results/reanalysis.json. The pre-registered analysis (analyze_belebele.py -> summary.json) is kept
unchanged; every quantity here is labelled as a reanalysis.

Why these methods (details in docs/reanalysis_plan.md):
- Paired, passage-aware tests. 412 of 488 passages carry two questions, so questions are not independent.
  The exact McNemar test assumes independent pairs. We use (i) the cluster-adjusted McNemar statistic of
  Durkalski et al. (2003), X2 = (sum_k (b_k - c_k))^2 / sum_k (b_k - c_k)^2, chi-square(1) under H0, and
  (ii) a passage-level sign-flip randomization test of T = sum_k (b_k - c_k) (100,000 draws), which is valid
  under exchangeability of the two conditions within passages and needs no large-sample approximation.
- Confidence intervals: passage-cluster percentile bootstrap, 10,000 resamples (numpy, seed 2027).
- Equivalence: two one-sided tests (TOST) at alpha = 0.05 for the accuracy difference with the margin of
  +/-2 percentage points that the protocol fixed in advance for the null-result plan (proposal §2). Equivalent
  iff the 90% cluster-bootstrap CI lies inside (-2, +2) points. TOST p from a cluster-robust normal approximation.
- Multiplicity: Holm within pre-defined families (F1: the 12 pre-registered condition tests; F2: the 5
  apostrophe equivalence tests; F3: the 6 exploratory Spearman correlations of H1). The global claim "all five
  apostrophe variants are equivalent" is an intersection-union test and needs no correction.
"""
from __future__ import annotations

import csv
import math
from collections import Counter

import numpy as np
from scipy import stats

import common as K

B = 10_000
B_REG = 2_000
B_PERM = 100_000
MARGIN = 0.02


def holm(p):
    order = sorted(p, key=p.get)
    m, run, out = len(order), 0.0, {}
    for k, name in enumerate(order):
        run = max(run, min(1.0, (m - k) * p[name]))
        out[name] = run
    return out


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


class Cluster:
    """Passage-cluster bootstrap on per-passage sums (ratio estimators)."""

    def __init__(self, ids, pid, reps=B, seed=K.SEED):
        self.ids = list(ids)
        self.pids = sorted({pid[i] for i in self.ids})
        self.col = {p: k for k, p in enumerate(self.pids)}
        self.idx = np.array([self.col[pid[i]] for i in self.ids])
        rng = np.random.default_rng(seed)
        G = len(self.pids)
        draws = rng.integers(0, G, size=(reps, G))
        self.W = np.zeros((reps, G), dtype=np.int32)
        for r in range(reps):
            self.W[r] = np.bincount(draws[r], minlength=G)
        self.n = np.bincount(self.idx, minlength=G).astype(float)

    def sums(self, x):
        return np.bincount(self.idx, weights=np.asarray(x, float), minlength=len(self.pids))

    def mean_reps(self, x):
        return (self.W @ self.sums(x)) / (self.W @ self.n)

    def ci(self, x, level=0.95):
        v = self.mean_reps(x)
        a = (1 - level) / 2
        return [float(np.quantile(v, a)), float(np.quantile(v, 1 - a))]

    def robust_se(self, x):
        """Cluster-robust (sandwich) SE of the mean of x (ratio estimator, G/(G-1) correction)."""
        s, n = self.sums(x), self.n
        mu = s.sum() / n.sum()
        G = len(n)
        return math.sqrt(G / (G - 1) * ((s - mu * n) ** 2).sum()) / n.sum()


def cluster_tests(d, idx, G, rng):
    """d: per-question (+1 = C1 right/cond wrong ... ) discordance in {-1, 0, 1}. Returns Durkalski and sign-flip p."""
    D = np.bincount(idx, weights=d, minlength=G)
    T, den = D.sum(), (D ** 2).sum()
    if den == 0:
        return {"durkalski_chi2": 0.0, "durkalski_p": 1.0, "signflip_p": 1.0}
    chi2 = T ** 2 / den
    nz = D[D != 0]
    signs = rng.choice(np.array([-1.0, 1.0]), size=(B_PERM, len(nz)))
    Tp = signs @ nz
    p_perm = (np.sum(np.abs(Tp) >= abs(T) - 1e-12) + 1) / (B_PERM + 1)
    return {"durkalski_chi2": float(chi2), "durkalski_p": float(stats.chi2.sf(chi2, 1)), "signflip_p": float(p_perm),
            "discordant_passages": int(len(nz))}


def logit_fit(X, y, iters=60):
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        H = X.T @ (X * (p * (1 - p))[:, None]) + 1e-8 * np.eye(X.shape[1])
        try:
            step = np.linalg.solve(H, X.T @ (y - p))
        except np.linalg.LinAlgError:
            return None
        beta += step
        if np.max(np.abs(step)) < 1e-9:
            break
    return beta if np.all(np.isfinite(beta)) else None


def standardise(X):
    X = X.copy()
    mu, sd = X[:, 1:].mean(0), X[:, 1:].std(0)
    sd[sd == 0] = 1
    X[:, 1:] = (X[:, 1:] - mu) / sd
    return X


def boot_logit(X, y, clus, names, seed=K.SEED, reps=B_REG):
    rng = np.random.default_rng(seed)
    groups = {}
    for r, c in enumerate(clus):
        groups.setdefault(c, []).append(r)
    gl = [np.array(v) for v in groups.values()]
    beta = logit_fit(standardise(X), y)
    bs = []
    for _ in range(reps):
        pick = np.concatenate([gl[k] for k in rng.integers(0, len(gl), len(gl))])
        b = logit_fit(standardise(X[pick]), y[pick])
        if b is not None:
            bs.append(b)
    bs = np.array(bs)
    return {n: {"log_odds_per_SD": float(beta[k]), "ci95": [float(np.percentile(bs[:, k], 2.5)),
                                                             float(np.percentile(bs[:, k], 97.5))]}
            for k, n in enumerate(names)} | {"bootstrap_reps_used": len(bs)}


def gee_logit(X, y, clus, names):
    import statsmodels.api as sm

    Xs = standardise(X)
    m = sm.GEE(y, Xs, groups=clus, family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable())
    f = m.fit()
    ci = f.conf_int()
    return {n: {"log_odds_per_SD": float(f.params[k]), "ci95_robust": [float(ci[k, 0]), float(ci[k, 1])],
                "p_robust": float(f.pvalues[k])} for k, n in enumerate(names)}


def main():
    items = K.bb.load_items(K.data_path())
    pid = {it["item_id"]: it["passage_id"] for it in items}
    exc_items = {it["item_id"] for it in items if it["n_exception_sites"]}
    by = K.load_raw()
    c1 = by["C1"]
    ids = sorted(c1)
    sel, ev = K.bb.split(items)
    boot = Cluster(ids, pid)
    G = len(boot.pids)
    rng = np.random.default_rng(K.SEED)
    res = {"n_questions": len(ids), "n_passages": G,
           "passages_by_n_questions": dict(Counter(Counter(pid[i] for i in ids).values())),
           "rows": {c: len(d) for c, d in by.items()}, "bootstrap_reps": B, "perm_draws": B_PERM}

    arr = lambda c, k: np.array([float(by[c][i][k]) for i in ids])  # noqa: E731
    corr = {c: arr(c, "correct") for c in ["C1"] + K.CONDS}
    pred = {c: [by[c][i]["pred"] for i in ids] for c in ["C1"] + K.CONDS}
    pg = {c: arr(c, "p_gold") for c in ["C1"] + K.CONDS}

    # ---- V1 and accuracy per condition
    gold = [c1[i]["gold"] for i in ids]
    def bal_acc(c, w=None):
        rec = []
        for L in "ABCD":
            m = np.array([g == L for g in gold], float)
            rec.append((m * corr[c]).sum() / m.sum())
        return float(np.mean(rec))
    # BA with passage-cluster bootstrap (the original used a bootstrap stratified by gold letter, ignoring passages)
    gm = {L: np.array([g == L for g in gold], float) for L in "ABCD"}
    def ba_reps(c):
        return np.mean([(boot.W @ boot.sums(gm[L] * corr[c])) / (boot.W @ boot.sums(gm[L])) for L in "ABCD"], axis=0)
    res["accuracy"] = {c: {"accuracy": float(corr[c].mean()), "ci95": boot.ci(corr[c]),
                           "balanced_accuracy": bal_acc(c),
                           "balanced_accuracy_ci95_cluster": [float(np.quantile(ba_reps(c), .025)),
                                                              float(np.quantile(ba_reps(c), .975))]}
                       for c in ["C1"] + K.CONDS}
    res["majority_baseline"] = max(Counter(gold).values()) / len(gold)
    res["gold_counts"] = dict(Counter(gold))
    res["mean_letter_mass"] = {c: float(arr(c, "letter_mass").mean()) for c in ["C1"] + K.CONDS}

    # ---- paired effects and tests
    eff, p_f1 = {}, {}
    for c in K.CONDS:
        diff = corr[c] - corr["C1"]
        flip = np.array([a != b for a, b in zip(pred[c], pred["C1"])], float)
        harm = int(((corr["C1"] == 1) & (corr[c] == 0)).sum())
        help_ = int(((corr["C1"] == 0) & (corr[c] == 1)).sum())
        ct = cluster_tests(-diff, boot.idx, G, rng)  # +1 = harmful
        ci90 = boot.ci(diff, 0.90)
        se = boot.robust_se(diff)
        m = float(diff.mean())
        tost_p = max(stats.norm.sf((m + MARGIN) / se), stats.norm.cdf((m - MARGIN) / se))
        e = {"acc_diff": m, "acc_diff_ci95": boot.ci(diff), "acc_diff_ci90": ci90, "acc_diff_cluster_se": se,
             "flip_rate": float(flip.mean()), "flip_ci95": boot.ci(flip), "flips": int(flip.sum()),
             "harmful": harm, "helpful": help_, "flips_not_changing_correctness": int(flip.sum()) - harm - help_,
             "MACS": float(np.abs(pg[c] - pg["C1"]).mean()), "mean_signed_dp_gold": float((pg[c] - pg["C1"]).mean()),
             "mcnemar_exact_p_vs_C1": mcnemar_exact(harm, help_), **{k + "_vs_C1": v for k, v in ct.items()},
             "equivalence_margin_points": 100 * MARGIN, "tost_p_normal": float(tost_p),
             "equivalent_by_bootstrap_ci90": bool(ci90[0] > -MARGIN and ci90[1] < MARGIN),
             "equivalent_unadjusted": bool(ci90[0] > -MARGIN and ci90[1] < MARGIN and tost_p < 0.05),
             "smallest_margin_supported_points": 100 * max(abs(ci90[0]), abs(ci90[1]))}
        if c != "NF":
            nf_flip = np.array([a != b for a, b in zip(pred["NF"], pred["C1"])], float)
            dflip = flip - nf_flip
            e["flip_minus_NF"] = float(dflip.mean())
            e["flip_minus_NF_ci95"] = boot.ci(dflip)
            e["flip_minus_NF_upper95_one_sided"] = boot.ci(dflip, 0.90)[1]
            fl_test = cluster_tests(dflip, boot.idx, G, rng)  # +1 = flips under c but not under NF
            e.update({k + "_flip_vs_NF": v for k, v in fl_test.items()})
            e["flips_only_c"] = int(((flip == 1) & (nf_flip == 0)).sum())
            e["flips_only_NF"] = int(((flip == 0) & (nf_flip == 1)).sum())
            e["mcnemar_exact_p_flip_vs_NF"] = mcnemar_exact(e["flips_only_c"], e["flips_only_NF"])
            e["MACS_ratio_vs_NF"] = e["MACS"] / float(np.abs(pg["NF"] - pg["C1"]).mean())
            # accuracy vs NF: discordance between NF and c
            dnf = corr[c] - corr["NF"]
            b2 = int(((corr["NF"] == 1) & (corr[c] == 0)).sum())
            c2 = int(((corr["NF"] == 0) & (corr[c] == 1)).sum())
            ct2 = cluster_tests(-dnf, boot.idx, G, rng)
            e.update({"acc_diff_vs_NF": float(dnf.mean()), "acc_diff_vs_NF_ci95": boot.ci(dnf),
                      "mcnemar_exact_p_vs_NF": mcnemar_exact(b2, c2), **{k + "_vs_NF": v for k, v in ct2.items()}})
            p_f1[f"{c} vs NF"] = ct2["durkalski_p"]
        p_f1[f"{c} vs C1"] = ct["durkalski_p"]
        eff[c] = e
    # F1: same 12-test family as pre-registered (C2-C7 vs C1 and vs NF), now with cluster-adjusted p
    p_f1 = {k: v for k, v in p_f1.items() if not k.startswith("NF")}
    adj = holm(p_f1)
    adj_perm = holm({k: eff[k.split(" vs ")[0]]["signflip_p_vs_" + k.split(" vs ")[1]] for k in p_f1})
    adj_exact = holm({k: eff[k.split(" vs ")[0]]["mcnemar_exact_p_vs_" + k.split(" vs ")[1]] for k in p_f1})
    for k in p_f1:
        c, what = k.split(" vs ")
        eff[c][f"holm_durkalski_p_vs_{what}"] = adj[k]
        eff[c][f"holm_signflip_p_vs_{what}"] = adj_perm[k]
        eff[c][f"holm_exact_mcnemar_p_vs_{what}"] = adj_exact[k]
    # NF vs C1 is reported unadjusted (not in the pre-registered family)
    res["effects"] = eff
    res["F1_family"] = sorted(p_f1)
    res["F1_any_significant_after_holm"] = {"durkalski": any(v < .05 for v in adj.values()),
                                           "signflip": any(v < .05 for v in adj_perm.values()),
                                           "exact_mcnemar": any(v < .05 for v in adj_exact.values())}
    # F4 (not pre-registered as a test; the protocol compared flip rates with NF descriptively):
    # flip rate of each condition vs the NF control, passage-aware, Holm over 6
    f4 = holm({c: eff[c]["durkalski_p_flip_vs_NF"] for c in K.APOS + ["C7"]})
    for c, v in f4.items():
        eff[c]["holm_durkalski_p_flip_vs_NF"] = v
    # one-sided non-inferiority (harm) with the same pre-registered 2-point margin: lower 90% bound > -2 points
    res["noninferiority_harm"] = {c: {"lower90": eff[c]["acc_diff_ci90"][0],
                                      "p_one_sided": float(stats.norm.sf((eff[c]["acc_diff"] + MARGIN) / eff[c]["acc_diff_cluster_se"])),
                                      "noninferior": bool(eff[c]["acc_diff_ci90"][0] > -MARGIN)} for c in K.APOS + ["C7", "NF"]}
    nih = holm({c: res["noninferiority_harm"][c]["p_one_sided"] for c in K.APOS})
    for c, v in nih.items():
        res["noninferiority_harm"][c]["p_holm"] = v
    # F2 equivalence
    tost = {c: eff[c]["tost_p_normal"] for c in K.APOS}
    tadj = holm(tost)
    res["F2_equivalence"] = {
        "margin_points": 100 * MARGIN, "margin_source": "proposal §2 null-result plan (pre-registered, +/-2 points)",
        "per_condition": {c: {"ci90": eff[c]["acc_diff_ci90"], "equivalent_bootstrap": eff[c]["equivalent_by_bootstrap_ci90"],
                              "tost_p": tost[c], "tost_p_holm": tadj[c], "equivalent_unadjusted": eff[c]["equivalent_unadjusted"],
                              "equivalent_holm": bool(eff[c]["equivalent_by_bootstrap_ci90"] and tadj[c] < 0.05)} for c in K.APOS},
        "decision_rule": "equivalent iff 90% cluster-bootstrap CI inside (-2,+2) points AND cluster-robust TOST p < 0.05",
        "all_five_equivalent_IUT": all(eff[c]["equivalent_unadjusted"] for c in K.APOS),
        "C7_exploratory": {"ci90": eff["C7"]["acc_diff_ci90"], "equivalent": eff["C7"]["equivalent_by_bootstrap_ci90"],
                           "tost_p": eff["C7"]["tost_p_normal"]},
        "NF_exploratory": {"ci90": eff["NF"]["acc_diff_ci90"], "equivalent": eff["NF"]["equivalent_by_bootstrap_ci90"]},
    }
    # ---- C1 is the lowest-scoring condition: is that itself notable? (exploratory)
    others = np.mean([corr[c] for c in K.APOS], axis=0)
    d_o = others - corr["C1"]
    res["exploratory_C1_vs_mean_of_C2_C6"] = {"diff": float(d_o.mean()), "ci95": boot.ci(d_o)}

    # ---- H1 with exact full-input tokenization measures
    tokrows = list(csv.DictReader(open(K.RESULTS / "tokenization_full.csv", encoding="utf-8")))
    tk = {(int(r["item_id"]), r["condition"]): r for r in tokrows}
    recs = []
    for c in K.APOS:
        for i in ids:
            t = tk[(i, c)]
            recs.append({"c": c, "pid": pid[i], "flip": int(by[c][i]["pred"] != c1[i]["pred"]),
                         "abs_shift": abs(by[c][i]["p_gold"] - c1[i]["p_gold"]),
                         "b_field": by[c][i]["boundary_change"], "adn_field": abs(by[c][i]["dn"]),
                         "b": int(t["b_full"]), "adn": abs(int(t["dn_full"])), "d": int(t["d_full"]),
                         "n_sites": by[c][i]["n_sites"]})
    y = np.array([r["flip"] for r in recs], float)
    clus = np.array([r["pid"] for r in recs])
    h1 = {"n_records": len(recs)}
    X_pre = np.array([[1, r["b"], r["adn"], r["n_sites"]] for r in recs], float)
    names = ["intercept", "boundary_change", "abs_dn", "n_sites"]
    h1["prespecified_model_full_input"] = boot_logit(X_pre, y, clus, names)
    X_field = np.array([[1, r["b_field"], r["adn_field"], r["n_sites"]] for r in recs], float)
    h1["prespecified_model_field_level_reproduced"] = boot_logit(X_field, y, clus, names)
    h1["gee_exchangeable_full_input"] = gee_logit(X_pre, y, clus, names)
    # collinearity
    Z = X_pre[:, 1:]
    R = np.corrcoef(Z.T)
    h1["predictor_correlations"] = {"b~adn": float(R[0, 1]), "b~n_sites": float(R[0, 2]), "adn~n_sites": float(R[1, 2])}
    h1["vif"] = {n: float(v) for n, v in zip(names[1:], np.diag(np.linalg.inv(R)))}
    # exploratory: within-condition association (condition fixed effects) and identity change
    dummies = [[1.0 * (r["c"] == c) for c in K.APOS[1:]] for r in recs]
    X_fe = np.array([[1, r["b"], r["adn"], r["n_sites"]] + d for r, d in zip(recs, dummies)], float)
    h1["exploratory_condition_fixed_effects"] = boot_logit(X_fe, y, clus, names + [f"cond_{c}" for c in K.APOS[1:]])
    X_d = np.array([[1, r["d"] / max(r["n_sites"], 1), r["n_sites"]] for r in recs], float)
    h1["exploratory_identity_change_per_site"] = boot_logit(X_d, y, clus, ["intercept", "d_per_site", "n_sites"])
    # Spearman (F3, exploratory), passage-cluster bootstrap
    rngs = np.random.default_rng(K.SEED)
    groups = {}
    for k, r in enumerate(recs):
        groups.setdefault(r["pid"], []).append(k)
    gl = [np.array(v) for v in groups.values()]
    sp, pvals = {}, {}
    cols = {k: np.array([r[k] for r in recs], float) for k in ("b", "adn", "d", "flip", "abs_shift")}
    picks = [np.concatenate([gl[k] for k in rngs.integers(0, len(gl), len(gl))]) for _ in range(B_REG)]
    for x in ("b", "adn", "d"):
        for yk in ("flip", "abs_shift"):
            rho = stats.spearmanr(cols[x], cols[yk]).statistic
            bs = np.array([stats.spearmanr(cols[x][p], cols[yk][p]).statistic for p in picks])
            bs = bs[np.isfinite(bs)]
            se = bs.std(ddof=1)
            pv = 2 * stats.norm.sf(abs(rho) / se)
            sp[f"{x}_vs_{yk}"] = {"rho": float(rho), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                                  "p_cluster_normal": float(pv)}
            pvals[f"{x}_vs_{yk}"] = pv
    for k, v in holm(pvals).items():
        sp[k]["p_holm"] = v
    h1["spearman_F3"] = sp
    # descriptive: flip rate by condition next to its mean tokenization change
    h1["by_condition"] = {c: {"flip_rate": float(np.mean([r["flip"] for r in recs if r["c"] == c])),
                              "mean_b": float(np.mean([r["b"] for r in recs if r["c"] == c])),
                              "mean_abs_dn": float(np.mean([r["adn"] for r in recs if r["c"] == c])),
                              "mean_d": float(np.mean([r["d"] for r in recs if r["c"] == c]))} for c in K.APOS}
    # flips among records with zero count and zero boundary change (identity change only)
    z = [r for r in recs if r["b"] == 0 and r["adn"] == 0 and r["n_sites"] > 0]
    h1["records_identity_change_only"] = {"n": len(z), "flip_rate": float(np.mean([r["flip"] for r in z]))}
    nz = [r for r in recs if r["b"] > 0 or r["adn"] > 0]
    h1["records_with_count_or_boundary_change"] = {"n": len(nz), "flip_rate": float(np.mean([r["flip"] for r in nz]))}
    res["H1"] = h1

    # ---- H2 and H3 re-check (pre-specified criteria, cluster-adjusted p added)
    evc = Cluster(ev, pid)
    singles = ["C1", "C2", "C3", "C4", "C5"]
    mpg = {c: float(np.mean([by[c][i]["p_gold"] for i in sel])) for c in singles}
    nform = max(singles, key=lambda c: (mpg[c], -singles.index(c)))
    cN = np.array([float(by[nform][i]["correct"]) for i in ev])
    c6 = np.array([float(by["C6"][i]["correct"]) for i in ev])
    cc1 = np.array([float(c1[i]["correct"]) for i in ev])
    ct = cluster_tests(c6 - cN, evc.idx, len(evc.pids), rng)
    res["H2"] = {"selection_n": len(sel), "evaluation_n": len(ev), "N_form": nform, "selection_mean_p_gold": mpg,
                 "acc_N_minus_C6": float((cN - c6).mean()), "ci95": evc.ci(cN - c6),
                 "C1_minus_C6": float((cc1 - c6).mean()), "C1_minus_C6_ci95": evc.ci(cc1 - c6),
                 "mcnemar_exact_p": mcnemar_exact(int(((cN == 1) & (c6 == 0)).sum()), int(((cN == 0) & (c6 == 1)).sum())),
                 **ct, "supported": False, "testable_as_intended": False}
    drops = {c: -(corr[c] - corr["C1"]) for c in K.APOS + ["C7"]}
    largest = max(K.APOS, key=lambda c: drops[c].mean())
    diffv = drops["C7"] - drops[largest]
    res["H3"] = {"drop_C7": float(drops["C7"].mean()), "largest_apostrophe_drop": float(drops[largest].mean()),
                 "largest_apostrophe_condition": largest, "diff": float(diffv.mean()),
                 "holm_durkalski_p_C7_vs_C1": eff["C7"]["holm_durkalski_p_vs_C1"], "supported": False}

    # ---- robustness to the machine labels (§12.7) and to the 2 questions without any site
    keep = [k for k, i in enumerate(ids) if i not in exc_items]
    full = {c: (float(corr[c].mean() - corr["C1"].mean()), eff[c]["flip_rate"]) for c in K.CONDS}
    sub = {c: (float(corr[c][keep].mean() - corr["C1"][keep].mean()),
               float(np.mean([pred[c][k] != pred["C1"][k] for k in keep]))) for c in K.CONDS}
    res["robustness_without_exception_questions"] = {
        "n": len(keep), "excluded_question_ids": sorted(exc_items),
        "per_condition": {c: {"acc_diff": sub[c][0], "flip_rate": sub[c][1],
                              "change_acc_diff_points": 100 * (sub[c][0] - full[c][0]),
                              "change_flip_points": 100 * (sub[c][1] - full[c][1])} for c in K.CONDS},
        "max_abs_change_points": max(max(abs(100 * (sub[c][0] - full[c][0])), abs(100 * (sub[c][1] - full[c][1])))
                                     for c in K.CONDS)}
    no_site = [it["item_id"] for it in items if not K.bb.U.find_sites(it["fields"])]
    res["questions_without_sites"] = {"ids": no_site,
                                      "identical_prediction_all_conditions_except_NF": all(
                                          by[c][i]["pred"] == c1[i]["pred"] and by[c][i]["probs"] == c1[i]["probs"]
                                          for i in no_site for c in K.APOS + ["C7"])}
    # NF completeness
    res["NF_complete_all"] = all(len(by["NF"][i]["nf_boundaries"]) >= by["NF"][i]["k"] for i in ids)
    K.write_json("reanalysis.json", res)

    # console summary
    print(f"BA C1 {res['accuracy']['C1']['balanced_accuracy']:.4f} cluster CI {res['accuracy']['C1']['balanced_accuracy_ci95_cluster']}")
    for c, e in eff.items():
        print(f"{c}: dacc {100*e['acc_diff']:+.2f} CI95 {[round(100*x,2) for x in e['acc_diff_ci95']]} CI90 "
              f"{[round(100*x,2) for x in e['acc_diff_ci90']]} | flip {100*e['flip_rate']:.2f} | "
              f"exact p {e['mcnemar_exact_p_vs_C1']:.3f} durk p {e['durkalski_p_vs_C1']:.3f} perm p {e['signflip_p_vs_C1']:.3f} "
              f"| equiv {e['equivalent_by_bootstrap_ci90']} TOST p {e['tost_p_normal']:.3f}"
              + (f" | dflipNF {100*e['flip_minus_NF']:+.2f} {[round(100*x,2) for x in e['flip_minus_NF_ci95']]} "
                 f"holm flip-vs-NF {e['holm_durkalski_p_flip_vs_NF']:.4g} ({e['flips_only_c']}/{e['flips_only_NF']})" if c != "NF" else ""))
    print("noninf:", {c: (round(100*v["lower90"], 2), round(v["p_one_sided"], 4)) for c, v in res["noninferiority_harm"].items()})
    print("CI90 hi exact:", {c: eff[c]["acc_diff_ci90"][1] for c in K.APOS})
    print("F1 any sig:", res["F1_any_significant_after_holm"], "F2:", res["F2_equivalence"]["all_five_equivalent_IUT"])
    print("H1 prespec full:", {k: (round(v['log_odds_per_SD'], 3), [round(x, 3) for x in v['ci95']]) for k, v in h1["prespecified_model_full_input"].items() if isinstance(v, dict)})
    print("H1 GEE:", {k: (round(v['log_odds_per_SD'], 3), round(v['p_robust'], 3)) for k, v in h1["gee_exchangeable_full_input"].items()})
    print("H1 FE:", {k: (round(v['log_odds_per_SD'], 3), [round(x, 3) for x in v['ci95']]) for k, v in h1["exploratory_condition_fixed_effects"].items() if isinstance(v, dict)})
    print("VIF", h1["vif"], h1["predictor_correlations"])
    print("Spearman:", {k: (round(v['rho'], 3), round(v['p_holm'], 4)) for k, v in sp.items()})
    print("identity-only:", h1["records_identity_change_only"], h1["records_with_count_or_boundary_change"])
    print("H2:", {k: res['H2'][k] for k in ('N_form', 'acc_N_minus_C6', 'ci95', 'durkalski_p', 'signflip_p')})
    print("robust:", res["robustness_without_exception_questions"]["max_abs_change_points"], res["questions_without_sites"])
    print("C1 vs others:", res["exploratory_C1_vs_mean_of_C2_C6"])


if __name__ == "__main__":
    main()
