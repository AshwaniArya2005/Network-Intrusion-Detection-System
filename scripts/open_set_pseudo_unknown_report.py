"""Tables, the pre-registered reading and one figure of the pseudo-unknown threshold experiment.

    python scripts/open_set_pseudo_unknown_report.py [--dir results/experiments/open_set_pseudo_unknown_v1]

Reads pseudo_validation.csv, pseudo_skipped.csv, selection.json (stage `select`) and per_class.csv, overall.csv, integrity.csv (stage `evaluate`) of
pipelines/run_open_set_pseudo_unknown.py and writes RESULTS.md and figures/selection_and_tradeoff.png. The frozen reference is A_frozen (global threshold at q = 5%).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.open_set_thresholds_report import fmt_d, md, ms, paired

RARE = ["DoS Slowhttptest", "SSH-Patator", "DoS Slowloris"]
MAX_DETECTION_LOSS = 0.03
BLUE, ORANGE, GREEN, GREY = "#2b6cb0", "#dd6b20", "#2f855a", "#718096"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default="results/experiments/open_set_pseudo_unknown_v1")
    d = Path(ap.parse_args().dir)
    val = pd.read_csv(d / "pseudo_validation.csv")
    sel = json.loads((d / "selection.json").read_text())
    skipped = pd.read_csv(d / "pseudo_skipped.csv") if (d / "pseudo_skipped.csv").exists() else pd.DataFrame()
    pc, ov, ig = (pd.read_csv(d / f"{n}.csv") for n in ("per_class", "overall", "integrity"))
    (d / "figures").mkdir(exist_ok=True)
    seeds = sorted(ig["seed"])
    rules = [r for r in ("A_frozen", "A_pseudo", "B_pseudo") if r in set(ov["rule"])]
    label = {"A_frozen": "A frozen (global, q = 5%)", "A_pseudo": f"A pseudo-unknown (global, q = {sel['q_star_A']:.0%})", "B_pseudo": f"B pseudo-unknown (class-aware, q = {sel['q_star_B']:.0%})"}
    val = val.assign(J=val["detection"] - val["macro_false_unknown"])
    out = ["# Choosing the open-set threshold with pseudo-unknown validation: results", "",
           f"Protocol: `PREREGISTRATION.md` (committed before any run, with one clarification before the run). Reference model, seeds {seeds}. The frozen reference threshold (A at 5%, about 0.99995) is in every table. "
           "**Nothing is adopted automatically; this report presents the trade-offs.**", "",
           "## 1. Limits of the method (read first)",
           "Pseudo-unknown classes are known attack classes withheld from an inner model. They come from the same lab, capture period and attack families as the training data, the inner model differs from the "
           "reference model, only four classes are used, and validation flows are from the training period. **The method cannot guarantee performance on genuinely unseen attacks**, and it cannot see the "
           "drift of known classes (the late-phase Slowhttptest, Slowloris and SSH-Patator flows). The shared loader holds the test and zero-day frames in memory during selection, but they are never used there.", ""]
    n_skip = len(skipped)
    out += [f"Pseudo classes skipped because a seed's validation split held fewer than 20 of their flows: {n_skip}" + (" (" + ", ".join(f"{r.pseudo_class} in seed {r.seed}" for r in skipped.itertuples()) + ")" if n_skip else "") + ".", ""]

    # ---- selection
    jt = val.groupby(["rule", "q"])["J"].mean().unstack("rule").reset_index().rename(columns={"A": "J, A global", "B": "J, B class-aware"})
    out += ["## 2. Selection on validation data only", "", f"`J = detection of the pseudo-unknown class - macro false-Unknown of the known classes`, mean over seeds and pseudo classes. **q\\*_A = {sel['q_star_A']:.1%}** (J {sel['J_A']:.3f}), "
            f"**q\\*_B = {sel['q_star_B']:.1%}** (J {sel['J_B']:.3f}); B better than A in {sel['seeds_B_better']} of {sel['n_seeds']} seeds with a mean gain of {sel['J_gain_B_over_A_mean']:.3f}: "
            f"**B supported by validation evidence: {'yes' if sel['B_supported_by_validation_evidence'] else 'no'}** (rule: gain >= 0.02 and better in >= 4 of 5 seeds).", "", md(jt.round(3)), ""]
    at_a = val[(val["rule"] == "A") & np.isclose(val["q"], sel["q_star_A"])].groupby("pseudo_class")[["detection", "macro_false_unknown"]].mean().round(3).reset_index()
    at_b = val[(val["rule"] == "B") & np.isclose(val["q"], sel["q_star_B"])].groupby("pseudo_class")[["detection", "macro_false_unknown"]].mean().round(3).reset_index()
    out += ["Which pseudo class drives the choice (validation, at the selected q):", "", "A at q\\*_A", "", md(at_a), "", "B at q\\*_B", "", md(at_b), ""]
    other = {}
    for lam in (0.5, 1.0, 2.0):
        w = val.assign(Jl=val["detection"] - lam * val["macro_false_unknown"]).groupby(["rule", "q"])["Jl"].mean().reset_index()
        other[lam] = {r: float(w[w["rule"] == r].sort_values(["Jl", "q"], ascending=[False, True]).iloc[0]["q"]) for r in ("A", "B")}
    out += ["Sensitivity of the selection to the weight of the false-Unknown term (reported, not used): " + "; ".join(f"weight {k}: q\\*_A {v['A']:.1%}, q\\*_B {v['B']:.1%}" for k, v in other.items()) + ".", ""]

    # ---- test comparison
    cols = [("false_unknown_val", "false-Unknown on validation"), ("false_unknown_known_test", "false-Unknown on known test flows"), ("zero_day_detection", "zero-day detection"),
            *[(c, f"detection {c[3:]}") for c in ov.columns if c.startswith("zd_") and c not in ("zd_auroc", "zd_pr_auc")], ("zd_auroc", "zero-day ROC-AUC"), ("zd_pr_auc", "zero-day PR-AUC"),
            ("unknown_precision", "precision of Unknown"), ("open_macro_f1", "open-set macro F1 (rejection = miss)"), ("closed_macro_f1", "closed-set macro F1")]
    by = {r: ov[ov["rule"] == r].sort_values("seed").set_index("seed") for r in rules}
    rows = []
    for c, name in cols:
        row = {"metric": name, **{label[r]: ms(by[r][c]) for r in rules}}
        for r in rules[1:]:
            row[f"{r} - frozen"] = fmt_d(paired(by["A_frozen"][c], by[r][c]))
        rows.append(row)
    out += ["## 3. Final evaluation on the test split and the zero-day flows (once, thresholds fixed from validation data)", "", md(pd.DataFrame(rows)), "",
            "ROC-AUC / PR-AUC separate the 879 zero-day flows from the known test flows with each rule's score (the global rule's score does not depend on q). The closed-set rows are identical for every rule.", ""]
    classes = sorted(pc["class"].unique())
    pcs = {r: pc[pc["rule"] == r].sort_values("seed") for r in rules}
    rows = []
    for c in classes:
        row = {"class": c, "n_test": int(pcs["A_frozen"][pcs["A_frozen"]["class"] == c]["n_test"].iloc[0])}
        for r in rules:
            row[f"false-Unknown, {r}"] = ms(pcs[r][pcs[r]["class"] == c]["false_unknown"])
        for r in rules[1:]:
            row[f"{r} - frozen"] = fmt_d(paired(pcs["A_frozen"][pcs["A_frozen"]["class"] == c]["false_unknown"], pcs[r][pcs[r]["class"] == c]["false_unknown"]))
        rows.append(row)
    out += ["## 4. False-Unknown rate per class (known test flows rejected)", "", md(pd.DataFrame(rows)), ""]
    rows = []
    for c in classes:
        row = {"class": c}
        for r in rules:
            g = pcs[r][pcs[r]["class"] == c]
            row[f"open P / R / F1, {r}"] = f"{g['open_precision'].mean():.3f} / {g['open_recall'].mean():.3f} / {g['open_f1'].mean():.3f}"
        g0 = pcs["A_frozen"][pcs["A_frozen"]["class"] == c]
        row["closed P / R / F1"] = f"{g0['closed_precision'].mean():.3f} / {g0['closed_recall'].mean():.3f} / {g0['closed_f1'].mean():.3f}"
        rows.append(row)
    out += ["## 5. Per-class precision, recall and F1: with rejection (open-set) and without (closed-set)", "", md(pd.DataFrame(rows)), ""]

    # ---- pre-registered reading
    reading = []
    for r in rules[1:]:
        loss = float(-paired(by["A_frozen"]["zero_day_detection"], by[r]["zero_day_detection"])[0])
        rise = float(paired(by["A_frozen"]["false_unknown_known_test"], by[r]["false_unknown_known_test"])[0])
        reading.append((r, loss, rise, loss <= MAX_DETECTION_LOSS and rise <= 0))
    out += ["## 6. Reading under the pre-registered criteria", "", "| candidate | zero-day detection lost vs frozen | change of overall false-Unknown vs frozen | candidate for the owner's decision (loss <= 0.03 and no rise) |", "|---|---|---|---|",
            *[f"| {label[r]} | {loss:+.3f} | {rise:+.3f} | {'yes' if ok else 'no'} |" for r, loss, rise, ok in reading], "",
            "Even a candidate is not adopted: that is the owner's decision, with section 1 in view.", ""]

    # ---- figure
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for rule, color in (("A", BLUE), ("B", ORANGE)):
        g = jt.sort_values("q")
        axes[0].plot(g["q"], g[f"J, {'A global' if rule == 'A' else 'B class-aware'}"], "-o", color=color, label=f"rule {rule}")
    axes[0].set_xscale("log")
    axes[0].set_xlabel("target rate q")
    axes[0].set_ylabel("validation utility J (pseudo-unknown detection - macro false-Unknown)")
    axes[0].set_title("Selection (validation data only)", fontsize=10)
    axes[0].legend(frameon=False)
    for r, color in zip(rules, (GREY, BLUE, ORANGE)):
        axes[1].errorbar(by[r]["false_unknown_known_test"].mean(), by[r]["zero_day_detection"].mean(), xerr=by[r]["false_unknown_known_test"].std(ddof=1), yerr=by[r]["zero_day_detection"].std(ddof=1), fmt="o",
                         color=color, ms=9, capsize=3, label=label[r])
    axes[1].set_xlabel("false-Unknown on known test flows")
    axes[1].set_ylabel("zero-day detection (879 flows)")
    axes[1].set_title("Final evaluation (test split, mean ± std over seeds)", fontsize=10)
    axes[1].legend(frameon=False, fontsize=8, loc="lower right")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(d / "figures" / "selection_and_tradeoff.png", dpi=150)
    plt.close(fig)
    (d / "RESULTS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {d / 'RESULTS.md'}")


if __name__ == "__main__":
    main()
