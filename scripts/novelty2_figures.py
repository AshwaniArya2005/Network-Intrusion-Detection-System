"""Figures of the novelty-2 studies on the reference model (SHAP faithfulness, narrative audit, remediation coherence).

    python scripts/novelty2_figures.py [--metrics-dir results/experiments/phase4/metrics/xgboost] [--out-dir results/experiments/phase4/figures]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, GREY, GREEN = "#2b6cb0", "#dd6b20", "#a0aec0", "#2f855a"
POOL = "58f"


def clean(ax) -> None:
    ax.spines[["top", "right"]].set_visible(False)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--metrics-dir", default="results/experiments/phase4/metrics/xgboost")
    ap.add_argument("--out-dir", default="results/experiments/phase4/figures")
    args = ap.parse_args()
    m, out = Path(args.metrics_dir), Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    runs = pd.read_csv(m / f"xai_faithfulness_{POOL}_runs.csv")

    # 1. deletion curves
    whole = runs[(runs["tier"] == runs["n_features"]) & (runs["source"] == "test") & (runs["stratum"] == "all") & (runs["baseline"] == "median") & runs["method"].isin(["top", "random", "least"])]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for method, color, label in (("top", BLUE, "remove the top-SHAP features"), ("random", GREY, "remove random features"), ("least", ORANGE, "remove the least important features")):
        g = whole[whole["method"] == method].groupby("k")["mean_drop"].agg(["mean", "std"]).reset_index()
        ax.plot(g["k"], g["mean"], "-o", color=color, label=label)
        ax.fill_between(g["k"], g["mean"] - g["std"], g["mean"] + g["std"], color=color, alpha=0.2)
    ax.set_xlabel("number of features replaced by the training median (k)")
    ax.set_ylabel("drop in the predicted-class probability")
    ax.set_title("SHAP deletion faithfulness, reference model (58 features)\ntest flows, 5 seeds (band = std)", fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    clean(ax)
    fig.tight_layout()
    fig.savefig(out / "faithfulness_deletion_curves.png", dpi=150)
    plt.close(fig)

    # 2. primary metric per predicted class
    prim = runs[(runs["tier"] == runs["n_features"]) & (runs["source"] == "test") & (runs["method"] == "top_minus_random") & (runs["baseline"] == "median") & (runs["k"] == 5) & (runs["stratum"] != "all")]
    g = prim.groupby("stratum")["mean_drop"].agg(["mean", "std"]).sort_values("mean")
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.barh(g.index, g["mean"], xerr=g["std"], color=[ORANGE if v < 0.5 else BLUE for v in g["mean"]], capsize=2)
    ax.axvline(0.05, color="black", ls=":", lw=1)
    ax.text(0.06, -0.55, "declared minimum 0.05", fontsize=7)
    ax.set_xlabel("probability drop: top-5 SHAP removal minus random removal")
    ax.set_title("Faithfulness per predicted class (test flows, mean ± std over seeds)", fontsize=10)
    clean(ax)
    fig.tight_layout()
    fig.savefig(out / "faithfulness_per_class.png", dpi=150)
    plt.close(fig)

    # 3. narrative audit
    s = pd.read_csv(m / f"xai_audit_{POOL}_summary.csv")
    allrows = s[s["stratum"] == "all"]
    checks = [("confidence_text", "quoted confidence = model probability"), ("a_cited_in_top_k", "(a) cited features in the SHAP top 5"), ("b_cue_exact_cite", "(b) cue matches the z-score"),
              ("d_action", "(d) action matches the label"), ("e_label", "(e) no false label statement"), ("f_consistent_of_determined", "(f) cue direction agrees with SHAP-vs-value")]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2), gridspec_kw={"width_ratios": [1.1, 1]})
    vals = [allrows[c].mean() for c, _ in checks]
    axes[0].barh([n for _, n in checks][::-1], vals[::-1], color=[BLUE if v > 0.99 else ORANGE for v in vals[::-1]])
    for i, v in enumerate(vals[::-1]):
        axes[0].text(v - 0.01, i, f"{v:.3f}", va="center", ha="right", color="white", fontsize=8)
    axes[0].set_xlim(0, 1.02)
    axes[0].set_title("Narrative audit: share of checks passed", fontsize=10)
    f = s[s["stratum"] != "all"].groupby("stratum")["f_consistent_of_determined"].mean().sort_values()
    axes[1].barh(f.index, f.values, color=[ORANGE if v < 0.9 else BLUE for v in f.values])
    axes[1].set_xlim(0, 1.02)
    axes[1].set_title("(f) directional consistency per predicted class", fontsize=10)
    for ax in axes:
        clean(ax)
    fig.tight_layout()
    fig.savefig(out / "narrative_audit.png", dpi=150)
    plt.close(fig)

    # 4. remediation coherence
    rc = pd.read_csv(m / f"remediation_consistency_{POOL}.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2), sharey=True)
    y = np.arange(len(rc))
    for ax, (col, ch, title) in zip(axes, (("supported", "chance", "declared: at least one cited feature in a justifying family"),
                                           ("top1_supported", "top1_chance", "exploratory: the top reason is in a justifying family"))):
        ax.barh(y + 0.2, rc[col], 0.4, color=BLUE, label="observed")
        ax.barh(y - 0.2, rc[ch], 0.4, color=GREY, label="chance (same number of random features)")
        ax.set_yticks(y, rc["class"])
        ax.set_xlim(0, 1.05)
        ax.set_title(title, fontsize=9)
        clean(ax)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=8, loc="lower center", ncol=2)
    fig.suptitle("Is the remediation advice backed by the features the model used? (mapping declared in advance; a domain assumption)", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out / "remediation_coherence.png", dpi=150)
    plt.close(fig)
    # 5. open-set rotation (each known attack class held out in turn)
    rot_path = m / "open_set_step2_83f.csv"
    if rot_path.exists():
        r = pd.read_csv(rot_path)
        r = r[(r["score"] == "msp")].sort_values("detection_mean")
        fig, ax = plt.subplots(figsize=(7.5, 4.4))
        ax.barh(r["held_out"], r["detection_mean"], xerr=r["detection_std"], color=BLUE, capsize=2, label="detection at the 5% threshold")
        ax.plot(r["unknown_auroc_mean"], r["held_out"], "D", color=ORANGE, label="AUROC (known vs held-out class)")
        ax.set_xlim(0, 1.05)
        ax.set_xlabel("held-out class flagged Unknown (mean ± std over 5 seeds)")
        ax.set_title("Open-set rotation: each known class held out of training", fontsize=10)
        ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
        clean(ax)
        fig.tight_layout()
        fig.savefig(out / "open_set_rotation.png", dpi=150)
        plt.close(fig)
    print("wrote", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main()
