"""Tables and figures of the feature-reduction study, from <out_dir>/ (fits.csv, shap_importance.csv, confusion_long.csv, unknown_routing.csv, curves_seed42.npz, rankings/).

    python scripts/feature_reduction_report.py [--out-dir results/experiments/feature_reduction_v1] [--smoke]

Writes <out_dir>/report/*.csv and RESULTS.md, and <out_dir>/figures/*.png. Reads the preserved original tier study (results/metrics/xgboost/tier_study_xgboost_83f_runs.csv) only for the
reproducibility check and the comparison with the original experiment; it never writes outside <out_dir>.

Conventions: the unit of replication is the SEED. Where an arm has several fits per seed (random subsets) they are averaged within the seed first. "std" is the sample standard deviation
over seeds (ddof=1). Paired comparisons pair the same seed in both arms/methods (same split, validation blocks and training sample): mean difference, its 95% t-interval,
Cohen's d_z (mean difference / SD of the differences), the share of seeds where the first is larger, and a two-sided Wilcoxon signed-rank p, Holm-corrected within each family of comparisons.
With n seeds the smallest attainable two-sided Wilcoxon p is 2 / 2^n (n = 5: 0.0625), so a 5-seed pilot cannot reach p < 0.05 whatever the effect: read the effect sizes.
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

KEY_METRICS = ["accuracy", "f1", "detection_rate", "false_positive_rate", "ece", "pr_auc_macro", "unknown_detection_rate", "unknown_auroc", "false_unknown_alarm_rate"]
LABELS = {"accuracy": "Accuracy", "f1": "Macro F1", "detection_rate": "Attack detection rate", "false_positive_rate": "Normal false-positive rate", "ece": "ECE (calibration error)",
          "pr_auc_macro": "Macro PR-AUC", "unknown_detection_rate": "Zero-day detection rate", "unknown_auroc": "Zero-day AUROC", "false_unknown_alarm_rate": "False-Unknown alarm rate"}
ARM_NAMES = {"A_decorr": "A: decorrelated + balanced ranking", "C_no_dst_port": "C: A without dst_port", "D_original83": "D: original ranking (83 features)"}
ARM_COLOUR = {"A_decorr": "#2a78d6", "C_no_dst_port": "#1baf7a", "D_original83": "#eb6834"}
CLASS_COLOURS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948", "#52514e", "#00a3c4", "#8a5a2b", "#7a7a00"]
SPEC = dict(facecolor="#fcfcfb")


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
def load(out: Path):
    fits = pd.read_csv(out / "fits.csv", keep_default_na=False, na_values=[""])
    fits["variant"] = fits["variant"].fillna("").astype(str)
    num = [c for c in fits.columns if fits[c].dtype.kind in "fi" and c not in ("seed", "tier", "draw")]
    seedlvl = fits.groupby(["arm", "method", "tier", "variant", "seed"], as_index=False)[num].mean()      # random subsets: mean over the draws of a seed
    shap = pd.read_csv(out / "shap_importance.csv") if (out / "shap_importance.csv").exists() else pd.DataFrame()
    conf = pd.read_csv(out / "confusion_long.csv", keep_default_na=False, na_values=[""])
    conf["variant"] = conf["variant"].fillna("").astype(str)
    route = pd.read_csv(out / "unknown_routing.csv", keep_default_na=False, na_values=[""])
    route["variant"] = route["variant"].fillna("").astype(str)
    curves = dict(np.load(out / "curves_seed42.npz")) if (out / "curves_seed42.npz").exists() else {}
    classes = json.loads((out / "class_mapping.json").read_text())["classes"]
    return fits, seedlvl, shap, conf, route, curves, classes


def series_of(seedlvl: pd.DataFrame, arm: str, method: str, tier: int, metric: str, variant: str = "") -> pd.Series:
    d = seedlvl[(seedlvl.arm == arm) & (seedlvl.method == method) & (seedlvl.tier == tier) & (seedlvl.variant == variant)]
    return d.set_index("seed")[metric].sort_index()


def full_tier(seedlvl: pd.DataFrame, arm: str) -> int:
    return int(seedlvl[(seedlvl.arm == arm) & (seedlvl.method == "ranked")].tier.max())


# ------------------------------------------------------------------ tables
def consolidated(seedlvl: pd.DataFrame, success: float) -> pd.DataFrame:
    rows = []
    for (arm, method, tier, variant), g in seedlvl.groupby(["arm", "method", "tier", "variant"]):
        r = {"arm": arm, "method": method, "tier": tier, "variant": variant, "n_seeds": g.seed.nunique()}
        for m in KEY_METRICS:
            if m in g:
                d = describe(g[m].to_numpy(), success if m == "unknown_detection_rate" else None)
                r.update({f"{m}_{k}": v for k, v in d.items() if k != "n"})
        rows.append(r)
    return pd.DataFrame(rows)


def paired_table(seedlvl: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:
    rows = []

    def get(spec, tier, metric):
        arm, method, variant = spec
        return series_of(seedlvl, arm, method, tier, metric, variant)

    comps = []   # (family, first spec, second spec, tiers)
    for arm in ("A_decorr", "C_no_dst_port", "D_original83"):
        if (seedlvl.arm == arm).any():
            full = full_tier(seedlvl, arm)
            tiers = sorted(t for t in seedlvl[(seedlvl.arm == arm) & (seedlvl.method == "ranked")].tier.unique() if t != full)
            comps.append((f"{arm}: tier vs full pool", (arm, "ranked", ""), (arm, "ranked", ""), tiers, full))
    tiers_b = sorted(seedlvl[seedlvl.method == "random"].tier.unique())
    comps += [("A ranked vs random subsets", ("A_decorr", "ranked", ""), ("A_decorr", "random", ""), tiers_b, None),
              ("A ranked vs worst-N", ("A_decorr", "ranked", ""), ("A_decorr", "worst", ""), tiers_b, None)]
    common = sorted(set(seedlvl[(seedlvl.arm == "A_decorr") & (seedlvl.method == "ranked")].tier) & set(seedlvl[(seedlvl.arm == "D_original83") & (seedlvl.method == "ranked")].tier))
    comps.append(("A (decorrelated) vs D (original) at equal tier", ("A_decorr", "ranked", ""), ("D_original83", "ranked", ""), common, None))
    common_c = sorted(set(seedlvl[(seedlvl.arm == "A_decorr") & (seedlvl.method == "ranked")].tier) & set(seedlvl[(seedlvl.arm == "C_no_dst_port") & (seedlvl.method == "ranked")].tier))
    comps.append(("A (with dst_port) vs C (without) at equal tier", ("A_decorr", "ranked", ""), ("C_no_dst_port", "ranked", ""), common_c, None))
    for family, first, second, tiers, full in comps:
        for metric in metrics:
            block = []
            for t in tiers:
                a = get(first, t, metric)
                b = get(second, full if full is not None else t, metric) if full is not None else get(second, t, metric)
                seeds = a.index.intersection(b.index)
                if len(seeds) == 0:
                    continue
                block.append({"family": family, "metric": metric, "tier": t, **paired(a.loc[seeds].to_numpy(), b.loc[seeds].to_numpy())})
            if block:
                adj = holm([r["wilcoxon_p"] if r["wilcoxon_p"] == r["wilcoxon_p"] else 1.0 for r in block])
                for r, p in zip(block, adj):
                    r["wilcoxon_p_holm"] = p if r["n_pairs"] >= 2 else np.nan
                rows += block
    return pd.DataFrame(rows)


def stability_table(shap: pd.DataFrame, arms=("A_decorr", "C_no_dst_port", "D_original83")) -> pd.DataFrame:
    rows = []
    for arm in arms:
        s = shap[shap.arm == arm]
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
                         "top10_jaccard_vs_full_mean": np.mean(jac), "dst_port_share_of_importance_mean": np.nanmean(share)})
    return pd.DataFrame(rows)


def probe_table(seedlvl: pd.DataFrame, route: pd.DataFrame) -> pd.DataFrame:
    p = seedlvl[seedlvl.method.isin(["probe_drop", "probe_add"])]
    if p.empty:
        return pd.DataFrame()
    rows = []
    ref = {"probe_drop": 30, "probe_add": 20}
    for (method, variant), g in p.groupby(["method", "variant"]):
        base = series_of(seedlvl, "A_decorr", "ranked", ref[method], "unknown_detection_rate")
        a = g.set_index("seed")["unknown_detection_rate"].sort_index()
        seeds = a.index.intersection(base.index)
        d = paired(a.loc[seeds].to_numpy(), base.loc[seeds].to_numpy())
        rows.append({"method": method, "feature": variant, "reference": f"A ranked tier {ref[method]}", "mean_detection": a.mean(), "reference_detection": base.loc[seeds].mean(), "per_seed_detection": ";".join(f"{s}:{v:.3f}" for s, v in a.items()),
                     **{k: d[k] for k in ("mean_diff", "cohens_dz", "share_first_larger", "n_pairs")},
                     "mean_f1": g["f1"].mean(), "mean_fpr": g["false_positive_rate"].mean()})
    return pd.DataFrame(rows)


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
    return pd.concat([pd.DataFrame([{"arm": "ALL", "method": "test_hash distinct values", "n_fits": fits.test_hash.nunique()}, {"arm": "ALL", "method": "unknown_hash distinct values", "n_fits": fits.unknown_hash.nunique()},
                                    {"arm": "ALL", "method": "validation false-unknown rate within 2-6% (fits)", "n_fits": int(fits.val_false_unknown_ok.sum())},
                                    {"arm": "ALL", "method": "all fits", "n_fits": len(fits)}]), exp], ignore_index=True)


# ------------------------------------------------------------------ figures
def fig(ax_w=1, w=6.5, h=4.5):
    f, ax = plt.subplots(1, ax_w, figsize=(w * ax_w, h), **{"facecolor": SPEC["facecolor"]})
    return f, ax


def style(ax, xlabel, ylabel, title, tiers=None):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.grid(alpha=0.3)
    ax.set_facecolor(SPEC["facecolor"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def tier_axis(ax, tiers):
    ax.set_xticks(range(len(tiers)))
    ax.set_xticklabels([str(t) for t in tiers])


def line_with_seeds(ax, seedlvl, arm, method, tiers, metric, colour, label, offset=0.0, band=True):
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


def figure_tier_performance(seedlvl, out: Path):
    metrics = ["f1", "false_positive_rate", "unknown_detection_rate"]
    f, axes = fig(3, 5.2)
    for ax, m in zip(axes, metrics):
        for k, arm in enumerate(("A_decorr", "C_no_dst_port", "D_original83")):
            ranked = seedlvl[(seedlvl.arm == arm) & (seedlvl.method == "ranked")]
            if ranked.empty:
                continue
            tiers = sorted(seedlvl[(seedlvl.method == "ranked")].tier.unique(), reverse=True)
            line_with_seeds(ax, seedlvl, arm, "ranked", tiers, m, ARM_COLOUR[arm], ARM_NAMES[arm], offset=(k - 1) * 0.12)
        tiers = sorted(seedlvl[seedlvl.method == "ranked"].tier.unique(), reverse=True)
        tier_axis(ax, tiers)
        style(ax, "Features kept (tier; 53 / 52 / 83 = whole pool of the arm)", LABELS[m], LABELS[m])
    axes[0].legend(frameon=False, fontsize=7)
    f.suptitle("Feature reduction: mean ± std over seeds, dots = individual seeds", fontsize=10)
    f.tight_layout()
    f.savefig(out / "tier_performance.png", dpi=150)
    plt.close(f)


def figure_zero_day_seeds(seedlvl, out: Path, success: float):
    arms = [a for a in ("A_decorr", "C_no_dst_port", "D_original83") if (seedlvl.arm == a).any()]
    f, axes = fig(len(arms), 5.3)
    axes = np.atleast_1d(axes)
    for ax, arm in zip(axes, arms):
        tiers = sorted(seedlvl[(seedlvl.arm == arm) & (seedlvl.method == "ranked")].tier.unique(), reverse=True)
        data = [series_of(seedlvl, arm, "ranked", t, "unknown_detection_rate").values for t in tiers]
        ax.boxplot(data, positions=range(len(tiers)), widths=0.5, showfliers=False, medianprops={"color": "black"})
        for i, v in enumerate(data):
            ax.scatter(np.full(len(v), i) + np.linspace(-0.12, 0.12, len(v)), v, s=22, color=ARM_COLOUR[arm], zorder=3)
        ax.axhline(success, color="grey", linestyle="--", linewidth=1)
        tier_axis(ax, tiers)
        ax.set_ylim(0, 1.03)
        style(ax, "Features kept (tier)", "Zero-day detection rate", ARM_NAMES[arm])
    f.suptitle(f"Zero-day detection per seed (dashed: {success:.0%} success level)", fontsize=10)
    f.tight_layout()
    f.savefig(out / "zero_day_per_seed.png", dpi=150)
    plt.close(f)


def figure_baselines(seedlvl, out: Path):
    tiers = sorted(seedlvl[seedlvl.method == "random"].tier.unique(), reverse=True)
    if not tiers:
        return
    f, axes = fig(3, 5.2)
    for ax, m in zip(axes, ["f1", "false_positive_rate", "unknown_detection_rate"]):
        line_with_seeds(ax, seedlvl, "A_decorr", "ranked", tiers, m, "#2a78d6", "ranked (proposed)", -0.12)
        line_with_seeds(ax, seedlvl, "A_decorr", "random", tiers, m, "#7a7a7a", "random subsets (3 per seed, averaged)", 0.0)
        line_with_seeds(ax, seedlvl, "A_decorr", "worst", tiers, m, "#e34948", "worst-N", 0.12)
        tier_axis(ax, tiers)
        style(ax, "Features kept (tier)", LABELS[m], LABELS[m])
    axes[0].legend(frameon=False, fontsize=7)
    f.suptitle("Baselines on the decorrelated pool: ranked vs random vs worst-N (mean ± std over seeds)", fontsize=10)
    f.tight_layout()
    f.savefig(out / "baselines_vs_ranked.png", dpi=150)
    plt.close(f)


def figure_dst_port(seedlvl, stab, out: Path):
    if not (seedlvl.arm == "C_no_dst_port").any():
        return
    tiers = sorted(seedlvl[(seedlvl.method == "ranked") & (seedlvl.arm == "C_no_dst_port")].tier.unique(), reverse=True)
    all_tiers = sorted(seedlvl[(seedlvl.method == "ranked")].tier.unique(), reverse=True)
    f, axes = fig(4, 4.6)
    for ax, m in zip(axes[:3], ["f1", "false_positive_rate", "unknown_detection_rate"]):
        for k, arm in enumerate(("A_decorr", "C_no_dst_port")):
            line_with_seeds(ax, seedlvl, arm, "ranked", all_tiers, m, ARM_COLOUR[arm], ARM_NAMES[arm], offset=(k - 0.5) * 0.1)
        tier_axis(ax, all_tiers)
        style(ax, "Features kept (tier)", LABELS[m], LABELS[m])
    axes[0].legend(frameon=False, fontsize=7)
    a = stab[stab.arm == "A_decorr"].sort_values("tier", ascending=False)
    axes[3].bar(range(len(a)), a.dst_port_share_of_importance_mean * 100, color=ARM_COLOUR["A_decorr"])
    axes[3].set_xticks(range(len(a)))
    axes[3].set_xticklabels(a.tier.astype(int))
    style(axes[3], "Features kept (tier)", "dst_port share of total |SHAP| (%)", "Reliance on dst_port (arm A)")
    f.suptitle("Destination-port ablation: with (A) and without (C) dst_port", fontsize=10)
    f.tight_layout()
    f.savefig(out / "dst_port_ablation.png", dpi=150)
    plt.close(f)


def figure_stability(stab, out: Path):
    if stab.empty:
        return
    f, axes = fig(2, 5.8)
    for arm in stab.arm.unique():
        s = stab[stab.arm == arm].sort_values("tier", ascending=False)
        x = range(len(s))
        axes[0].errorbar(x, s.spearman_vs_full_mean, yerr=s.spearman_vs_full_std.fillna(0), marker="o", capsize=3, color=ARM_COLOUR[arm], label=ARM_NAMES[arm])
        axes[1].errorbar(x, s.spearman_cross_seed_mean, yerr=s.spearman_cross_seed_std.fillna(0), marker="o", capsize=3, color=ARM_COLOUR[arm], label=ARM_NAMES[arm])
        for ax in axes:
            ax.set_xticks(list(x))
            ax.set_xticklabels(s.tier.astype(int))
    style(axes[0], "Features kept (tier)", "Spearman of SHAP importance", "Tier vs the whole-pool model (same seed)")
    style(axes[1], "Features kept (tier)", "Spearman of SHAP importance", "Same features, different seed")
    for ax in axes:
        ax.set_ylim(0, 1.02)
    axes[0].legend(frameon=False, fontsize=7)
    f.suptitle("Explanation stability", fontsize=10)
    f.tight_layout()
    f.savefig(out / "explanation_stability.png", dpi=150)
    plt.close(f)


def figure_shap(shap, out: Path):
    if shap.empty:
        return
    specs = [("A_decorr", "whole"), ("C_no_dst_port", "whole"), ("D_original83", "whole")]
    specs = [(a, t) for a, t in specs if (shap.arm == a).any()]
    f, axes = fig(len(specs), 5.6, 6)
    axes = np.atleast_1d(axes)
    for ax, (arm, _) in zip(axes, specs):
        s = shap[(shap.arm == arm) & (shap.tier == shap[shap.arm == arm].tier.max())]
        per = s.pivot(index="feature", columns="seed", values="importance")
        top = per.mean(axis=1).nlargest(15)[::-1].index
        ax.barh(range(len(top)), per.loc[top].mean(axis=1), xerr=per.loc[top].std(axis=1, ddof=1).fillna(0) if per.shape[1] > 1 else None, color=ARM_COLOUR[arm], capsize=2)
        ax.set_yticks(range(len(top)))
        ax.set_yticklabels(top, fontsize=7)
        style(ax, "mean |SHAP| (mean ± std over seeds)", "", ARM_NAMES[arm] + " (whole pool)")
    f.tight_layout()
    f.savefig(out / "shap_importance_top15.png", dpi=150)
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
                txt = f"{v:.1f}" if std is None else f"{v:.1f}\n±{std[i, j]:.1f}"
                ax.text(j, i, txt, ha="center", va="center", fontsize=6, color="white" if v > 55 else "black")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title(title, fontsize=9, fontweight="bold")


def figure_confusion(conf, classes, arm_tiers, out: Path):
    for arm, tier in arm_tiers:
        sel = conf[(conf.arm == arm) & (conf.method == "ranked") & (conf.tier == tier)]
        seeds = sorted(sel.seed.unique())
        if not seeds:
            continue
        mats = [cm_matrix(conf, classes, arm, tier, s) for s in seeds]
        norms = [100 * m / np.maximum(m.sum(axis=1, keepdims=True), 1) for m in mats]
        first = 42 if 42 in seeds else seeds[0]
        f, ax = plt.subplots(figsize=(7.2, 6.4), facecolor=SPEC["facecolor"])
        draw_cm(ax, norms[seeds.index(first)], classes, f"{ARM_NAMES[arm]}, {tier} features\nSINGLE MODEL, seed {first} (row-normalised %)")
        f.tight_layout()
        f.savefig(out / f"confusion_seed{first}_{arm}_{tier}f.png", dpi=150)
        plt.close(f)
        if len(seeds) > 1:
            f, ax = plt.subplots(figsize=(7.6, 6.8), facecolor=SPEC["facecolor"])
            draw_cm(ax, np.mean(norms, axis=0), classes, f"{ARM_NAMES[arm]}, {tier} features\nMEAN OF {len(seeds)} SEEDS (row-normalised %, ± std)", np.std(norms, axis=0, ddof=1))
            f.tight_layout()
            f.savefig(out / f"confusion_mean{len(seeds)}seeds_{arm}_{tier}f.png", dpi=150)
            plt.close(f)


def figure_roc_pr(curves, conf, classes, fits, arm_tiers, out: Path):
    for arm, tier in arm_tiers:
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
        f.savefig(out / f"roc_pr_seed42_{arm}_{tier}f.png", dpi=150)
        plt.close(f)


def figure_probe(seedlvl, out: Path):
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
    f.savefig(out / "mechanism_probe.png", dpi=150)
    plt.close(f)


def figure_routing(route, out: Path):
    r = route[(route.arm == "A_decorr") & (route.method == "ranked") & (route.family == "Botnet")]
    if r.empty:
        return
    tiers = sorted(r.tier.unique(), reverse=True)
    classes = sorted(r.predicted_class.unique())
    f, ax = plt.subplots(figsize=(8.5, 4.8), facecolor=SPEC["facecolor"])
    bottom = np.zeros(len(tiers))
    for k, c in enumerate(classes):
        share = []
        for t in tiers:
            g = r[r.tier == t]
            share.append(g[g.predicted_class == c].groupby("seed").n.sum().mean() / g.groupby("seed").n.sum().mean())
        ax.bar(range(len(tiers)), share, bottom=bottom, color=CLASS_COLOURS[k % len(CLASS_COLOURS)], label=c)
        bottom += np.array(share)
    flagged = [r[r.tier == t].groupby("seed").n_flagged_unknown.sum().mean() / r[r.tier == t].groupby("seed").n.sum().mean() for t in tiers]
    ax.plot(range(len(tiers)), flagged, "k--o", label="flagged Unknown (open-set rule)")
    tier_axis(ax, tiers)
    style(ax, "Features kept (tier)", "Share of Botnet flows", "Where the held-out Botnet flows go: closed-set prediction (bars), flagged Unknown (line)")
    ax.legend(frameon=False, fontsize=7, bbox_to_anchor=(1.01, 1), loc="upper left")
    f.tight_layout()
    f.savefig(out / "botnet_routing.png", dpi=150)
    plt.close(f)


def figure_vs_original(seedlvl, original_path: Path, out: Path):
    if not original_path.exists():
        return
    old = pd.read_csv(original_path)
    tiers = sorted(set(seedlvl[(seedlvl.method == "ranked")].tier) | set(old.tier), reverse=True)
    f, axes = fig(3, 5.2)
    for ax, m in zip(axes, ["f1", "false_positive_rate", "unknown_detection_rate"]):
        for arm in ("A_decorr", "D_original83"):
            line_with_seeds(ax, seedlvl, arm, "ranked", tiers, m, ARM_COLOUR[arm], ARM_NAMES[arm] + " (new run)", offset=-0.08 if arm == "A_decorr" else 0.0)
        xs = [i for i, t in enumerate(tiers) if (old.tier == t).any()]
        mu = [old[old.tier == tiers[i]][m].mean() for i in xs]
        sd = [old[old.tier == tiers[i]][m].std(ddof=1) for i in xs]
        ax.errorbar(np.array(xs) + 0.08, mu, yerr=sd, marker="s", capsize=3, color="#52514e", linestyle=":", label="original tier study (preserved baseline, seeds 42-46)")
        tier_axis(ax, tiers)
        style(ax, "Features kept (tier)", LABELS[m], LABELS[m])
    axes[0].legend(frameon=False, fontsize=6)
    f.suptitle("New decorrelated design vs the original 83-feature experiment", fontsize=10)
    f.tight_layout()
    f.savefig(out / "comparison_with_original.png", dpi=150)
    plt.close(f)


# ------------------------------------------------------------------ report
def md_table(df: pd.DataFrame, cols: list[str], fmt: str = "{:.4f}") -> str:
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join((fmt.format(v) if isinstance(v, (float, np.floating)) else str(v)) for v in (r[c] for c in cols)) + " |")
    return "\n".join(lines)


def results_markdown(cons: pd.DataFrame, paired_df: pd.DataFrame, stab: pd.DataFrame, probe: pd.DataFrame, repro: pd.DataFrame, integ: pd.DataFrame, n_seeds: int, success: float) -> str:
    def cell(r, m):
        if f"{m}_mean" not in r or pd.isna(r.get(f"{m}_mean")):
            return ""
        s = r[f"{m}_std"]
        return f"{r[f'{m}_mean']:.4f} ± {s:.4f} (med {r[f'{m}_median']:.4f}; {r[f'{m}_min']:.4f}–{r[f'{m}_max']:.4f})" if s == s else f"{r[f'{m}_mean']:.4f}"
    out = [f"# Feature-reduction study: results ({n_seeds} seeds)", "", "Cells: mean ± std over seeds (median; min–max). Unit of replication = seed. See `deviations` in EXPERIMENT.md.", ""]
    for method in ("ranked", "random", "worst"):
        d = cons[(cons.method == method)].sort_values(["arm", "tier"], ascending=[True, False])
        if d.empty:
            continue
        out += [f"## {method}", ""]
        d = d.assign(**{LABELS[m]: d.apply(lambda r, m=m: cell(r, m), axis=1) for m in ("accuracy", "f1", "false_positive_rate", "unknown_detection_rate", "unknown_auroc")}, seeds=d.n_seeds)
        out += [md_table(d, ["arm", "tier", "seeds", *[LABELS[m] for m in ("accuracy", "f1", "false_positive_rate", "unknown_detection_rate", "unknown_auroc")]]), ""]
    zd = cons[cons.method == "ranked"].sort_values(["arm", "tier"], ascending=[True, False])
    if "unknown_detection_rate_share_seeds_reaching_threshold" in zd:
        out += [f"## Zero-day reliability: share of seeds reaching detection >= {success:.0%}", "",
                md_table(zd.rename(columns={"unknown_detection_rate_share_seeds_reaching_threshold": "share_of_seeds"}), ["arm", "tier", "n_seeds", "share_of_seeds", "unknown_detection_rate_min", "unknown_detection_rate_max"]), ""]
    if not paired_df.empty:
        key = paired_df[paired_df.metric.isin(["f1", "false_positive_rate", "unknown_detection_rate"])]
        out += ["## Paired comparisons (first minus second; effect sizes first, Holm-corrected p within each family)", "",
                md_table(key, ["family", "metric", "tier", "n_pairs", "mean_diff", "ci95_low", "ci95_high", "cohens_dz", "share_first_larger", "wilcoxon_p_holm", "min_attainable_p"], "{:.4g}"), ""]
    if not stab.empty:
        out += ["## Explanation stability", "", md_table(stab, ["arm", "tier", "n_seeds", "spearman_vs_full_mean", "spearman_cross_seed_mean", "top10_jaccard_vs_full_mean", "dst_port_share_of_importance_mean"], "{:.3f}"), ""]
    if not probe.empty:
        out += ["## Mechanism probe (zero-day detection)", "", md_table(probe.sort_values(["method", "mean_detection"]), ["method", "feature", "mean_detection", "reference_detection", "mean_diff", "cohens_dz", "per_seed_detection"], "{:.3f}"), ""]
    if not repro.empty:
        out += ["## Reproducibility of the original experiment (arm D, same seeds, vs the preserved baseline files)", "", md_table(repro, ["tier", "metric", "n_seeds", "max_abs_difference", "mean_original", "mean_new"], "{:.6f}"), ""]
    out += ["## Integrity checks", "", md_table(integ, ["arm", "method", "n_fits"], "{:.0f}"), ""]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    config = load_config()
    fr = config["feature_reduction"]
    base = resolve_path(a.out_dir or fr["out_dir"])
    out = base / "_smoke" if a.smoke else base
    rep, figs = out / "report", out / "figures"
    rep.mkdir(exist_ok=True)
    figs.mkdir(exist_ok=True)
    fits, seedlvl, shap, conf, route, curves, classes = load(out)
    success = fr["success_detection"]
    original = resolve_path("results/metrics/xgboost/tier_study_xgboost_83f_runs.csv")

    cons = consolidated(seedlvl, success)
    cons.to_csv(rep / "consolidated_results.csv", index=False)
    seedlvl.to_csv(rep / "per_seed_metrics.csv", index=False)
    pt = paired_table(seedlvl, KEY_METRICS)
    pt.to_csv(rep / "paired_comparisons.csv", index=False)
    stab = stability_table(shap)
    stab.to_csv(rep / "explanation_stability.csv", index=False)
    probe = probe_table(seedlvl, route)
    probe.to_csv(rep / "mechanism_probe.csv", index=False)
    repro = reproducibility_table(seedlvl, original)
    repro.to_csv(rep / "reproducibility_vs_original.csv", index=False)
    integ = integrity_table(fits)
    integ.to_csv(rep / "integrity_checks.csv", index=False)
    fam = [c for c in fits.columns if c.startswith("detect_")]
    fits[fits.method == "ranked"].groupby(["arm", "tier"])[fam].agg(["mean", "min", "max"]).to_csv(rep / "zero_day_by_family.csv")
    (out / "RESULTS.md").write_text(results_markdown(cons, pt, stab, probe, repro, integ, fits.seed.nunique(), success), encoding="utf-8")

    ranked_tiers = {arm: sorted(seedlvl[(seedlvl.arm == arm) & (seedlvl.method == "ranked")].tier.unique(), reverse=True) for arm in ARM_NAMES}
    figure_tier_performance(seedlvl, figs)
    figure_zero_day_seeds(seedlvl, figs, success)
    figure_baselines(seedlvl, figs)
    figure_dst_port(seedlvl, stab, figs)
    figure_stability(stab, figs)
    figure_shap(shap, figs)
    pick = [("A_decorr", t) for t in ranked_tiers["A_decorr"] if t != 40] + [(arm, ranked_tiers[arm][0]) for arm in ("C_no_dst_port", "D_original83") if ranked_tiers[arm]]
    figure_confusion(conf, classes, pick, figs)
    figure_roc_pr(curves, conf, classes, fits, pick, figs)
    figure_probe(seedlvl, figs)
    figure_routing(route, figs)
    figure_vs_original(seedlvl, original, figs)
    print(f"report written to {rep} and {figs}")


if __name__ == "__main__":
    main()
