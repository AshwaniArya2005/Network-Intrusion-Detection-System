"""Tables, the pre-registered verdict and figures of the global vs class-aware open-set threshold experiment.

    python scripts/open_set_thresholds_report.py [--dir results/experiments/open_set_thresholds_v1]

Reads per_class.csv, overall.csv, thresholds.csv, integrity.csv (pipelines/run_open_set_thresholds.py) and writes RESULTS.md, tables/*.csv and figures/*.png into the same folder.
The criteria of the verdict are those of PREREGISTRATION.md; the report states them and the numbers, it does not select a rule.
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
from scipy import stats

RARE = ["DoS Slowhttptest", "SSH-Patator", "DoS Slowloris"]
PREREG_Q, A, B = 0.05, "A_global", "B_class"
CRITERIA = {"rare_drop": 0.20, "max_detection_loss": 0.05, "max_false_unknown_rise": 0.02, "max_auroc_loss": 0.02}
BLUE, ORANGE, GREY = "#2b6cb0", "#dd6b20", "#718096"


def md(df: pd.DataFrame) -> str:
    """A GitHub markdown table (no extra dependency)."""
    cell = lambda v: f"{v:.4g}" if isinstance(v, float) and abs(v) < 1 and v not in (0.0,) and len(f"{v:.4g}") < 8 else (f"{v:.5g}" if isinstance(v, float) else str(v))  # noqa: E731
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def ms(x: pd.Series) -> str:
    return f"{x.mean():.3f} ± {x.std(ddof=1):.3f}" if len(x) > 1 else f"{x.mean():.3f}"


def paired(a: pd.Series, b: pd.Series) -> tuple[float, float, float]:
    """mean of b - a over seeds and its 95% t-interval (n = 5)."""
    d = (b.to_numpy() - a.to_numpy())
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(len(d))
    lo, hi = stats.t.interval(0.95, len(d) - 1, loc=m, scale=se) if se > 0 else (m, m)
    return float(m), float(lo), float(hi)


def fmt_d(t: tuple[float, float, float]) -> str:
    return f"{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]"


def at(df: pd.DataFrame, rule: str, q: float = PREREG_Q) -> pd.DataFrame:
    return df[(df["rule"] == rule) & np.isclose(df["param"], q)].sort_values("seed").set_index("seed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="results/experiments/open_set_thresholds_v1")
    d = Path(ap.parse_args().dir)
    pc, ov, th, ig = (pd.read_csv(d / f) for f in ("per_class.csv", "overall.csv", "thresholds.csv", "integrity.csv"))
    (d / "tables").mkdir(exist_ok=True)
    (d / "figures").mkdir(exist_ok=True)
    seeds = sorted(ig["seed"])
    families = [c[3:] for c in ov.columns if c.startswith("zd_") and c not in ("zd_auroc", "zd_pr_auc")]
    out = ["# Global vs class-aware open-set thresholds: results", "",
           f"Protocol: `PREREGISTRATION.md` (committed before the run). Reference model, seeds {seeds}, temporal test split (440,580 known flows), 879 zero-day flows. "
           "**A** = the pilot's global rule, **B** = class-aware rule (per predicted class, 5% validation quantile, global fallback below 50 validation flows). Mean ± std over seeds; "
           "differences are B − A, paired by seed, with a 95% t-interval (n = 5). Thresholds were computed from validation data only.", ""]

    # ---- integrity
    ig_ok = ig[["threshold_equals_pipeline", "test_hash_equals_pilot", "unknown_hash_equals_pilot"]].all().all()
    out += ["## 1. Integrity", "", f"Every seed's refit equals the pilot's fit (accuracy / macro F1 within 1.5e-4, same global threshold, same test and zero-day set hashes): **{'yes' if ig_ok else 'NO'}** "
            f"(seeds {seeds}).", "", md(ig[["seed", "accuracy", "pilot_accuracy", "f1", "pilot_f1", "global_threshold_q05", "pilot_threshold"]]), ""]

    # ---- headline
    a_o, b_o = at(ov, A), at(ov, B)
    cols = [("false_unknown_val", "false-Unknown (validation)"), ("false_unknown_known_test", "false-Unknown on known test flows"), ("zero_day_detection", "zero-day detection"),
            *[(f"zd_{f}", f"detection {f}") for f in families], ("zd_auroc", "zero-day AUROC"), ("zd_pr_auc", "zero-day PR-AUC"), ("unknown_precision", "precision of Unknown"),
            ("closed_macro_f1", "closed-set macro F1 (no rejection)"), ("open_macro_f1", "open-set macro F1 (with rejection)"), ("open_accuracy", "open-set accuracy"),
            ("closed_auroc_macro_ovr", "closed-set macro AUROC (OvR)"), ("closed_pr_auc_macro", "closed-set macro PR-AUC")]
    rows = [{"metric": label, "A global": ms(a_o[c]), "B class-aware": ms(b_o[c]), "B − A (95% CI)": fmt_d(paired(a_o[c], b_o[c]))} for c, label in cols]
    pd.DataFrame(rows).to_csv(d / "tables" / "headline.csv", index=False)
    out += ["## 2. Headline, pre-registered setting (q = 5%)", "", md(pd.DataFrame(rows)), "",
            "The closed-set rows do not depend on the rule (argmax); the open-set rows count a rejected known flow as a miss and an accepted zero-day flow against the class it is accepted as.", ""]

    # ---- per class
    classes = sorted(pc["class"].unique())
    pa, pb = (at(pc, r) for r in (A, B))
    rows = []
    for c in classes:
        a, b = pa[pa["class"] == c], pb[pb["class"] == c]
        rows.append({"class": c, "n_test": int(a["n_test"].iloc[0]), "false-Unknown A": ms(a["false_unknown"]), "false-Unknown B": ms(b["false_unknown"]),
                     "B − A (95% CI)": fmt_d(paired(a["false_unknown"], b["false_unknown"])),
                     "closed P / R / F1": f"{a['closed_precision'].mean():.3f} / {a['closed_recall'].mean():.3f} / {a['closed_f1'].mean():.3f}",
                     "open P / R / F1, A": f"{a['open_precision'].mean():.3f} / {a['open_recall'].mean():.3f} / {a['open_f1'].mean():.3f}",
                     "open P / R / F1, B": f"{b['open_precision'].mean():.3f} / {b['open_recall'].mean():.3f} / {b['open_f1'].mean():.3f}"})
    pd.DataFrame(rows).to_csv(d / "tables" / "per_class.csv", index=False)
    out += ["## 3. Per class (q = 5%)", "", md(pd.DataFrame(rows)), "",
            "False-Unknown = share of the class's known test flows that are rejected. Open-set P / R / F1 are with rejection; closed-set P / R / F1 (argmax, no rejection) are identical for A and B.", ""]

    # ---- thresholds
    tb = th[(th["rule"] == B) & np.isclose(th["param"], PREREG_Q)]
    ta = th[(th["rule"] == A) & np.isclose(th["param"], PREREG_Q)]["threshold"]
    rows = [{"predicted class": c, "validation flows predicted (mean)": f"{g['n_validation'].mean():.0f}", "B threshold (mean ± std)": f"{g['threshold'].mean():.5f} ± {g['threshold'].std(ddof=1):.5f}",
             "from the class's own validation flows": f"{int(g['from_class_validation'].sum())} of {len(g)} seeds", "A global threshold": f"{ta.mean():.5f}"} for c, g in tb.groupby("class")]
    pd.DataFrame(rows).to_csv(d / "tables" / "thresholds.csv", index=False)
    out += ["## 4. The thresholds (q = 5%)", "", md(pd.DataFrame(rows)), ""]

    # ---- pre-registered verdict
    drops = {c: float(-paired(pa[pa["class"] == c]["false_unknown"], pb[pb["class"] == c]["false_unknown"])[0]) for c in RARE}
    det_loss = float(-paired(a_o["zero_day_detection"], b_o["zero_day_detection"])[0])
    fu_rise = float(paired(a_o["false_unknown_known_test"], b_o["false_unknown_known_test"])[0])
    auc_loss = float(-paired(a_o["zd_auroc"], b_o["zd_auroc"])[0])
    checks = [(f"(1) false-Unknown drops by >= {CRITERIA['rare_drop']:.2f} for at least two of {', '.join(RARE)}", "; ".join(f"{c}: {v:+.3f}" for c, v in drops.items()),
               sum(v >= CRITERIA["rare_drop"] for v in drops.values()) >= 2),
              (f"(2) zero-day detection falls by at most {CRITERIA['max_detection_loss']:.2f}", f"{det_loss:+.3f}", det_loss <= CRITERIA["max_detection_loss"]),
              (f"(3) overall false-Unknown on known flows rises by at most {CRITERIA['max_false_unknown_rise']:.2f}", f"{fu_rise:+.3f}", fu_rise <= CRITERIA["max_false_unknown_rise"]),
              (f"(4) zero-day AUROC falls by at most {CRITERIA['max_auroc_loss']:.2f}", f"{auc_loss:+.3f}", auc_loss <= CRITERIA["max_auroc_loss"])]
    allok = all(c[2] for c in checks)
    out += ["## 5. Pre-registered criteria (mean over seeds, B vs A)", "", "| criterion | observed (positive = better for B on (1), worse for B on (2)-(4)) | met |", "|---|---|---|",
            *[f"| {c} | {o} | {'yes' if ok else 'no'} |" for c, o, ok in checks], "",
            f"**All four met: {'yes' if allok else 'no'}.** Per PREREGISTRATION.md the class-aware rule is {'worth recommending' if allok else 'reported as a trade-off, not recommended as the default'}; "
            "the global rule stays the default either way, and neither outcome is a reason to change the frozen baseline.", ""]

    # ---- sensitivity
    sens = ov[ov["rule"].isin([A, B])]
    rare_fu = pc[pc["class"].isin(RARE)].groupby(["seed", "rule", "param"])["false_unknown"].mean().rename("false_unknown_rare_mean").reset_index()
    big_fu = pc[pc["class"].isin(["Normal", "DoS Hulk", "DDoS", "Portscan"])].groupby(["seed", "rule", "param"])["false_unknown"].mean().rename("false_unknown_large_mean").reset_index()
    sens = sens.merge(rare_fu, on=["seed", "rule", "param"]).merge(big_fu, on=["seed", "rule", "param"])
    g = sens.groupby(["rule", "param"])[["false_unknown_known_test", "false_unknown_rare_mean", "false_unknown_large_mean", "zero_day_detection", "zd_auroc"]].mean().reset_index()
    abs_ = ov[ov["rule"] == "A_abs"]
    rare_abs = pc[(pc["rule"] == "A_abs") & pc["class"].isin(RARE)].groupby(["seed", "param"])["false_unknown"].mean().rename("false_unknown_rare_mean").reset_index()
    ga = abs_.merge(rare_abs, on=["seed", "param"]).groupby("param")[["false_unknown_known_test", "false_unknown_rare_mean", "zero_day_detection"]].mean().reset_index()
    g.to_csv(d / "tables" / "sensitivity_q.csv", index=False)
    ga.to_csv(d / "tables" / "sensitivity_absolute.csv", index=False)
    show = g.rename(columns={"false_unknown_known_test": "false-Unknown (all known)", "false_unknown_rare_mean": "false-Unknown (mean of the 3 rare classes)", "false_unknown_large_mean": "false-Unknown (Normal, Hulk, DDoS, Portscan)",
                             "zero_day_detection": "zero-day detection", "zd_auroc": "zero-day AUROC", "param": "target q"})
    out += ["## 6. Sensitivity (reported, never used for selection)", "", "### 6a. Target rate q, mean over seeds", "", md(show.round(3)), "",
            "### 6b. Absolute global thresholds (rule A with a fixed number), mean over seeds", "",
            md(ga.assign(param=ga["param"].map(lambda v: f"{v:.5f}")).rename(columns={"param": "threshold", "false_unknown_known_test": "false-Unknown (all known)", "false_unknown_rare_mean": "false-Unknown (3 rare classes)", "zero_day_detection": "zero-day detection"}).round(3)), ""]

    # ---- zero-day per family at the pre-registered setting is in section 2; figures
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(len(classes))
    for k, (rule, color, label) in enumerate(((A, BLUE, "A: global threshold"), (B, ORANGE, "B: class-aware thresholds"))):
        t = (pa if rule == A else pb)
        m = [t[t["class"] == c]["false_unknown"].mean() for c in classes]
        s = [t[t["class"] == c]["false_unknown"].std(ddof=1) for c in classes]
        ax.bar(x + (k - 0.5) * 0.38, m, 0.38, yerr=s, color=color, label=label, capsize=2)
    ax.set_xticks(x, [c.replace("DoS ", "") for c in classes], rotation=30, ha="right")
    ax.set_ylabel("share of known test flows rejected as Unknown")
    ax.set_ylim(0, 1.12)
    ax.set_title(f"False-Unknown rate per class (q = 5%, mean ± std over {len(seeds)} seeds)\nzero-day detection: A {a_o['zero_day_detection'].mean():.3f}, B {b_o['zero_day_detection'].mean():.3f}", fontsize=10)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(d / "figures" / "false_unknown_per_class.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    for ax, xcol, title in ((axes[0], "false_unknown_rare_mean", "false-Unknown on Slowhttptest / SSH-Patator / Slowloris"), (axes[1], "false_unknown_known_test", "false-Unknown on all known test flows")):
        for rule, color, label in ((A, BLUE, "A global (q grid)"), (B, ORANGE, "B class-aware (q grid)")):
            s = g[g["rule"] == rule].sort_values("param")
            ax.plot(s[xcol], s["zero_day_detection"], "-o", color=color, ms=4, label=label)
            pre = s[np.isclose(s["param"], PREREG_Q)]
            ax.plot(pre[xcol], pre["zero_day_detection"], "o", color=color, ms=10, mfc="none", mew=2)
        if xcol == "false_unknown_rare_mean":
            ax.plot(ga["false_unknown_rare_mean"], ga["zero_day_detection"], "--s", color=GREY, ms=3, label="A, absolute thresholds")
        else:
            ax.plot(ga["false_unknown_known_test"], ga["zero_day_detection"], "--s", color=GREY, ms=3, label="A, absolute thresholds")
        ax.set_xlabel(title)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("zero-day detection (879 flows)")
    axes[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle("Trade-off: what each unit of zero-day detection costs in rejected legitimate flows (circle = pre-registered q = 5%)", fontsize=10)
    fig.tight_layout()
    fig.savefig(d / "figures" / "tradeoff_curves.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    mt = tb.groupby("class")["threshold"].mean().reindex(classes)
    ax.bar(np.arange(len(classes)), -np.log10(1 - mt.to_numpy()), color=ORANGE, label="B class-aware")
    ax.axhline(-np.log10(1 - ta.mean()), color=BLUE, label="A global")
    ax.set_xticks(np.arange(len(classes)), [c.replace("DoS ", "") for c in classes], rotation=30, ha="right")
    ax.set_ylabel("−log10(1 − threshold)   (higher = stricter)")
    ax.set_title("Rejection thresholds: a class is rejected below its bar", fontsize=10)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(d / "figures" / "thresholds.png", dpi=150)
    plt.close(fig)
    (d / "RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {d / 'RESULTS.md'}; all four criteria met: {allok}")


if __name__ == "__main__":
    main()
