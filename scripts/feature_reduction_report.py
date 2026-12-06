"""Tables and figures of the feature-reduction study, from <out_dir>/ (fits.csv, shap_importance.csv, confusion_long.csv, unknown_routing.csv, curves_seed42.npz, rankings/).

    python scripts/feature_reduction_report.py [--out-dir results/experiments/feature_reduction_v1] [--smoke] [--include-extra]

Writes <out_dir>/report/*.csv, <out_dir>/RESULTS.md and <out_dir>/figures/*.png. Reads the preserved original tier study (results/metrics/xgboost/tier_study_xgboost_83f_runs.csv) only for the
reproducibility check and the comparison with the original experiment; it never writes outside <out_dir>.

Scope: the pilot scope (ranked tiers, ONE random subset and the worst-N subset per tier). Fits outside it (further random draws, the dst_port-only model, the mechanism probe) stay on disk and are
analysed only with --include-extra. Closed-set metrics (accuracy, macro F1, false positives, calibration, per-class errors) and open-set metrics (zero-day detection, zero-day AUROC, false-Unknown
alarms) are reported in separate tables and separate figures.

Conventions: the unit of replication is the SEED. Where an arm has several fits per seed (extra random draws) they are averaged within the seed first, never counted as independent replicates.
"std" is the sample standard deviation over seeds (ddof=1). Paired comparisons pair the same seed in both arms/methods (same split, validation blocks, training sample): mean difference, its 95%
t-interval, Cohen's d_z (mean difference / SD of the differences), the share of seeds where the first is larger, and a two-sided Wilcoxon signed-rank p, Holm-corrected within each family.
With n seeds the smallest attainable two-sided Wilcoxon p is 2 / 2^n (n = 5: 0.0625), so a 5-seed pilot cannot reach p < 0.05 whatever the effect: read the effect sizes and intervals.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from src.utils.config_loader import load_config, resolve_path  # noqa: E402

CLOSED = ["accuracy", "f1", "false_positive_rate", "ece"]
OPEN = ["unknown_detection_rate", "unknown_auroc", "false_unknown_alarm_rate"]
KEY_METRICS = CLOSED + ["detection_rate", "pr_auc_macro"] + OPEN
LABELS = {"accuracy": "Accuracy", "f1": "Macro F1", "detection_rate": "Attack detection rate", "false_positive_rate": "Normal false-positive rate", "ece": "ECE (calibration error)",
          "pr_auc_macro": "Macro PR-AUC", "unknown_detection_rate": "Zero-day detection rate", "unknown_auroc": "Zero-day AUROC", "false_unknown_alarm_rate": "False-Unknown alarm rate (known test flows)"}
SET_NAME = {m: "closed-set" for m in CLOSED + ["detection_rate", "pr_auc_macro"]} | {m: "open-set" for m in OPEN}
ARM_NAMES = {"A_decorr": "A: decorrelated + balanced ranking", "C_no_dst_port": "C: A without dst_port", "D_original83": "D: original ranking (83 features)"}
ARM_COLOUR = {"A_decorr": "#2a78d6", "C_no_dst_port": "#1baf7a", "D_original83": "#eb6834"}
CLASS_COLOURS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948", "#52514e", "#00a3c4", "#8a5a2b", "#7a7a00"]
SLOW = ["DoS Slowhttptest", "DoS Slowloris"]
SPEC = dict(facecolor="#fcfcfb")
OUT_OF_SCOPE_METHODS = ["port_only", "probe_drop", "probe_add"]
KEY = ["arm", "method", "tier", "draw", "variant", "seed"]


# ------------------------------------------------------------------ statistics
def holm(p: list[float]) -> list[float]:
    order = np.argsort(p)
    adj, running = np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return list(adj)


def paired(a: np.ndarray, b: np.ndarray) -> dict:
    """Paired comparison of two equally long, seed-aligned samples (a - b)."""
    d, n = a - b, len(a)
    out = {"n_pairs": n, "mean_first": float(np.mean(a)), "mean_second": float(np.mean(b)), "mean_diff": float(np.mean(d)), "median_diff": float(np.median(d)),
           "share_first_larger": float(np.mean(d > 0)), "min_attainable_p": 2.0 / 2 ** n if n else np.nan}
    if n >= 2:
        sd = float(np.std(d, ddof=1))
        half = stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)
        out.update(ci95_low=float(np.mean(d) - half), ci95_high=float(np.mean(d) + half), cohens_dz=(float(np.mean(d) / sd) if sd > 0 else (0.0 if np.mean(d) == 0 else float("inf") * np.sign(np.mean(d)))))
        out["wilcoxon_p"] = 1.0 if np.all(d == 0) else float(stats.wilcoxon(d).pvalue)
    else:
        out.update(ci95_low=np.nan, ci95_high=np.nan, cohens_dz=np.nan, wilcoxon_p=np.nan)
    return out


def describe(x: np.ndarray, success: float | None = None) -> dict:
    x = np.asarray(x, dtype=float)
    out = {"n": len(x), "mean": x.mean(), "std": x.std(ddof=1) if len(x) > 1 else np.nan, "median": np.median(x), "min": x.min(), "max": x.max()}
    if success is not None:
        out["share_seeds_reaching_threshold"] = float(np.mean(x >= success))
    return out


# ------------------------------------------------------------------ loading
def load(out: Path, include_extra: bool = False):
    """(fits in the pilot scope, all fits, seed-level metrics, shap, confusion, unknown routing, curves, classes). Fits outside the pilot scope are analysed only with include_extra."""
    fits_all = pd.read_csv(out / "fits.csv", keep_default_na=False, na_values=[""])
    fits_all["variant"] = fits_all["variant"].fillna("").astype(str)
    outside = fits_all.method.isin(OUT_OF_SCOPE_METHODS) | ((fits_all.method == "random") & (fits_all.draw > 0))
    fits = fits_all if include_extra else fits_all[~outside].copy()
    num = [c for c in fits.columns if fits[c].dtype.kind in "fi" and c not in ("seed", "tier", "draw")]
    seedlvl = fits.groupby(["arm", "method", "tier", "variant", "seed"], as_index=False)[num].mean()      # extra random draws: mean over the draws of a seed
    shap = pd.read_csv(out / "shap_importance.csv") if (out / "shap_importance.csv").exists() else pd.DataFrame()
    conf = pd.read_csv(out / "confusion_long.csv", keep_default_na=False, na_values=[""])
    conf["variant"] = conf["variant"].fillna("").astype(str)
    route = pd.read_csv(out / "unknown_routing.csv", keep_default_na=False, na_values=[""])
    route["variant"] = route["variant"].fillna("").astype(str)
    curves = dict(np.load(out / "curves_seed42.npz")) if (out / "curves_seed42.npz").exists() else {}
    classes = json.loads((out / "class_mapping.json").read_text())["classes"]
    return fits, fits_all, seedlvl, shap, conf, route, curves, classes


def series_of(seedlvl: pd.DataFrame, arm: str, method: str, tier: int, metric: str, variant: str = "") -> pd.Series:
    d = seedlvl[(seedlvl.arm == arm) & (seedlvl.method == method) & (seedlvl.tier == tier) & (seedlvl.variant == variant)]
    return d.set_index("seed")[metric].sort_index()


def arm_tiers(seedlvl: pd.DataFrame, arm: str) -> list[int]:
    """Ranked tiers of an arm, whole pool first (58 / 57 / 83), then 40, 30, 25, 20, 15: position i means the same tier for every arm."""
    return sorted(seedlvl[(seedlvl.arm == arm) & (seedlvl.method == "ranked")].tier.unique(), reverse=True)


def build_rates(conf: pd.DataFrame, fits: pd.DataFrame, classes: list[str]) -> pd.DataFrame:
    """Row-normalised confusion rates per fit seed: true class, predicted class, rate (zero-filled), restricted to the fits in scope."""
    c = conf.merge(fits[KEY], on=KEY)
    c["rate"] = c["count"] / c.groupby(KEY + ["true"])["count"].transform("sum")
    cols = ["arm", "method", "tier", "variant", "seed", "true", "pred"]
    sl = c.groupby(cols, as_index=False).agg(rate=("rate", "mean"), count=("count", "mean"))
    grid = sl[["arm", "method", "tier", "variant", "seed"]].drop_duplicates().merge(pd.DataFrame({"true": classes}), how="cross").merge(pd.DataFrame({"pred": classes}), how="cross")
    return grid.merge(sl, how="left", on=cols).fillna({"rate": 0.0, "count": 0.0})


# ------------------------------------------------------------------ tables
def consolidated(seedlvl: pd.DataFrame, success: float) -> pd.DataFrame:
    rows = []
    for (arm, method, tier, variant), g in seedlvl.groupby(["arm", "method", "tier", "variant"]):
        r = {"arm": arm, "method": method, "tier": tier, "variant": variant, "n_seeds": g.seed.nunique()}
        for m in KEY_METRICS + ["false_unknown_alarm_rate_val"]:
            if m in g:
                d = describe(g[m].to_numpy(), success if m == "unknown_detection_rate" else None)
                r.update({f"{m}_{k}": v for k, v in d.items() if k != "n"})
        rows.append(r)
    return pd.DataFrame(rows)


def per_class_table(seedlvl: pd.DataFrame, classes: list[str]) -> pd.DataFrame:
    """Precision, recall and F1 of every class per (arm, method, tier): mean, std, median, min, max over seeds."""
    rows = []
    for (arm, method, tier, variant), g in seedlvl.groupby(["arm", "method", "tier", "variant"]):
        for c in classes:
            r = {"arm": arm, "method": method, "tier": tier, "variant": variant, "class": c, "n_seeds": g.seed.nunique()}
            for m in ("precision", "recall", "f1"):
                if f"{m}_{c}" in g:
                    r.update({f"{m}_{k}": v for k, v in describe(g[f"{m}_{c}"].to_numpy()).items() if k != "n"})
            rows.append(r)
    return pd.DataFrame(rows)


def rate_table(rates: pd.DataFrame, true_classes: list[str], exclude_correct: bool) -> pd.DataFrame:
    """Where the flows of the given true classes are predicted: rate per predicted class, mean / std / median / min / max over seeds."""
    r = rates[rates.true.isin(true_classes)]
    if exclude_correct:
        r = r[r.true != r.pred]
    rows = []
    for (arm, method, tier, variant, t, p), g in r.groupby(["arm", "method", "tier", "variant", "true", "pred"]):
        rows.append({"arm": arm, "method": method, "tier": tier, "variant": variant, "true": t, "predicted_as": p, **{f"rate_{k}": v for k, v in describe(g["rate"].to_numpy()).items() if k != "n"}, "n_seeds": g.seed.nunique()})
    return pd.DataFrame(rows)


def confusion_aggregated(rates: pd.DataFrame) -> pd.DataFrame:
    r = rates[rates.method == "ranked"]
    return r.groupby(["arm", "tier", "true", "pred"]).agg(mean_row_pct=("rate", lambda x: 100 * x.mean()), std_row_pct=("rate", lambda x: 100 * x.std(ddof=1) if len(x) > 1 else np.nan),
                                                            mean_count=("count", "mean"), n_seeds=("seed", "nunique")).reset_index()


def paired_table(seedlvl: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:
    rows = []

    def get(spec, tier, metric):
        arm, method, variant = spec
        return series_of(seedlvl, arm, method, tier, metric, variant)

    comps = []   # (family, first spec, second spec, tiers, full tier of the reference or None)
    for arm in ARM_NAMES:
        if (seedlvl.arm == arm).any():
            tiers = arm_tiers(seedlvl, arm)
            comps.append((f"{arm}: tier vs whole pool", (arm, "ranked", ""), (arm, "ranked", ""), tiers[1:], tiers[0]))
    tiers_b = sorted(seedlvl[seedlvl.method == "random"].tier.unique())
    comps += [("A ranked vs random subset", ("A_decorr", "ranked", ""), ("A_decorr", "random", ""), tiers_b, None),
              ("A ranked vs worst-N", ("A_decorr", "ranked", ""), ("A_decorr", "worst", ""), tiers_b, None)]
    ta, td, tc = (set(arm_tiers(seedlvl, a)[1:]) for a in ("A_decorr", "D_original83", "C_no_dst_port"))
    comps.append(("A (decorrelated) vs D (original) at equal tier", ("A_decorr", "ranked", ""), ("D_original83", "ranked", ""), sorted(ta & td), None))
    comps.append(("A (with dst_port) vs C (without) at equal tier", ("A_decorr", "ranked", ""), ("C_no_dst_port", "ranked", ""), sorted(ta & tc), None))
    for family, first, second, tiers, full in comps:
        for metric in metrics:
            block = []
            for t in tiers:
                a = get(first, t, metric)
                b = get(second, full if full is not None else t, metric)
                seeds = a.index.intersection(b.index)
                if len(seeds):
                    block.append({"family": family, "metric": metric, "set": SET_NAME.get(metric, ""), "tier": t, **paired(a.loc[seeds].to_numpy(), b.loc[seeds].to_numpy())})
            if block:
                adj = holm([r["wilcoxon_p"] if r["wilcoxon_p"] == r["wilcoxon_p"] else 1.0 for r in block])
                for r, p in zip(block, adj):
                    r["wilcoxon_p_holm"] = p if r["n_pairs"] >= 2 else np.nan
                rows += block
    return pd.DataFrame(rows)


def verdict_table(seedlvl: pd.DataFrame) -> pd.DataFrame:
    """Does the ranked selection beat random and worst-N? Per tier and metric: paired difference (ranked minus baseline), its 95% interval and a plain verdict (a 95% interval excluding 0)."""
    better_if_higher = {"f1": True, "false_positive_rate": False, "unknown_detection_rate": True, "unknown_auroc": True}
    rows = []
    for method in ("random", "worst"):
        for t in sorted(seedlvl[seedlvl.method == method].tier.unique(), reverse=True):
            for m, higher in better_if_higher.items():
                a, b = series_of(seedlvl, "A_decorr", "ranked", t, m), series_of(seedlvl, "A_decorr", method, t, m)
                seeds = a.index.intersection(b.index)
                if len(seeds) == 0:
                    continue
                d = paired(a.loc[seeds].to_numpy(), b.loc[seeds].to_numpy())
                good = d["mean_diff"] > 0 if higher else d["mean_diff"] < 0
                if d["n_pairs"] < 2:
                    verdict = "undetermined (1 seed)"
                elif d["ci95_low"] > 0 or d["ci95_high"] < 0:
                    verdict = "ranked better" if good else "ranked worse"
                else:
                    verdict = "not distinguishable"
                rows.append({"baseline": method, "tier": t, "metric": m, "set": SET_NAME[m], "n_pairs": d["n_pairs"], "ranked_mean": d["mean_first"], "baseline_mean": d["mean_second"],
                             "mean_diff_ranked_minus_baseline": d["mean_diff"], "ci95_low": d["ci95_low"], "ci95_high": d["ci95_high"], "cohens_dz": d["cohens_dz"], "verdict": verdict})
    return pd.DataFrame(rows)


def stability_table(shap: pd.DataFrame, arms=tuple(ARM_NAMES)) -> pd.DataFrame:
    rows = []
    for arm in arms:
        s = shap[shap.arm == arm] if len(shap) else shap
        if s.empty:
            continue
        tiers = sorted(s.tier.unique(), reverse=True)
        full = tiers[0]
        vec = {(t, sd): g.set_index("feature")["importance"] for (t, sd), g in s.groupby(["tier", "seed"])}
        seeds = sorted(s.seed.unique())
        for t in tiers:
            feats = list(vec[(t, seeds[0])].index)
            vs_full = [stats.spearmanr(vec[(t, sd)].loc[feats], vec[(full, sd)].loc[feats])[0] for sd in seeds]
            cross = [stats.spearmanr(vec[(t, a)].loc[feats], vec[(t, b)].loc[feats])[0] for a, b in itertools.combinations(seeds, 2)]
            jac = [len(set(vec[(t, sd)].nlargest(10).index) & set(vec[(full, sd)].nlargest(10).index)) / len(set(vec[(t, sd)].nlargest(10).index) | set(vec[(full, sd)].nlargest(10).index)) for sd in seeds]
            share = [vec[(t, sd)].get("dst_port", np.nan) / vec[(t, sd)].sum() for sd in seeds]
            rows.append({"arm": arm, "tier": t, "n_seeds": len(seeds), "spearman_vs_full_mean": np.nanmean(vs_full), "spearman_vs_full_std": np.nanstd(vs_full, ddof=1) if len(seeds) > 1 else np.nan,
                         "spearman_cross_seed_mean": np.nanmean(cross) if cross else np.nan, "spearman_cross_seed_std": np.nanstd(cross, ddof=1) if len(cross) > 1 else np.nan,
                         "top10_jaccard_vs_full_mean": np.mean(jac),
                         "dst_port_share_of_importance_mean": np.nanmean(share) if np.isfinite(share).any() else np.nan})
    return pd.DataFrame(rows)


def probe_table(seedlvl: pd.DataFrame) -> pd.DataFrame:
    p = seedlvl[seedlvl.method.isin(["probe_drop", "probe_add"])]
    if p.empty:
        return pd.DataFrame()
    rows, ref = [], {"probe_drop": 30, "probe_add": 20}
    for (method, variant), g in p.groupby(["method", "variant"]):
        base = series_of(seedlvl, "A_decorr", "ranked", ref[method], "unknown_detection_rate")
        a = g.set_index("seed")["unknown_detection_rate"].sort_index()
        seeds = a.index.intersection(base.index)
        d = paired(a.loc[seeds].to_numpy(), base.loc[seeds].to_numpy())
        rows.append({"method": method, "feature": variant, "reference": f"A ranked tier {ref[method]}", "mean_detection": a.mean(), "reference_detection": base.loc[seeds].mean(),
                     "per_seed_detection": ";".join(f"{s}:{v:.3f}" for s, v in a.items()), **{k: d[k] for k in ("mean_diff", "cohens_dz", "share_first_larger", "n_pairs")}})
    return pd.DataFrame(rows)


def random_decision_table(seedlvl: pd.DataFrame) -> pd.DataFrame:
    """Pre-specified rule for raising the random draws per (seed, tier) from 1 to 3: for a tier, more draws are warranted when, on macro F1, zero-day detection or the false-positive rate,
    (a) the 95% interval of the paired ranked-minus-random difference includes 0, or (b) the ranked method's mean advantage is smaller than the random baseline's own SD across seeds."""
    rows = []
    for t in sorted(seedlvl[seedlvl.method == "random"].tier.unique(), reverse=True):
        for m in ("f1", "unknown_detection_rate", "false_positive_rate"):
            a, b = series_of(seedlvl, "A_decorr", "ranked", t, m), series_of(seedlvl, "A_decorr", "random", t, m)
            seeds = a.index.intersection(b.index)
            if len(seeds) < 2:
                rows.append({"tier": t, "metric": m, "n_pairs": len(seeds), "undetermined": True})
                continue
            d = paired(a.loc[seeds].to_numpy(), b.loc[seeds].to_numpy())
            sd_random = float(b.loc[seeds].std(ddof=1))
            adv = d["mean_diff"] if m != "false_positive_rate" else -d["mean_diff"]
            rows.append({"tier": t, "metric": m, "n_pairs": d["n_pairs"], "mean_ranked_minus_random": d["mean_diff"], "ci95_low": d["ci95_low"], "ci95_high": d["ci95_high"], "cohens_dz": d["cohens_dz"],
                         "random_sd_across_seeds": sd_random, "ci_includes_zero": bool(d["ci95_low"] <= 0 <= d["ci95_high"]), "advantage_smaller_than_random_sd": bool(adv < sd_random), "undetermined": False})
    out = pd.DataFrame(rows)
    if len(out) and "ci_includes_zero" in out:
        out["more_draws_warranted"] = out.ci_includes_zero.fillna(False).astype(bool) | out.advantage_smaller_than_random_sd.fillna(False).astype(bool)
    return out


def threshold_table(fits: pd.DataFrame) -> pd.DataFrame:
    """Summarize the validation false-Unknown rate for the configured calibration population."""
    val_col = "calibration_false_unknown_alarm_rate_val"
    if val_col not in fits.columns:
        val_col = "false_unknown_alarm_rate_val"
    g = fits.groupby(["arm", "method", "tier"])
    return g.agg(n_fits=("seed", "size"), val_false_unknown_mean=(val_col, "mean"), val_false_unknown_min=(val_col, "min"),
                 val_false_unknown_max=(val_col, "max"), test_false_unknown_mean=("false_unknown_alarm_rate", "mean"), test_false_unknown_max=("false_unknown_alarm_rate", "max"),
                 threshold_min=("threshold_exact", "min"), threshold_max=("threshold_exact", "max")).reset_index()


def reproducibility_table(seedlvl: pd.DataFrame, original_path: Path) -> pd.DataFrame:
    if not original_path.exists() or not (seedlvl.arm == "D_original83").any():
        return pd.DataFrame()
    old = pd.read_csv(original_path)
    new = seedlvl[(seedlvl.arm == "D_original83") & (seedlvl.method == "ranked")]
    rows = []
    for t in sorted(set(old.tier) & set(new.tier)):
        for m in ("accuracy", "f1", "detection_rate", "false_positive_rate", "ece", "unknown_detection_rate", "unknown_auroc"):
            o, n = old[old.tier == t].set_index("seed")[m], new[new.tier == t].set_index("seed")[m]
            seeds = o.index.intersection(n.index)
            if len(seeds):
                rows.append({"tier": t, "metric": m, "n_seeds": len(seeds), "max_abs_difference": float((o.loc[seeds] - n.loc[seeds]).abs().max()), "mean_original": float(o.loc[seeds].mean()), "mean_new": float(n.loc[seeds].mean())})
    return pd.DataFrame(rows)


def integrity_table(fits: pd.DataFrame) -> pd.DataFrame:
    exp = fits.groupby(["arm", "method"]).size().rename("n_fits").reset_index()
    head = [{"arm": "ALL", "method": "test_hash distinct values (must be 1)", "n_fits": fits.test_hash.nunique()}, {"arm": "ALL", "method": "unknown_hash distinct values (must be 1)", "n_fits": fits.unknown_hash.nunique()},
            {"arm": "ALL", "method": "fits whose validation false-Unknown rate is within 2-6% of the 5% target", "n_fits": int(fits.val_false_unknown_ok.sum())}, {"arm": "ALL", "method": "all fits", "n_fits": len(fits)}]
    return pd.concat([pd.DataFrame(head), exp], ignore_index=True)


# ------------------------------------------------------------------ figures
def fig(n=1, w=6.5, h=4.5):
    return plt.subplots(1, n, figsize=(w * n, h), facecolor=SPEC["facecolor"])


def style(ax, xlabel, ylabel, title):
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.set_title(title, fontsize=9, fontweight="bold")
    ax.grid(alpha=0.3)
    ax.set_facecolor(SPEC["facecolor"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def tier_axis(ax, tiers):
    ax.set_xticks(range(len(tiers)))
    ax.set_xticklabels(["whole pool"] + [str(t) for t in tiers[1:]], fontsize=8)


TIER_LABEL = "Features kept (whole pool = 58 / 57 / 83 for A / C / D)"


def line_with_seeds(ax, seedlvl, arm, method, metric, colour, label, offset=0.0, ranked_arm=None):
    tiers = arm_tiers(seedlvl, ranked_arm or arm)
    xs, means, stds = [], [], []
    for i, t in enumerate(tiers):
        v = series_of(seedlvl, arm, method, t, metric)
        if v.empty:
            continue
        xs.append(i)
        means.append(v.mean())
        stds.append(v.std(ddof=1) if len(v) > 1 else 0.0)
        ax.scatter([i + offset] * len(v), v.values, s=9, color=colour, alpha=0.35, zorder=2)
    if xs:
        ax.errorbar(np.array(xs) + offset, means, yerr=stds, marker="o", capsize=3, color=colour, label=label, zorder=3)
    return tiers


def metric_panels(seedlvl, path: Path, metrics, series, suptitle):
    """One panel per metric; series = [(arm, method, colour, label, offset, ranked_arm)]."""
    f, axes = fig(len(metrics), 5.0)
    axes = np.atleast_1d(axes)
    for ax, m in zip(axes, metrics):
        for arm, method, colour, label, off, ranked_arm in series:
            line_with_seeds(ax, seedlvl, arm, method, m, colour, label, off, ranked_arm)
        tier_axis(ax, arm_tiers(seedlvl, "A_decorr"))
        style(ax, TIER_LABEL, LABELS[m], f"{LABELS[m]} [{SET_NAME[m]}]")
    axes[0].legend(frameon=False, fontsize=7)
    f.suptitle(suptitle, fontsize=10)
    f.tight_layout()
    f.savefig(path, dpi=150)
    plt.close(f)


def figure_tiers(seedlvl, figs: Path):
    ser = [(a, "ranked", ARM_COLOUR[a], ARM_NAMES[a], (k - 1) * 0.12, None) for k, a in enumerate(ARM_NAMES) if (seedlvl.arm == a).any()]
    metric_panels(seedlvl, figs / "tiers_closed_set.png", ["accuracy", "f1", "false_positive_rate"], ser, "CLOSED-SET performance by feature tier (mean ± std over seeds, dots = seeds)")
    metric_panels(seedlvl, figs / "tiers_open_set.png", OPEN, ser, "OPEN-SET (zero-day) performance by feature tier (mean ± std over seeds, dots = seeds)")


def figure_baselines(seedlvl, figs: Path):
    if not (seedlvl.method == "random").any():
        return
    ser = [("A_decorr", "ranked", "#2a78d6", "ranked (proposed)", -0.12, None), ("A_decorr", "random", "#7a7a7a", "random subset (1 draw per seed)", 0.0, None), ("A_decorr", "worst", "#e34948", "worst-N", 0.12, None)]
    metric_panels(seedlvl, figs / "baselines_closed_set.png", ["f1", "false_positive_rate", "accuracy"], ser, "CLOSED-SET: ranked vs random vs worst-N on the decorrelated pool")
    metric_panels(seedlvl, figs / "baselines_open_set.png", OPEN, ser, "OPEN-SET: ranked vs random vs worst-N on the decorrelated pool")


def figure_dst_port(seedlvl, stab, figs: Path):
    if not (seedlvl.arm == "C_no_dst_port").any():
        return
    ser = [(a, "ranked", ARM_COLOUR[a], ARM_NAMES[a], (k - 0.5) * 0.1, None) for k, a in enumerate(("A_decorr", "C_no_dst_port"))]
    metric_panels(seedlvl, figs / "dst_port_closed_set.png", ["f1", "false_positive_rate", "accuracy"], ser, "Destination-port ablation, CLOSED-SET: with (A) vs without (C) dst_port")
    metric_panels(seedlvl, figs / "dst_port_open_set.png", OPEN, ser, "Destination-port ablation, OPEN-SET: with (A) vs without (C) dst_port")
    a = stab[stab.arm == "A_decorr"].sort_values("tier", ascending=False) if len(stab) else stab
    if len(a):
        f, ax = plt.subplots(figsize=(6, 4.2), facecolor=SPEC["facecolor"])
        ax.bar(range(len(a)), a.dst_port_share_of_importance_mean * 100, color=ARM_COLOUR["A_decorr"])
        ax.set_xticks(range(len(a)))
        ax.set_xticklabels(["whole pool"] + [str(int(t)) for t in a.tier[1:]], fontsize=8)
        style(ax, TIER_LABEL, "dst_port share of total |SHAP| (%)", "Reliance on dst_port (arm A; 0 where it is not in the tier)")
        f.tight_layout()
        f.savefig(figs / "dst_port_shap_share.png", dpi=150)
        plt.close(f)


def figure_zero_day_seeds(seedlvl, figs: Path, success: float):
    arms = [a for a in ARM_NAMES if (seedlvl.arm == a).any()]
    f, axes = fig(len(arms), 5.3)
    axes = np.atleast_1d(axes)
    for ax, arm in zip(axes, arms):
        tiers = arm_tiers(seedlvl, arm)
        data = [series_of(seedlvl, arm, "ranked", t, "unknown_detection_rate").values for t in tiers]
        ax.boxplot(data, positions=range(len(tiers)), widths=0.5, showfliers=False, medianprops={"color": "black"})
        for i, v in enumerate(data):
            ax.scatter(np.full(len(v), i) + np.linspace(-0.12, 0.12, len(v)), v, s=22, color=ARM_COLOUR[arm], zorder=3)
        ax.axhline(success, color="grey", linestyle="--", linewidth=1)
        tier_axis(ax, tiers)
        ax.set_ylim(0, 1.03)
        style(ax, "Features kept (tier)", "Zero-day detection rate", f"{ARM_NAMES[arm]} [open-set]")
    f.suptitle(f"Zero-day detection per seed (dashed: {success:.0%} success level)", fontsize=10)
    f.tight_layout()
    f.savefig(figs / "zero_day_per_seed.png", dpi=150)
    plt.close(f)


def rate_series(rates, arm, method, tier, true, preds=None, not_preds=None) -> pd.Series:
    r = rates[(rates.arm == arm) & (rates.method == method) & (rates.tier == tier) & (rates.true == true)]
    r = r[r.pred.isin(preds)] if preds is not None else r[~r.pred.isin(not_preds)]
    return r.groupby("seed")["rate"].sum().sort_index()


def figure_normal_portscan(rates, seedlvl, figs: Path):
    f, axes = fig(2, 6.4)
    for k, arm in enumerate(ARM_NAMES):
        tiers = arm_tiers(seedlvl, arm)
        for label, kw, ls in (("→ Portscan", {"preds": ["Portscan"]}, "-"), ("→ other attack classes", {"not_preds": ["Normal", "Portscan"]}, ":")):
            off = (k - 1) * 0.1
            xs, ms, ss = [], [], []
            for i, t in enumerate(tiers):
                v = rate_series(rates, arm, "ranked", t, "Normal", **kw)
                if len(v):
                    xs.append(i + off)
                    ms.append(v.mean() * 100)
                    ss.append(v.std(ddof=1) * 100 if len(v) > 1 else 0)
                    if ls == "-":
                        axes[0].scatter([i + off] * len(v), v.values * 100, s=9, color=ARM_COLOUR[arm], alpha=0.35)
            if xs:
                axes[0].errorbar(xs, ms, yerr=ss, marker="o", capsize=3, color=ARM_COLOUR[arm], linestyle=ls, label=f"{arm[:1]}: Normal {label}")
    tier_axis(axes[0], arm_tiers(seedlvl, "A_decorr"))
    style(axes[0], TIER_LABEL, "% of Normal test flows", "Normal false positives by tier [closed-set]")
    axes[0].legend(frameon=False, fontsize=6)
    for method, colour, label in (("ranked", "#2a78d6", "ranked"), ("random", "#7a7a7a", "random"), ("worst", "#e34948", "worst-N")):
        tiers = arm_tiers(seedlvl, "A_decorr")
        xs, ms, ss = [], [], []
        for i, t in enumerate(tiers):
            v = rate_series(rates, "A_decorr", method, t, "Normal", preds=["Portscan"])
            if len(v):
                xs.append(i)
                ms.append(max(v.mean() * 100, 1e-4))
                ss.append(v.std(ddof=1) * 100 if len(v) > 1 else 0)
        if xs:
            axes[1].errorbar(xs, ms, yerr=ss, marker="o", capsize=3, color=colour, label=label)
    axes[1].set_yscale("log")
    tier_axis(axes[1], arm_tiers(seedlvl, "A_decorr"))
    style(axes[1], TIER_LABEL, "% of Normal test flows called Portscan (log)", "Normal → Portscan: ranked vs random vs worst-N [closed-set]")
    axes[1].legend(frameon=False, fontsize=7)
    f.tight_layout()
    f.savefig(figs / "normal_to_portscan.png", dpi=150)
    plt.close(f)


def figure_slow_dos(rates, seedlvl, figs: Path, slow_classes: list[str]):
    if not slow_classes:
        return
    f, axes = plt.subplots(len(slow_classes), 3, figsize=(16, max(4.5, 4 * len(slow_classes))),
                           squeeze=False, facecolor=SPEC["facecolor"])
    for r, cls in enumerate(slow_classes):
        for c, m in enumerate(("precision", "recall", "f1")):
            ax = axes[r, c]
            for k, arm in enumerate(ARM_NAMES):
                line_with_seeds(ax, seedlvl, arm, "ranked", f"{m}_{cls}", ARM_COLOUR[arm], ARM_NAMES[arm], (k - 1) * 0.1)
            tier_axis(ax, arm_tiers(seedlvl, "A_decorr"))
            ax.set_ylim(0, 1.03)
            style(ax, TIER_LABEL, m, f"{cls}: {m} [closed-set]")
    axes[0, 0].legend(frameon=False, fontsize=7)
    f.tight_layout()
    f.savefig(figs / "slow_dos_precision_recall.png", dpi=150)
    plt.close(f)
    f, axes = plt.subplots(1, len(slow_classes), figsize=(7 * len(slow_classes), 5),
                           squeeze=False, facecolor=SPEC["facecolor"])
    for ax, cls in zip(axes[0], slow_classes):
        tiers = arm_tiers(seedlvl, "A_decorr")
        other_slow = [other for other in slow_classes if other != cls]
        parts = [("correct", [cls], "#2a78d6")]
        parts.extend((f"→ {other}", [other], "#eda100") for other in other_slow)
        parts.extend([("→ Normal", ["Normal"], "#e34948"), ("→ any other class", None, "#9a9a9a")])
        bottom = np.zeros(len(tiers))
        for label, preds, colour in parts:
            vals = []
            for t in tiers:
                excluded = [cls, *other_slow, "Normal"]
                v = rate_series(rates, "A_decorr", "ranked", t, cls, preds=preds) if preds else rate_series(rates, "A_decorr", "ranked", t, cls, not_preds=excluded)
                vals.append(v.mean() * 100 if len(v) else 0)
            ax.bar(range(len(tiers)), vals, bottom=bottom, color=colour, label=label)
            bottom += np.array(vals)
        tier_axis(ax, tiers)
        style(ax, TIER_LABEL, f"% of {cls} test flows (mean over seeds)", f"Where {cls} flows are predicted (arm A) [closed-set]")
        ax.legend(frameon=False, fontsize=7, loc="lower right")
    f.tight_layout()
    f.savefig(figs / "slow_dos_confusion.png", dpi=150)
    plt.close(f)


def figure_stability(stab, figs: Path):
    if stab.empty:
        return
    f, axes = fig(2, 5.8)
    for arm in stab.arm.unique():
        s = stab[stab.arm == arm].sort_values("tier", ascending=False)
        x = range(len(s))
        axes[0].errorbar(x, s.spearman_vs_full_mean, yerr=s.spearman_vs_full_std.fillna(0), marker="o", capsize=3, color=ARM_COLOUR[arm], label=ARM_NAMES[arm])
        axes[1].errorbar(x, s.spearman_cross_seed_mean, yerr=s.spearman_cross_seed_std.fillna(0), marker="o", capsize=3, color=ARM_COLOUR[arm], label=ARM_NAMES[arm])
    for ax in axes:
        ax.set_xticks(range(len(s)))
        ax.set_xticklabels(["whole pool"] + [str(int(t)) for t in s.tier[1:]], fontsize=8)
        ax.set_ylim(0, 1.02)
    style(axes[0], TIER_LABEL, "Spearman of SHAP importance", "Tier vs the whole-pool model (same seed)")
    style(axes[1], TIER_LABEL, "Spearman of SHAP importance", "Same features, different seed")
    axes[0].legend(frameon=False, fontsize=7)
    f.suptitle("Explanation stability", fontsize=10)
    f.tight_layout()
    f.savefig(figs / "explanation_stability.png", dpi=150)
    plt.close(f)


def figure_shap(shap, figs: Path):
    if shap.empty:
        return
    specs = [a for a in ARM_NAMES if (shap.arm == a).any()]
    f, axes = fig(len(specs), 5.6, 6)
    axes = np.atleast_1d(axes)
    for ax, arm in zip(axes, specs):
        s = shap[(shap.arm == arm) & (shap.tier == shap[shap.arm == arm].tier.max())]
        per = s.pivot(index="feature", columns="seed", values="importance")
        top = per.mean(axis=1).nlargest(15)[::-1].index
        ax.barh(range(len(top)), per.loc[top].mean(axis=1), xerr=per.loc[top].std(axis=1, ddof=1).fillna(0) if per.shape[1] > 1 else None, color=ARM_COLOUR[arm], capsize=2)
        ax.set_yticks(range(len(top)))
        ax.set_yticklabels(top, fontsize=7)
        style(ax, "mean |SHAP| (mean ± std over seeds)", "", ARM_NAMES[arm] + " (whole pool)")
    f.tight_layout()
    f.savefig(figs / "shap_importance_top15.png", dpi=150)
    plt.close(f)


def cm_matrix(conf, classes, arm, tier, seed):
    g = conf[(conf.arm == arm) & (conf.method == "ranked") & (conf.tier == tier) & (conf.seed == seed)]
    m = np.zeros((len(classes), len(classes)))
    idx = {c: i for i, c in enumerate(classes)}
    for r in g.itertuples():
        m[idx[r.true], idx[r.pred]] = r.count
    return m


def draw_cm(ax, norm, classes, title, std=None):
    ax.imshow(norm, cmap="Blues", vmin=0, vmax=100)
    ax.set_xticks(range(len(classes)))
    ax.set_yticks(range(len(classes)))
    ax.set_xticklabels(classes, rotation=60, ha="right", fontsize=7)
    ax.set_yticklabels(classes, fontsize=7)
    for i in range(len(classes)):
        for j in range(len(classes)):
            v = norm[i, j]
            if v >= 0.05:
                txt = f"{v:.1f}" if std is None or np.isnan(std[i, j]) else f"{v:.1f}\n±{std[i, j]:.1f}"
                ax.text(j, i, txt, ha="center", va="center", fontsize=6, color="white" if v > 55 else "black")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title(title, fontsize=9, fontweight="bold")


def figure_confusion(conf, classes, arm_tiers_pick, figs: Path):
    for arm, tier in arm_tiers_pick:
        sel = conf[(conf.arm == arm) & (conf.method == "ranked") & (conf.tier == tier)]
        seeds = sorted(sel.seed.unique())
        if not seeds:
            continue
        norms = []
        for s in seeds:
            m = cm_matrix(conf, classes, arm, tier, s)
            norms.append(100 * m / np.maximum(m.sum(axis=1, keepdims=True), 1))
        first = 42 if 42 in seeds else seeds[0]
        f, ax = plt.subplots(figsize=(7.2, 6.4), facecolor=SPEC["facecolor"])
        draw_cm(ax, norms[seeds.index(first)], classes, f"{ARM_NAMES[arm]}, {tier} features\nSINGLE MODEL, seed {first} (row-normalised %)")
        f.tight_layout()
        f.savefig(figs / f"confusion_seed{first}_{arm}_{tier}f.png", dpi=150)
        plt.close(f)
        if len(seeds) > 1:
            f, ax = plt.subplots(figsize=(7.6, 6.8), facecolor=SPEC["facecolor"])
            draw_cm(ax, np.mean(norms, axis=0), classes, f"{ARM_NAMES[arm]}, {tier} features\nMEAN OF {len(seeds)} SEEDS (row-normalised %, ± std)", np.std(norms, axis=0, ddof=1))
            f.tight_layout()
            f.savefig(figs / f"confusion_mean{len(seeds)}seeds_{arm}_{tier}f.png", dpi=150)
            plt.close(f)


def figure_roc_pr(curves, conf, classes, fits, arm_tiers_pick, figs: Path):
    for arm, tier in arm_tiers_pick:
        if f"{arm}|{tier}|{classes[0]}|roc_fpr" not in curves:
            continue
        cm = cm_matrix(conf, classes, arm, tier, 42)
        f, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6), facecolor=SPEC["facecolor"])
        row = fits[(fits.arm == arm) & (fits.method == "ranked") & (fits.tier == tier) & (fits.seed == 42)].iloc[0]
        for i, c in enumerate(classes):
            col = CLASS_COLOURS[i % len(CLASS_COLOURS)]
            t = f"{arm}|{tier}|{c}"
            tp, fp, fn = cm[i, i], cm[:, i].sum() - cm[i, i], cm[i].sum() - cm[i, i]
            tn = cm.sum() - tp - fp - fn
            a1.plot(curves[f"{t}|roc_fpr"], curves[f"{t}|roc_tpr"], color=col, label=f"{c} (AUC {row['roc_auc_' + c]:.4f})")
            a1.scatter([fp / max(fp + tn, 1)], [tp / max(tp + fn, 1)], color=col, marker="o", s=45, edgecolor="black", zorder=5)
            a2.plot(curves[f"{t}|pr_recall"], curves[f"{t}|pr_precision"], color=col, label=f"{c} (AP {row['pr_auc_' + c]:.3f})")
            a2.scatter([tp / max(tp + fn, 1)], [tp / max(tp + fp, 1)], color=col, marker="o", s=45, edgecolor="black", zorder=5)
        a1.plot([0, 1], [0, 1], "--", color="grey", linewidth=1)
        a1.set_xscale("symlog", linthresh=1e-3)
        style(a1, "False-positive rate (symlog axis)", "True-positive rate", "ROC (one-vs-rest); dots = the argmax decision")
        style(a2, "Recall", "Precision", "Precision-recall (one-vs-rest); dots = the argmax decision")
        a1.legend(frameon=False, fontsize=7, loc="lower right")
        a2.legend(frameon=False, fontsize=7, loc="lower left")
        f.suptitle(f"{ARM_NAMES[arm]}, {tier} features, SINGLE MODEL seed 42 (same fit and test flows as the confusion matrix)", fontsize=10)
        f.tight_layout()
        f.savefig(figs / f"roc_pr_seed42_{arm}_{tier}f.png", dpi=150)
        plt.close(f)


def figure_probe(seedlvl, figs: Path):
    p = seedlvl[seedlvl.method.isin(["probe_drop", "probe_add"])]
    if p.empty:
        return
    f, axes = fig(2, 6.2, 4.8)
    for ax, (method, ref_t, title) in zip(axes, (("probe_drop", 30, "Remove one feature from the 30-feature tier"), ("probe_add", 20, "Add one feature to the 20-feature tier"))):
        g = p[p.method == method]
        order = list(g.groupby("variant")["unknown_detection_rate"].mean().sort_values().index)
        for i, v in enumerate(order):
            y = g[g.variant == v]["unknown_detection_rate"].values
            ax.scatter(np.full(len(y), i), y, s=18, color="#2a78d6", alpha=0.6)
            ax.scatter([i], [y.mean()], s=60, color="black", marker="_", zorder=4)
        ref = series_of(seedlvl, "A_decorr", "ranked", ref_t, "unknown_detection_rate")
        ax.axhline(ref.mean(), color="#eb6834", linewidth=1.5, label=f"reference: tier {ref_t} mean ({ref.mean():.2f})")
        ax.set_xticks(range(len(order)))
        ax.set_xticklabels(order, rotation=60, ha="right", fontsize=7)
        ax.set_ylim(0, 1.03)
        style(ax, "feature", "Zero-day detection rate", title)
        ax.legend(frameon=False, fontsize=7)
    f.suptitle("Mechanism probe: dots = seeds, bar = mean", fontsize=10)
    f.tight_layout()
    f.savefig(figs / "mechanism_probe.png", dpi=150)
    plt.close(f)


def figure_routing(route, figs: Path):
    r = route[(route.arm == "A_decorr") & (route.method == "ranked") & (route.family == "Botnet")]
    if r.empty:
        return
    tiers = sorted(r.tier.unique(), reverse=True)
    classes = sorted(r.predicted_class.unique())
    f, ax = plt.subplots(figsize=(8.5, 4.8), facecolor=SPEC["facecolor"])
    bottom = np.zeros(len(tiers))
    for k, c in enumerate(classes):
        share = [r[(r.tier == t) & (r.predicted_class == c)].groupby("seed").n.sum().mean() / r[r.tier == t].groupby("seed").n.sum().mean() if len(r[(r.tier == t) & (r.predicted_class == c)]) else 0.0 for t in tiers]
        ax.bar(range(len(tiers)), share, bottom=bottom, color=CLASS_COLOURS[k % len(CLASS_COLOURS)], label=c)
        bottom += np.array(share)
    flagged = [r[r.tier == t].groupby("seed").n_flagged_unknown.sum().mean() / r[r.tier == t].groupby("seed").n.sum().mean() for t in tiers]
    ax.plot(range(len(tiers)), flagged, "k--o", label="flagged Unknown (open-set rule)")
    tier_axis(ax, tiers)
    style(ax, TIER_LABEL, "Share of Botnet flows", "Where the held-out Botnet flows go: closed-set prediction (bars), flagged Unknown (line) [open-set]")
    ax.legend(frameon=False, fontsize=7, bbox_to_anchor=(1.01, 1), loc="upper left")
    f.tight_layout()
    f.savefig(figs / "botnet_routing.png", dpi=150)
    plt.close(f)


def figure_vs_original(seedlvl, original_path: Path, figs: Path):
    if not original_path.exists():
        return
    old = pd.read_csv(original_path)
    tiers_a = arm_tiers(seedlvl, "A_decorr")
    pos = {83: 0, **{t: i for i, t in enumerate(tiers_a) if i}}
    for name, metrics in (("comparison_with_original_closed_set.png", ["f1", "false_positive_rate", "accuracy"]), ("comparison_with_original_open_set.png", OPEN[:2])):
        f, axes = fig(len(metrics), 5.0)
        axes = np.atleast_1d(axes)
        for ax, m in zip(axes, metrics):
            for arm in ("A_decorr", "D_original83"):
                line_with_seeds(ax, seedlvl, arm, "ranked", m, ARM_COLOUR[arm], ARM_NAMES[arm] + " (new run)", -0.08 if arm == "A_decorr" else 0.0)
            xs = [(pos[t], t) for t in sorted(old.tier.unique(), reverse=True) if t in pos]
            ax.errorbar([x + 0.08 for x, _ in xs], [old[old.tier == t][m].mean() for _, t in xs], yerr=[old[old.tier == t][m].std(ddof=1) for _, t in xs], marker="s", capsize=3, color="#52514e",
                        linestyle=":", label="original tier study (preserved, seeds 42-46)")
            tier_axis(ax, tiers_a)
            style(ax, TIER_LABEL, LABELS[m], f"{LABELS[m]} [{SET_NAME[m]}]")
        axes[0].legend(frameon=False, fontsize=6)
        f.suptitle("New design vs the original 83-feature experiment", fontsize=10)
        f.tight_layout()
        f.savefig(figs / name, dpi=150)
        plt.close(f)


# ------------------------------------------------------------------ report
def md_table(df: pd.DataFrame, cols: list[str], fmt: str = "{:.4f}") -> str:
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join((fmt.format(v) if isinstance(v, (float, np.floating)) else str(v)) for v in (r[c] for c in cols)) + " |")
    return "\n".join(lines)


def cell(r, m):
    if f"{m}_mean" not in r or pd.isna(r.get(f"{m}_mean")):
        return ""
    s = r[f"{m}_std"]
    return f"{r[f'{m}_mean']:.4f} ± {s:.4f} (med {r[f'{m}_median']:.4f}; {r[f'{m}_min']:.4f}–{r[f'{m}_max']:.4f})" if s == s else f"{r[f'{m}_mean']:.4f}"


def results_markdown(cons, paired_df, verdict, stab, per_class, normal_fp, slow, thr, repro, integ, n_seeds, success, slow_classes, calibration, target_rate) -> str:
    out = [f"# Feature-reduction study: results ({n_seeds} seeds)", "",
           "Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. Closed-set and open-set results are reported separately. See EXPERIMENT.md for the procedure and deviations.", ""]

    def by_method(metrics, title):
        out.extend([f"## {title}", ""])
        for method in ("ranked", "random", "worst"):
            d = cons[cons.method == method].sort_values(["arm", "tier"], ascending=[True, False])
            if d.empty:
                continue
            d = d.assign(**{LABELS[m]: d.apply(lambda r, m=m: cell(r, m), axis=1) for m in metrics}, seeds=d.n_seeds)
            out.extend([f"### {method}", "", md_table(d, ["arm", "tier", "seeds", *[LABELS[m] for m in metrics]]), ""])

    by_method(["accuracy", "f1", "false_positive_rate", "ece"], "Closed-set results (known classes, test split)")
    by_method(["unknown_detection_rate", "unknown_auroc", "false_unknown_alarm_rate"], "Open-set results (held-out zero-day families; threshold fixed on validation at 5% false-Unknown)")
    zd = cons[cons.method == "ranked"].sort_values(["arm", "tier"], ascending=[True, False])
    if "unknown_detection_rate_share_seeds_reaching_threshold" in zd:
        out.extend([f"### Zero-day reliability: share of seeds with detection >= {success:.0%}", "",
                    md_table(zd.rename(columns={"unknown_detection_rate_share_seeds_reaching_threshold": "share_of_seeds"}), ["arm", "tier", "n_seeds", "share_of_seeds", "unknown_detection_rate_min", "unknown_detection_rate_max"]), ""])
    if len(verdict):
        out.extend(["## Does the ranked selection beat random and worst-N?", "", "Paired by seed, ranked minus baseline; verdict = whether the 95% interval of the difference excludes 0 (with 5 seeds treat as indicative).", "",
                    md_table(verdict, ["baseline", "tier", "metric", "set", "n_pairs", "ranked_mean", "baseline_mean", "mean_diff_ranked_minus_baseline", "ci95_low", "ci95_high", "cohens_dz", "verdict"], "{:.4g}"), ""])
    if len(normal_fp):
        d = normal_fp[(normal_fp.method == "ranked") & (normal_fp.predicted_as == "Portscan")].sort_values(["arm", "tier"], ascending=[True, False])
        out.extend(["## Error tracking: Normal → Portscan (share of Normal test flows called Portscan)", "",
                    md_table(d.assign(rate=d.apply(lambda r: cell(r, "rate"), axis=1)), ["arm", "tier", "n_seeds", "rate"]), ""])
    if len(slow):
        a = slow[(slow.method == "ranked") & (slow.arm == "A_decorr")].sort_values(["true", "tier", "predicted_as"], ascending=[True, False, True])
        a = a[a.rate_mean >= 0.005]
        out.extend([f"## Error tracking: {', '.join(slow_classes)} (arm A, ranked; share of the class's test flows, confusions of at least 0.5%)", "",
                    md_table(a.assign(rate=a.apply(lambda r: cell(r, "rate"), axis=1)), ["true", "tier", "predicted_as", "rate"]), ""])
    if len(per_class):
        pc = per_class[(per_class.method == "ranked") & (per_class["class"].isin(slow_classes + ["Normal", "Portscan"])) & (per_class.arm == "A_decorr")].sort_values(["class", "tier"], ascending=[True, False])
        pc = pc.assign(precision=pc.apply(lambda r: cell(r, "precision"), axis=1), recall=pc.apply(lambda r: cell(r, "recall"), axis=1), F1=pc.apply(lambda r: cell(r, "f1"), axis=1))
        out.extend(["## Per-class precision / recall / F1 (arm A, ranked; all classes and arms are in report/per_class_metrics.csv)", "", md_table(pc, ["class", "tier", "precision", "recall", "F1"]), ""])
    if not paired_df.empty:
        key = paired_df[paired_df.metric.isin(["f1", "false_positive_rate", "unknown_detection_rate"])]
        out.extend(["## Paired comparisons (first minus second; effect sizes first; Holm-corrected p within each family)", "",
                    md_table(key, ["family", "metric", "set", "tier", "n_pairs", "mean_diff", "ci95_low", "ci95_high", "cohens_dz", "share_first_larger", "wilcoxon_p_holm", "min_attainable_p"], "{:.4g}"), ""])
    if not stab.empty:
        out.extend(["## Explanation stability", "", md_table(stab, ["arm", "tier", "n_seeds", "spearman_vs_full_mean", "spearman_cross_seed_mean", "top10_jaccard_vs_full_mean", "dst_port_share_of_importance_mean"], "{:.3f}"), ""])
    calibration_population = {"all_known": "all known", "normal": "Normal-only"}.get(calibration, calibration)
    out.extend(["## Open-set threshold: validation-only selection", "",
                f"The threshold is the {target_rate:.0%} quantile of max-class confidence on {calibration_population} validation flows. The study asserts, for every fit, that it equals that quantile recomputed independently from the validation probabilities "
                "(a fit that disagrees aborts the run). Below: the false-Unknown rate on the calibration population in validation, and on all known test flows.", "",
                md_table(thr[thr.method.isin(["ranked", "random"])].sort_values(["arm", "method", "tier"], ascending=[True, True, False]), ["arm", "method", "tier", "n_fits", "val_false_unknown_mean", "val_false_unknown_min", "val_false_unknown_max", "test_false_unknown_mean", "test_false_unknown_max"], "{:.4f}"), ""])
    if not repro.empty:
        out.extend(["## Reproducibility of the original experiment (arm D, same seeds, vs the preserved baseline files)", "", md_table(repro, ["tier", "metric", "n_seeds", "max_abs_difference", "mean_original", "mean_new"], "{:.6f}"), ""])
    out.extend(["## Integrity checks", "", md_table(integ, ["arm", "method", "n_fits"], "{:.0f}"), ""])
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--include-extra", action="store_true", help="also analyse fits outside the pilot scope (extra random draws, dst_port-only model, mechanism probe)")
    a = ap.parse_args()
    config = load_config()
    fr = config["feature_reduction"]
    base = resolve_path(a.out_dir or fr["out_dir"])
    out = base / "_smoke" if a.smoke else base
    rep, figs = out / "report", out / "figures"
    rep.mkdir(exist_ok=True)
    figs.mkdir(exist_ok=True)
    fits, fits_all, seedlvl, shap, conf, route, curves, classes = load(out, a.include_extra)
    slow_classes = [c for c in SLOW if c in classes] or (["Slow DoS"] if "Slow DoS" in classes else [])
    calibration = str(config["open_set"].get("calibration", "all_known"))
    target_rate = float(config["open_set"]["target_false_unknown_rate"])
    success = fr["success_detection"]
    original = resolve_path("results/metrics/xgboost/tier_study_xgboost_83f_runs.csv")

    cons = consolidated(seedlvl, success)
    cons.to_csv(rep / "consolidated_results.csv", index=False)
    seedlvl.to_csv(rep / "per_seed_metrics.csv", index=False)
    pc = per_class_table(seedlvl, classes)
    pc.to_csv(rep / "per_class_metrics.csv", index=False)
    rates = build_rates(conf, fits, classes)
    normal_fp = rate_table(rates, ["Normal"], True)
    normal_fp.to_csv(rep / "normal_misclassification.csv", index=False)
    slow = rate_table(rates, slow_classes, False)
    slow.to_csv(rep / "slow_dos_confusions.csv", index=False)
    confusion_aggregated(rates).to_csv(rep / "confusion_aggregated_over_seeds.csv", index=False)
    pt = paired_table(seedlvl, KEY_METRICS)
    pt.to_csv(rep / "paired_comparisons.csv", index=False)
    verdict = verdict_table(seedlvl)
    verdict.to_csv(rep / "ranked_vs_baselines_verdict.csv", index=False)
    stab = stability_table(shap)
    stab.to_csv(rep / "explanation_stability.csv", index=False)
    probe_table(seedlvl).to_csv(rep / "mechanism_probe.csv", index=False)
    repro = reproducibility_table(seedlvl, original)
    repro.to_csv(rep / "reproducibility_vs_original.csv", index=False)
    integ = integrity_table(fits_all)
    integ.to_csv(rep / "integrity_checks.csv", index=False)
    thr = threshold_table(fits)
    thr.to_csv(rep / "threshold_checks.csv", index=False)
    fits_all[fits_all.method == "random"][["arm", "tier", "seed", "draw", "n_features", "features_hash", "features"]].sort_values(["tier", "seed", "draw"]).to_csv(rep / "random_subsets_chosen.csv", index=False)
    random_decision_table(seedlvl).to_csv(rep / "random_baseline_decision.csv", index=False)
    fits_all[~fits_all.index.isin(fits.index)].to_csv(rep / "fits_outside_pilot_scope.csv", index=False)
    fam = [c for c in fits.columns if c.startswith("detect_")]
    fits[fits.method == "ranked"].groupby(["arm", "tier"])[fam].agg(["mean", "min", "max"]).to_csv(rep / "zero_day_by_family.csv")
    (out / "RESULTS.md").write_text(results_markdown(cons, pt, verdict, stab, pc, normal_fp, slow, thr, repro, integ, fits.seed.nunique(), success, slow_classes, calibration, target_rate), encoding="utf-8")

    pick = [("A_decorr", t) for t in arm_tiers(seedlvl, "A_decorr") if t != 40] + [(arm, arm_tiers(seedlvl, arm)[0]) for arm in ("C_no_dst_port", "D_original83") if (seedlvl.arm == arm).any()]
    figure_tiers(seedlvl, figs)
    figure_zero_day_seeds(seedlvl, figs, success)
    figure_baselines(seedlvl, figs)
    figure_dst_port(seedlvl, stab, figs)
    figure_normal_portscan(rates, seedlvl, figs)
    figure_slow_dos(rates, seedlvl, figs, slow_classes)
    figure_stability(stab, figs)
    figure_shap(shap, figs)
    figure_confusion(conf, classes, pick, figs)
    figure_roc_pr(curves, conf, classes, fits, pick, figs)
    figure_probe(seedlvl, figs)
    figure_routing(route, figs)
    figure_vs_original(seedlvl, original, figs)
    print(f"report written to {rep}, {figs} and {out / 'RESULTS.md'}")


if __name__ == "__main__":
    main()
