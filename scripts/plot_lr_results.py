"""Render Logistic Regression result figures from an existing feature-reduction run.

This is a plotting/reporting step only; it does not fit or load model objects.
Default input: results/experiments/feature_reduction_v1_logistic_regression/
Default output: results/plots/LR/
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.evaluation.plots import plot_tier_study

BLUE = "#2a78d6"
ORANGE = "#eb6834"
GREEN = "#1baf7a"
DARK = "#52514e"
PALETTE = [BLUE, ORANGE, GREEN, "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948", DARK, "#00a3c4"]


def resolve(root: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else root / path


def style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.labelcolor": "#555555",
        "xtick.color": "#555555",
        "ytick.color": "#555555",
        "axes.edgecolor": "#bdbdb8",
        "grid.color": "#deded9",
        "grid.linewidth": 0.8,
        "figure.facecolor": "#fcfcfb",
        "axes.facecolor": "#fcfcfb",
    })


def save(fig: plt.Figure, out: Path, name: str) -> None:
    fig.savefig(out / name, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", default="results/experiments/feature_reduction_v1_logistic_regression",
                        help="completed LR feature-reduction run folder")
    parser.add_argument("--out-dir", default="results/plots/LR", help="where LR plots and summaries are written")
    args = parser.parse_args()
    study, out = resolve(root, args.results), resolve(root, args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    style()

    fits_all = pd.read_csv(study / "fits.csv")
    fits = fits_all[(fits_all["arm"] == "A_decorr") & (fits_all["method"] == "ranked")].copy()
    fits["tier"] = fits["tier"].astype(int)
    confusion = pd.read_csv(study / "confusion_long.csv")
    confusion = confusion[(confusion["arm"] == "A_decorr") & (confusion["method"] == "ranked")].copy()
    confusion["tier"] = confusion["tier"].astype(int)
    classes = json.loads((study / "class_mapping.json").read_text())["classes"]
    curves_file = np.load(study / "curves_seed42.npz")
    curves = dict(curves_file)
    curves_file.close()
    tiers = sorted(fits["tier"].unique(), reverse=True)
    seeds = sorted(fits["seed"].unique())
    seed = 42 if 42 in seeds else seeds[0]
    display_classes = [c for c in ("Normal", "Slow DoS") if c in classes]
    display_classes += [c for c in classes if c not in display_classes]

    manifest = json.loads((study / "run_manifest.json").read_text())
    invocation = manifest.get("invocations", [{}])[-1]
    run_config = invocation.get("config", {})
    open_set = run_config.get("open_set", {})
    calibration = open_set.get("calibration", "not recorded")
    target_rate = float(open_set.get("target_false_unknown_rate", 0.05))

    # The shared project renderer creates the explanation-stability figure; the
    # two metric figures below use separate, readable scales for Logistic Regression.
    shap_path = study / "shap_importance.csv"
    if shap_path.exists():
        plot_tier_study(fits, pd.read_csv(shap_path), out)

    def mean_std(metric: str) -> tuple[np.ndarray, np.ndarray]:
        grouped = fits.groupby("tier")[metric]
        means = grouped.mean().reindex(tiers).to_numpy()
        stds = grouped.std(ddof=1).fillna(0).reindex(tiers).to_numpy()
        return means, stds

    def line(ax, metric: str, label: str, color: str, x: np.ndarray) -> None:
        mean, sd = mean_std(metric)
        ax.errorbar(x, mean, yerr=sd, marker="o", markersize=6, linewidth=2,
                    capsize=3.5, elinewidth=1.5, color=color, label=label)

    x = np.arange(len(tiers))
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={"width_ratios": [1.45, 1]})
    ax = axes[0]
    line(ax, "accuracy", "Accuracy", BLUE, x)
    line(ax, "f1", "Macro F1", ORANGE, x)
    ax.set_title("Closed-set performance", fontsize=13, fontweight="bold")
    ax.set_ylabel("Score")
    ax.set_ylim(0.69, 1.005)
    ax.set_xticks(x, [str(t) for t in tiers])
    ax.set_xlabel("Features kept (tier)")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="lower left")
    ax = axes[1]
    line(ax, "false_positive_rate", "Normal flows called attack", ORANGE, x)
    ax.set_title("False positives", fontsize=13, fontweight="bold")
    ax.set_ylabel("False-positive rate")
    ax.set_ylim(0, max(0.06, float(fits["false_positive_rate"].max()) * 1.15))
    ax.set_xticks(x, [str(t) for t in tiers])
    ax.set_xlabel("Features kept (tier)")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper left")
    fig.suptitle(f"Logistic Regression — mean ± SD over {len(seeds)} seeds", fontsize=15, fontweight="bold")
    fig.tight_layout()
    save(fig, out, "feature_set_metrics.png")

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={"width_ratios": [1.45, 1]})
    ax = axes[0]
    line(ax, "unknown_detection_rate", "Zero-day detection rate", BLUE, x)
    line(ax, "unknown_auroc", "Zero-day AUROC", DARK, x)
    ax.set_title("Held-out zero-day detection", fontsize=13, fontweight="bold")
    ax.set_ylabel("Rate / AUROC")
    ax.set_ylim(0, 1.02)
    ax.set_xticks(x, [str(t) for t in tiers])
    ax.set_xlabel("Features kept (tier)")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="lower left")
    ax = axes[1]
    line(ax, "false_unknown_alarm_rate", "Known test flows flagged Unknown", ORANGE, x)
    ax.set_title("Known-flow rejection", fontsize=13, fontweight="bold")
    ax.set_ylabel("False-Unknown alarm rate")
    ax.set_ylim(0, max(0.08, float(fits["false_unknown_alarm_rate"].max()) * 1.2))
    ax.set_xticks(x, [str(t) for t in tiers])
    ax.set_xlabel("Features kept (tier)")
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper left")
    fig.suptitle(f"Logistic Regression — open-set results; threshold fixed on {calibration} validation flows",
                 fontsize=14, fontweight="bold")
    fig.tight_layout()
    save(fig, out, "open_set_detection.png")

    def cm_for(tier: int, current_seed: int) -> np.ndarray:
        part = confusion[(confusion["tier"] == tier) & (confusion["seed"] == current_seed)]
        matrix = part.pivot_table(index="true", columns="pred", values="count", aggfunc="sum", fill_value=0)
        return matrix.reindex(index=classes, columns=classes, fill_value=0).to_numpy(dtype=int)

    def plot_confusion(tier: int, mean_mode: bool) -> None:
        matrices = [cm_for(tier, current_seed) for current_seed in seeds]
        if mean_mode:
            normalized = np.stack([100 * matrix / np.maximum(matrix.sum(axis=1, keepdims=True), 1)
                                   for matrix in matrices])
            values = normalized.mean(axis=0)
            spread = normalized.std(axis=0, ddof=1) if len(seeds) > 1 else np.zeros_like(values)
            support = np.rint(np.mean([matrix.sum(axis=1) for matrix in matrices], axis=0)).astype(int)
            filename = f"confusion_mean{len(seeds)}seeds_A_decorr_{tier}f.png"
            title = f"Logistic Regression — {tier} features\nMean of {len(seeds)} seeds (row-normalized %, mean ± SD)"
            raw = None
        else:
            raw = cm_for(tier, seed)
            values = 100 * raw / np.maximum(raw.sum(axis=1, keepdims=True), 1)
            spread = None
            support = raw.sum(axis=1)
            filename = f"confusion_seed{seed}_A_decorr_{tier}f.png"
            title = f"Logistic Regression — {tier} features, seed {seed}\nCount and row share of the true class"

        indexes = [classes.index(c) for c in display_classes]
        values = values[np.ix_(indexes, indexes)]
        support = support[indexes]
        if spread is not None:
            spread = spread[np.ix_(indexes, indexes)]
        n = len(display_classes)
        cmap = LinearSegmentedColormap.from_list("lr_blue", ["#ffffff", "#d8e8f7", "#72a9e2", BLUE, "#0b356b"])
        fig, ax = plt.subplots(figsize=(9.5, 7.8), facecolor="#fcfcfb")
        image = ax.imshow(values, cmap=cmap, vmin=0, vmax=100, aspect="auto")
        ax.set_xticks(range(n), display_classes, rotation=45, ha="right", fontsize=9)
        ax.set_yticks(range(n), [f"{c} (n={support[i]:,})" for i, c in enumerate(display_classes)], fontsize=9)
        ax.set_xlabel("Predicted label")
        ax.set_ylabel("True label")
        for spine in ax.spines.values():
            spine.set_visible(False)
        if raw is not None:
            raw = raw[np.ix_(indexes, indexes)]
        for i in range(n):
            for j in range(n):
                value = values[i, j]
                if mean_mode:
                    if value < 0.05 and spread[i, j] < 0.05:
                        continue
                    annotation = f"{value:.1f}\n±{spread[i, j]:.1f}"
                else:
                    annotation = f"{int(raw[i, j]):,}\n{value:.1f}%"
                ax.text(j, i, annotation, ha="center", va="center", fontsize=7.2,
                        color="white" if value >= 55 else "#172b43")
        for group in ("Normal", "Slow DoS"):
            if group in display_classes:
                boundary = display_classes.index(group) + 0.5
                ax.axhline(boundary, color="#1b1b1b", linewidth=2)
                ax.axvline(boundary, color="#1b1b1b", linewidth=2)
        colorbar = fig.colorbar(image, ax=ax, fraction=0.045, pad=0.04)
        colorbar.set_label("Row share: % of the true class (diagonal = recall)")
        ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
        fig.tight_layout()
        save(fig, out, filename)

    for tier in tiers:
        plot_confusion(tier, mean_mode=False)
        plot_confusion(tier, mean_mode=True)

    # Match the XGBoost ROC view: thin one-vs-rest curves, plus a bold
    # attack-vs-Normal ROC using 1-P(Normal). The bold curve is the exact
    # transformation of the saved Normal-vs-rest curve; the listed AUC is exact.
    for tier in tiers:
        row = fits[(fits["tier"] == tier) & (fits["seed"] == seed)].iloc[0]
        fig, ax = plt.subplots(figsize=(9, 7.5), facecolor="#fcfcfb")
        for i, cls in enumerate(classes):
            key = f"A_decorr|{tier}|{cls}"
            fpr = curves.get(f"{key}|roc_fpr")
            tpr = curves.get(f"{key}|roc_tpr")
            if fpr is None or tpr is None:
                continue
            ax.plot(fpr, tpr, color=PALETTE[i % len(PALETTE)], linewidth=1.5,
                    label=f"{cls} (AUC={row['roc_auc_' + cls]:.3f})")

        normal_key = f"A_decorr|{tier}|Normal"
        normal_fpr = np.asarray(curves[f"{normal_key}|roc_fpr"], dtype=float)
        normal_tpr = np.asarray(curves[f"{normal_key}|roc_tpr"], dtype=float)
        attack_fpr, attack_tpr = 1.0 - normal_tpr, 1.0 - normal_fpr
        order = np.argsort(attack_fpr, kind="stable")
        ax.plot(attack_fpr[order], attack_tpr[order], color="black", linewidth=3.5,
                label=f"Attack vs Normal, score 1 - P(Normal) (AUC={row['roc_auc_attack_vs_normal']:.3f})")
        ax.plot([0, 1], [0, 1], linestyle="--", color="#bcbcb5", linewidth=1, label="Chance")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("False-positive rate")
        ax.set_ylabel("True-positive rate")
        ax.grid(axis="y", color="#deded9")
        ax.set_title(
            f"Logistic Regression, {max(tiers)}-feature pool, tier {tier}: ROC curves\n"
            f"bold: attack vs Normal (AUC={row['roc_auc_attack_vs_normal']:.3f}); "
            f"thin: one-vs-rest, macro AUC={row['roc_auc_macro']:.3f}",
            fontsize=13, fontweight="bold"
        )
        ax.legend(frameon=False, loc="lower right", fontsize=8)
        fig.tight_layout()
        save(fig, out, f"roc_curve_{tier}f_slow_dos.png")

    for tier in tiers:
        row = fits[(fits["tier"] == tier) & (fits["seed"] == seed)].iloc[0]
        cm = cm_for(tier, seed)
        fig, (roc, pr) = plt.subplots(1, 2, figsize=(14, 6.6), facecolor="#fcfcfb")
        for i, cls in enumerate(classes):
            color = PALETTE[i % len(PALETTE)]
            tag = f"A_decorr|{tier}|{cls}"
            fpr = curves.get(f"{tag}|roc_fpr")
            tpr = curves.get(f"{tag}|roc_tpr")
            recall = curves.get(f"{tag}|pr_recall")
            precision = curves.get(f"{tag}|pr_precision")
            if fpr is None or tpr is None or recall is None or precision is None:
                continue
            tp = cm[i, i]
            fp = cm[:, i].sum() - tp
            fn = cm[i, :].sum() - tp
            tn = cm.sum() - tp - fp - fn
            r = tp / max(tp + fn, 1)
            p = tp / max(tp + fp, 1)
            roc.plot(fpr, tpr, color=color, linewidth=1.8, label=f"{cls} (AUC {row['roc_auc_' + cls]:.4f})")
            roc.scatter([fp / max(fp + tn, 1)], [r], color=color, s=48, edgecolor="black", linewidth=0.7, zorder=5)
            pr.plot(recall, precision, color=color, linewidth=1.8, label=f"{cls} (AP {row['pr_auc_' + cls]:.3f})")
            pr.scatter([r], [p], color=color, s=48, edgecolor="black", linewidth=0.7, zorder=5)
        roc.plot([0, 1], [0, 1], "--", color="#888888", linewidth=1, label="Chance")
        roc.set_xscale("symlog", linthresh=1e-3)
        for axis, xlabel, ylabel, title in (
            (roc, "False-positive rate (symlog scale)", "True-positive rate", "ROC, one-vs-rest"),
            (pr, "Recall", "Precision", "Precision-recall, one-vs-rest"),
        ):
            axis.set_xlabel(xlabel)
            axis.set_ylabel(ylabel)
            axis.set_title(title, fontsize=12, fontweight="bold")
            axis.set_xlim(left=0)
            axis.set_ylim(0, 1.05)
            axis.grid(True, alpha=0.6)
        roc.legend(frameon=False, fontsize=7.4, loc="lower right")
        pr.legend(frameon=False, fontsize=7.4, loc="lower left")
        fig.suptitle(f"Logistic Regression — {tier} features — seed {seed}\nKnown test flows; dots show the argmax decision",
                     fontsize=13, fontweight="bold")
        fig.tight_layout()
        save(fig, out, f"roc_pr_seed{seed}_A_decorr_{tier}f.png")

    metric_columns = [
        ("accuracy", "accuracy"),
        ("f1", "macro_f1"),
        ("false_positive_rate", "normal_false_positive_rate"),
        ("detection_rate", "attack_detection_rate"),
        ("roc_auc_macro", "macro_roc_auc"),
        ("pr_auc_macro", "macro_average_precision"),
        ("unknown_detection_rate", "zero_day_detection_rate"),
        ("unknown_auroc", "zero_day_auroc"),
        ("false_unknown_alarm_rate", "false_unknown_alarm_rate_known_test"),
        ("false_unknown_alarm_rate_val", "false_unknown_alarm_rate_all_known_validation"),
        ("calibration_false_unknown_alarm_rate_val", "false_unknown_alarm_rate_calibration_validation"),
    ]
    rows = []
    for tier in tiers:
        group = fits[fits["tier"] == tier]
        result = {"feature_tier": tier, "n_seeds": int(group["seed"].nunique())}
        for source, label in metric_columns:
            result[f"{label}_mean"] = float(group[source].mean())
            result[f"{label}_sd"] = float(group[source].std(ddof=1)) if len(group) > 1 else 0.0
        rows.append(result)
    pd.DataFrame(rows).to_csv(out / "metrics_by_tier.csv", index=False, float_format="%.6f")
    shutil.copy2(study / "fits.csv", out / "fit_metrics.csv")
    report = study / "RESULTS.md"
    if report.exists():
        shutil.copy2(report, out / "RESULTS.md")

    readme = f"""# Logistic Regression results and plots

