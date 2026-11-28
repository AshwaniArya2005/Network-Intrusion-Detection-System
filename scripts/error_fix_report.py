"""Tables and figures of the error-fix experiments (pipelines/run_error_fix_experiments.py), with the pre-registered selection rule applied to the TEMPORAL VALIDATION metrics only.

    python scripts/error_fix_report.py

Every candidate is compared with `base` (the baseline trained on the same fit part, same seed) PAIRED by seed. Selection (see PREREGISTRATION.md):
  Track S (slow DoS)  qualifies if, on the validation part, the mean paired change of the mean Slowhttptest/Slowloris F1 is >= +0.02 and positive in >= 4 of 5 seeds, while the Normal
                      false-positive rate does not rise by more than 0.001 and the macro F1 of the other classes does not fall by more than 0.005.
  Track P (Normal -> Portscan)  qualifies if the validation Normal -> Portscan rate falls by >= 20% (relative) and is lower in >= 4 of 5 seeds, while Portscan recall does not fall by more
                      than 0.005 and the macro F1 of the other classes does not fall by more than 0.005.
  Guard               a candidate whose mean zero-day detection on the test split falls by more than 0.05 (absolute) against `base` is rejected (this guard looks at the held-out zero-day flows,
                      as a reject-only check; reported explicitly).
Test-split results of ALL candidates are reported afterwards, labelled as such; they never enter the selection.
Outputs: results/experiments/error_analysis_v1/fixes/{RESULTS_FIXES.md, paired_validation.csv, paired_test.csv, qualification.csv, validation_realism.csv, figures/*.png}
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from src.utils.config_loader import resolve_path  # noqa: E402

OUT = resolve_path("results/experiments/error_analysis_v1/fixes")
SH, SL = "DoS Slowhttptest", "DoS Slowloris"
KEY = ["recall_Portscan", "slow_f1_mean", f"recall_{SH}", f"precision_{SH}", f"recall_{SL}", f"precision_{SL}", "normal_to_portscan", "normal_fpr", "others_macro_f1", "macro_f1", "sh_to_normal", "sl_to_sh", "sh_to_sl"]
OPEN = ["zero_day_detection", "zero_day_auroc", "false_unknown_test"]


def paired(a: np.ndarray, b: np.ndarray) -> dict:
    d, n = a - b, len(a)
    out = {"n": n, "mean_candidate": a.mean(), "mean_base": b.mean(), "mean_diff": d.mean(), "seeds_higher": int((d > 0).sum()), "seeds_lower": int((d < 0).sum())}
    if n >= 2:
        sd = d.std(ddof=1)
        half = stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)
        out.update(ci95_low=d.mean() - half, ci95_high=d.mean() + half, cohens_dz=d.mean() / sd if sd > 0 else (0.0 if d.mean() == 0 else np.inf * np.sign(d.mean())))
    return out


def final_vs_pilot(file: str = "final_results.csv", label: str = "drift_stable", out_name: str = "final_vs_pilot.csv") -> pd.DataFrame | None:
    """The drift-stable feature set trained exactly like the pilot (same training part, same block-validation threshold) against the pilot's recorded arm A / 58-feature results of the same seeds."""
    path = OUT / file
    if not path.exists():
        return None
    fin = pd.read_csv(path).set_index("seed")
    pilot_dir = resolve_path("results/experiments/feature_reduction_v1")
    pil = pd.read_csv(pilot_dir / "fits.csv", keep_default_na=False, na_values=[""])
    pil = pil[(pil.arm == "A_decorr") & (pil.method == "ranked") & (pil.tier == 58)].set_index("seed").loc[fin.index]
    conf = pd.read_csv(pilot_dir / "confusion_long.csv", keep_default_na=False, na_values=[""])
    conf = conf[(conf.arm == "A_decorr") & (conf.method == "ranked") & (conf.tier == 58)]
    n2p = conf[conf.true == "Normal"].pivot_table(index="seed", columns="pred", values="count", aggfunc="sum", fill_value=0)
    pil["normal_to_portscan"] = (n2p["Portscan"] / n2p.sum(axis=1)).loc[fin.index]
    classes = sorted(c[len("recall_"):] for c in pil.columns if c.startswith("recall_"))
    pairs = [("accuracy", "accuracy", "test_accuracy"), ("macro F1", "f1", "test_macro_f1"), ("Normal false-positive rate", "false_positive_rate", "test_normal_fpr"), ("Normal -> Portscan", "normal_to_portscan", "test_normal_to_portscan")]
    for c in classes:
        pairs += [(f"recall {c}", f"recall_{c}", f"test_recall_{c}"), (f"precision {c}", f"precision_{c}", f"test_precision_{c}"), (f"F1 {c}", f"f1_{c}", f"test_f1_{c}")]
    pairs += [("zero-day detection", "unknown_detection_rate", "zero_day_detection"), ("zero-day AUROC", "unknown_auroc", "zero_day_auroc"), ("false-Unknown on known test flows", "false_unknown_alarm_rate", "false_unknown_test")]
    rows = []
    for metric_label, pc, fc in pairs:
        d = paired(fin[fc].to_numpy(), pil[pc].to_numpy())
        rows.append({"metric": metric_label, "pilot_A58_mean": d["mean_base"], "pilot_std": pil[pc].std(ddof=1), f"{label}_mean": d["mean_candidate"], f"{label}_std": fin[fc].std(ddof=1), "mean_diff": d["mean_diff"],
                     "ci95_low": d.get("ci95_low"), "ci95_high": d.get("ci95_high"), "cohens_dz": d.get("cohens_dz"), "seeds_higher": d["seeds_higher"], "seeds_lower": d["seeds_lower"]})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / out_name, index=False)
    return out