Source run: {study.relative_to(root) if study.is_relative_to(root) else study}. It contains {len(fits)} ranked LR fits across {len(seeds)} seeds ({', '.join(map(str, seeds))}) and feature tiers {', '.join(map(str, tiers))}. It uses the fixed temporal split; test hash {manifest.get('test_hash')}.

The run uses open-set calibration {calibration}: a {target_rate:.0%} quantile of max-class confidence on the configured validation calibration population. The threshold is fixed before test and held-out zero-day scoring.

## Metric definitions

- Accuracy: correct known-class predictions divided by all known test flows.
- Macro F1: unweighted mean of per-class F1 across known classes.
- Normal false-positive rate: true Normal flows predicted as any attack divided by all true Normal test flows.
- Attack detection rate: true attacks predicted as any attack divided by all true attack test flows.
- Macro ROC AUC: unweighted average of one-vs-rest ROC AUCs on known test flows.
- Macro average precision: unweighted average of one-vs-rest average precision scores on known test flows.
- Zero-day detection rate: held-out zero-day flows flagged Unknown divided by all held-out zero-day flows.
- Zero-day AUROC: ability of max-class confidence to rank known flows above held-out zero-day flows.
- False-Unknown alarm rate: known test flows flagged Unknown divided by all known test flows. This is separate from the Normal false-positive rate.

Tier curves show mean ± sample SD over seeds. The seed-specific ROC/PR and count confusion charts use seed {seed}. Mean confusion charts show row-normalized class percentages as mean ± sample SD; their y labels include test support. Confusion matrices are closed-set predictions over known classes. Zero-day routing is reported separately.

The single-panel ROC files match the XGBoost curve definition: thin one-vs-rest class curves and a bold attack-vs-Normal curve using score 1 - P(Normal). The class curves are thinned for display; AUC values come from the full test probabilities.

## Files

- feature_set_metrics.png: closed-set accuracy, macro F1, and Normal false-positive rate by tier.
- open_set_detection.png: zero-day detection, zero-day AUROC, and known-flow false-Unknown alarms.
- roc_curve_<tier>f_slow_dos.png: XGBoost-style ROC comparison for each tier.
- roc_pr_seed{seed}_A_decorr_<tier>f.png: one-vs-rest ROC/precision-recall with average precision, plus argmax decision markers.
- confusion_seed{seed}_A_decorr_<tier>f.png: seed-specific counts and row percentages with class test support.
- confusion_mean{len(seeds)}seeds_A_decorr_<tier>f.png: mean row percentages ± SD across seeds.
- fit_metrics.csv: all per-fit metrics and recorded split hashes.
- metrics_by_tier.csv: flat per-tier means and sample SDs for each metric.
- RESULTS.md: detailed experiment report.
"""
    (out / "README.md").write_text(readme, encoding="utf-8")
    print(f"Wrote LR plots and summaries to {out}")
    print(f"Seed {seed}; tiers {tiers}; metrics summarize {len(seeds)} seeds.")


if __name__ == "__main__":
    main()