def main() -> None:
    res = pd.read_csv(OUT / "fix_results.csv")
    figs = OUT / "figures"
    figs.mkdir(exist_ok=True)
    cands = [c for c in res.candidate.unique() if c != "base"]
    base = res[res.candidate == "base"].set_index("seed")

    # ---- validation realism: does the temporal validation part show the errors the test split shows?
    real = []
    for m in ("slow_f1_mean", f"recall_{SH}", f"precision_{SH}", f"recall_{SL}", f"precision_{SL}", "normal_to_portscan", "normal_fpr", "sh_to_normal", "sl_to_sh"):
        real.append({"metric": m, "temporal_validation_mean": base[f"val_{m}"].mean(), "temporal_validation_std": base[f"val_{m}"].std(ddof=1), "test_mean": base[f"test_{m}"].mean(), "test_std": base[f"test_{m}"].std(ddof=1)})
    real = pd.DataFrame(real)
    real.to_csv(OUT / "validation_realism.csv", index=False)

    def table(prefix, metrics):
        rows = []
        for c in cands:
            cur = res[res.candidate == c].set_index("seed")
            seeds = cur.index.intersection(base.index)
            for m in metrics:
                col = m if m in OPEN else f"{prefix}{m}"
                rows.append({"candidate": c, "metric": m, **paired(cur.loc[seeds, col].to_numpy(), base.loc[seeds, col].to_numpy())})
        return pd.DataFrame(rows)

    pv, pt = table("val_", KEY), table("test_", KEY + OPEN)
    pv.to_csv(OUT / "paired_validation.csv", index=False)
    pt.to_csv(OUT / "paired_test.csv", index=False)

    # ---- pre-registered selection on VALIDATION metrics (+ the zero-day guard on test)
    q = []
    for c in cands:
        g = pv[pv.candidate == c].set_index("metric")
        z = pt[(pt.candidate == c) & (pt.metric == "zero_day_detection")].iloc[0]
        s_ok = g.loc["slow_f1_mean", "mean_diff"] >= 0.02 and g.loc["slow_f1_mean", "seeds_higher"] >= 4 and g.loc["normal_fpr", "mean_diff"] <= 0.001 and g.loc["others_macro_f1", "mean_diff"] >= -0.005
        rel = -g.loc["normal_to_portscan", "mean_diff"] / max(g.loc["normal_to_portscan", "mean_base"], 1e-12)
        p_ok = rel >= 0.20 and g.loc["normal_to_portscan", "seeds_lower"] >= 4 and g.loc["recall_Portscan", "mean_diff"] >= -0.005 and g.loc["others_macro_f1", "mean_diff"] >= -0.005
        guard = z["mean_diff"] >= -0.05
        q.append({"candidate": c, "val_slow_f1_change": g.loc["slow_f1_mean", "mean_diff"], "val_slow_f1_seeds_higher": int(g.loc["slow_f1_mean", "seeds_higher"]), "val_normal_fpr_change": g.loc["normal_fpr", "mean_diff"],
                  "val_others_macro_f1_change": g.loc["others_macro_f1", "mean_diff"], "val_normal_to_portscan_relative_reduction": rel, "val_normal_to_portscan_seeds_lower": int(g.loc["normal_to_portscan", "seeds_lower"]), "val_portscan_recall_change": g.loc["recall_Portscan", "mean_diff"],
                  "test_zero_day_detection_change": z["mean_diff"], "qualifies_track_S": bool(s_ok and guard), "qualifies_track_P": bool(p_ok and guard), "guard_zero_day_ok": bool(guard)})
    qual = pd.DataFrame(q)
    qual.to_csv(OUT / "qualification.csv", index=False)

    # ---- figures
    for name, df, title in (("validation", pv, "TEMPORAL VALIDATION (used for selection)"), ("test", pt, "TEST split (reported afterwards, not used for selection)")):
        fig, axes = plt.subplots(1, 3, figsize=(18, 4.6), facecolor="#fcfcfb")
        for ax, (m, lab) in zip(axes, (("slow_f1_mean", "mean F1 of Slowhttptest and Slowloris (higher better)"), ("normal_to_portscan", "Normal -> Portscan rate (lower better)"), ("others_macro_f1", "macro F1 of the other classes"))):
            d = df[df.metric == m].set_index("candidate").loc[cands]
            ax.barh(range(len(d)), d.mean_diff, color=["#1baf7a" if (v > 0) == (m != "normal_to_portscan") else "#e34948" for v in d.mean_diff])
            if "ci95_low" in d:
                ax.errorbar(d.mean_diff, range(len(d)), xerr=[d.mean_diff - d.ci95_low, d.ci95_high - d.mean_diff], fmt="none", ecolor="black", capsize=3)
            ax.axvline(0, color="black", linewidth=0.8)
            ax.set_yticks(range(len(d)))
            ax.set_yticklabels(d.index, fontsize=8)
            ax.set_title(lab, fontsize=9, fontweight="bold")
            ax.set_xlabel("change against base (paired by seed, 95% interval)")
        fig.suptitle(title, fontsize=11)
        fig.tight_layout()
        fig.savefig(figs / f"paired_changes_{name}.png", dpi=140)
        plt.close(fig)

    # ---- markdown
    def fmt(df, cols, f="{:.4f}"):
        lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        for _, r in df.iterrows():
            lines.append("| " + " | ".join(f.format(r[c]) if isinstance(r[c], (float, np.floating)) else str(r[c]) for c in cols) + " |")
        return "\n".join(lines)

    def wide(prefix, metrics, which):
        rows = []
        for c in ["base"] + cands:
            cur = res[res.candidate == c].set_index("seed")
            row = {"candidate": c, "seeds": len(cur)}
            for m in metrics:
                col = m if m in OPEN else f"{prefix}{m}"
                row[m] = f"{cur[col].mean():.4f}±{cur[col].std(ddof=1):.4f}" if len(cur) > 1 else f"{cur[col].mean():.4f}"
            rows.append(row)
        return pd.DataFrame(rows)

    show = ["slow_f1_mean", f"recall_{SH}", f"precision_{SH}", f"recall_{SL}", f"precision_{SL}", "normal_to_portscan", "normal_fpr", "others_macro_f1"]
    md = ["# Error-fix experiments: results", "", "Candidates are compared with `base` (the baseline trained on the same fit part), paired by seed. Mean ± std over seeds. The selection uses the temporal validation tables only; "
          "the test tables are reported afterwards.", "", "## 1. Does the temporal validation part show the baseline's errors?", "", fmt(real, list(real.columns)), "",
          "## 2. Temporal validation results (selection)", "", fmt(wide("val_", show, "val"), ["candidate", "seeds", *show]), "", "### Paired changes against base (validation)", "",
          fmt(pv[pv.metric.isin(["slow_f1_mean", "normal_to_portscan", "normal_fpr", "others_macro_f1"])], ["candidate", "metric", "mean_base", "mean_candidate", "mean_diff", "ci95_low", "ci95_high", "cohens_dz", "seeds_higher", "seeds_lower"]), "",
          "## 3. Pre-registered qualification (validation metrics + zero-day guard)", "", fmt(qual, list(qual.columns)), "",
          "## 4. Test-split results of every candidate (reported, not used for selection)", "", fmt(wide("test_", show + OPEN, "test"), ["candidate", "seeds", *show, *OPEN]), "", "### Paired changes against base (test)", "",
          fmt(pt[pt.metric.isin(["slow_f1_mean", "normal_to_portscan", "normal_fpr", "others_macro_f1", "zero_day_detection", "false_unknown_test"])], ["candidate", "metric", "mean_base", "mean_candidate", "mean_diff", "ci95_low", "ci95_high", "cohens_dz", "seeds_higher", "seeds_lower"]), ""]
    for file, label, out_name, title in (("final_results.csv", "drift_stable", "final_vs_pilot.csv", "5. Like-for-like against the frozen pilot (arm A, 58 features): drift-stable features, same training part, same block-validation threshold"),
                                         ("final_rule_results.csv", "stable_plus_rule", "final_rule_vs_pilot.csv", "6. As 5, plus the Portscan threshold rule (threshold tuned per seed on the temporal validation part of the fit-part protocol, transferred unchanged)")):
        fv = final_vs_pilot(file, label, out_name)
        if fv is not None:
            md += [f"## {title}", "", fmt(fv, ["metric", "pilot_A58_mean", "pilot_std", f"{label}_mean", f"{label}_std", "mean_diff", "ci95_low", "ci95_high", "cohens_dz", "seeds_higher", "seeds_lower"]), ""]
    (OUT / "RESULTS_FIXES.md").write_text("\n".join(md), encoding="utf-8")
    print(qual[["candidate", "qualifies_track_S", "qualifies_track_P", "guard_zero_day_ok"]].to_string(index=False))


if __name__ == "__main__":
    main()
