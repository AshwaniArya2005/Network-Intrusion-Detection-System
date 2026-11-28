"""Independent verification of the AUC / ROC numbers and figures of the feature-reduction pilot, from the refitted models' per-flow predictions.

    python scripts/verify_roc_auc.py        # after: python pipelines/run_error_analysis.py --step fit

Checks (all must PASS; each is a row of roc_auc_verification/checks.csv):
  samples     the predictions cover exactly the 440,580 test flows of the pilot; class counts match the test frame
  classes     probability columns follow the class mapping; rows sum to 1; argmax = predicted class; the true-class column has the highest mean probability for every class
  confusion   the confusion matrix recomputed from the predictions equals the pilot's stored confusion matrix cell for cell (same model, same flows)
  auc         every per-class one-vs-rest ROC-AUC is recomputed three ways (sklearn roc_auc_score, trapezoid on roc_curve, Mann-Whitney rank statistic written out here) and compared with the
              pilot's recorded value; likewise macro AUC and average precision (PR-AUC)
  curves      the thinned ROC curves stored for the figures reproduce the exact AUC
  all seeds   the recorded per-class AUCs of seeds 42-46 are reproduced from the refitted predictions
Then it explains, with numbers, why a class such as Slowhttptest has a ROC-AUC close to 1 while its recall at the decision threshold is only about 0.5-0.65.
Outputs: results/experiments/error_analysis_v1/roc_auc_verification/{checks.csv, explain_auc_vs_recall.csv, auc_recompute_all_seeds.csv, roc_vs_recall.png, ROC_VERIFICATION.md}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402
from sklearn.metrics import auc, average_precision_score, precision_recall_curve, roc_auc_score, roc_curve  # noqa: E402

from src.utils.config_loader import load_config, resolve_path  # noqa: E402

OUT = resolve_path("results/experiments/error_analysis_v1")
NAMES = {"A58": None, "A20": 20}
FOCUS = ["DoS Slowhttptest", "DoS Slowloris", "Portscan"]


def mann_whitney_auc(score: np.ndarray, positive: np.ndarray) -> float:
    """AUC as the probability that a random positive outranks a random negative (ties count half), from the rank sum: written out here, independent of sklearn."""
    r = rankdata(score)
    n_pos = int(positive.sum())
    n_neg = len(score) - n_pos
    return float((r[positive].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def main() -> int:
    config = load_config()
    fr = config["feature_reduction"]
    pilot = resolve_path(fr["out_dir"])
    fits = pd.read_csv(pilot / "fits.csv", keep_default_na=False, na_values=[""])
    conf = pd.read_csv(pilot / "confusion_long.csv", keep_default_na=False, na_values=[""])
    conf["variant"] = conf["variant"].fillna("").astype(str)
    classes = json.loads((OUT / "class_mapping.json").read_text())["classes"]
    k = len(classes)
    test_meta = pd.read_parquet(OUT / "test_meta.parquet")
    rank_len = {"A58": 58, "A20": 20}
    outdir = OUT / "roc_auc_verification"
    outdir.mkdir(exist_ok=True)
    checks, explain = [], []

    def check(scope, name, ok, detail):
        checks.append({"scope": scope, "check": name, "result": "PASS" if ok else "FAIL", "detail": detail})

    def load(name, seed):
        return pd.read_parquet(OUT / "_predictions" / f"pred_{name}_seed{seed}.parquet")

    for name in NAMES:
        p = load(name, 42)
        tier = rank_len[name]
        probs = p[[f"p_{c}" for c in classes]].to_numpy(dtype=np.float64)
        y, yp = p["true"].to_numpy(), p["pred"].to_numpy()
        rec = fits[(fits.arm == "A_decorr") & (fits.method == "ranked") & (fits.tier == tier) & (fits.seed == 42)].iloc[0]
        scope = f"{name} (seed 42)"
        # ---- samples
        check(scope, "number of test flows", len(p) == int(rec.n_test) == len(test_meta), f"{len(p)} predictions, pilot n_test {int(rec.n_test)}, test frame {len(test_meta)}")
        counts_pred = np.bincount(y, minlength=k)
        counts_frame = test_meta.attack_cat.value_counts()
        check(scope, "class counts equal the test frame", all(counts_pred[i] == counts_frame.get(c, 0) for i, c in enumerate(classes)), "; ".join(f"{c}={counts_pred[i]}" for i, c in enumerate(classes)))
        # ---- classes / ordering
        check(scope, "probability columns follow the class mapping", [c[2:] for c in p.columns if c.startswith("p_")] == classes and classes == sorted(classes), str(classes))
        check(scope, "rows sum to 1", bool(np.allclose(probs.sum(axis=1), 1.0, atol=1e-4)), f"max |sum-1| = {np.abs(probs.sum(axis=1) - 1).max():.2e}")
        check(scope, "argmax equals the predicted class", bool((probs.argmax(axis=1) == yp).all()), f"{int((probs.argmax(axis=1) != yp).sum())} disagreements")
        diag = [probs[y == i, i].mean() for i in range(k)]
        check(scope, "true-class column has the highest mean probability", all(diag[i] >= probs[y == i].mean(axis=0).max() - 1e-12 for i in range(k)), "mean p(true class) per class: " + ", ".join(f"{classes[i]} {diag[i]:.3f}" for i in range(k)))
        # ---- confusion matrix equals the pilot's
        cm = np.bincount(y * k + yp, minlength=k * k).reshape(k, k)
        stored = conf[(conf.arm == "A_decorr") & (conf.method == "ranked") & (conf.tier == tier) & (conf.seed == 42)]
        stored_cm = np.zeros((k, k), dtype=int)
        for r in stored.itertuples():
            stored_cm[classes.index(r.true), classes.index(r.pred)] = r.count
        check(scope, "confusion matrix equals the pilot's, cell for cell", bool((cm == stored_cm).all()), f"{int((cm != stored_cm).sum())} differing cells of {k * k}")
        # ---- per-class precision / recall from the confusion equal the recorded ones
        worst = max(max(abs(cm[i, i] / max(cm[i].sum(), 1) - rec[f"recall_{c}"]), abs(cm[i, i] / max(cm[:, i].sum(), 1) - rec[f"precision_{c}"])) for i, c in enumerate(classes))
        check(scope, "per-class precision and recall equal the pilot's", worst < 6e-5, f"max |difference| {worst:.2e}")
        # ---- AUC three ways
        gaps_a, gaps_b, gaps_rec, ap_gaps, aucs = [], [], [], [], []
        for i, c in enumerate(classes):
            pos = y == i
            fpr, tpr, _ = roc_curve(pos, probs[:, i])
            a_sk, a_trap, a_mw = roc_auc_score(pos, probs[:, i]), auc(fpr, tpr), mann_whitney_auc(probs[:, i], pos)
            ap = average_precision_score(pos, probs[:, i])
            gaps_a.append(abs(a_sk - a_mw))
            gaps_b.append(abs(a_sk - a_trap))
            gaps_rec.append(abs(a_sk - rec[f"roc_auc_{c}"]))
            ap_gaps.append(abs(ap - rec[f"pr_auc_{c}"]))
            aucs.append(a_sk)
        check(scope, "ROC-AUC: sklearn = rank statistic written out here", max(gaps_a) < 1e-9, f"max gap {max(gaps_a):.2e}")
        check(scope, "ROC-AUC: sklearn = trapezoid on the ROC curve", max(gaps_b) < 1e-9, f"max gap {max(gaps_b):.2e}")
        check(scope, "ROC-AUC equals the pilot's recorded per-class values", max(gaps_rec) < 6e-5, f"max gap {max(gaps_rec):.2e} (the pilot rounds to 4 decimals)")
        check(scope, "macro ROC-AUC equals the pilot's", abs(np.mean(aucs) - rec.roc_auc_macro) < 6e-5, f"{np.mean(aucs):.5f} vs recorded {rec.roc_auc_macro:.5f}")
        check(scope, "PR-AUC (average precision) equals the pilot's", max(ap_gaps) < 6e-5, f"max gap {max(ap_gaps):.2e}")
        # ---- stored (thinned) curves reproduce the AUC
        npz = np.load(pilot / "curves_seed42.npz")
        worst_thin = 0.0
        for i, c in enumerate(classes):
            key = f"A_decorr|{tier}|{c}|roc_fpr"
            if key in npz.files:
                fx, ty = npz[key], npz[f"A_decorr|{tier}|{c}|roc_tpr"]
                worst_thin = max(worst_thin, abs(auc(fx, ty) - aucs[i]))
        check(scope, "stored ROC curves reproduce the exact AUC", worst_thin < 2e-3, f"max AUC gap of the thinned curves {worst_thin:.2e}")

        # ---- why AUC is near 1 while recall is low
        if name == "A58":
            n = len(y)
            for c in FOCUS:
                i = classes.index(c)
                pos, neg = y == i, y != i
                n_pos, n_neg = int(pos.sum()), int(neg.sum())
                fpr, tpr, _ = roc_curve(pos, probs[:, i])
                prc, rcc, _ = precision_recall_curve(pos, probs[:, i])
                tp = int(((yp == i) & pos).sum())
                fp = int(((yp == i) & neg).sum())
                fn = n_pos - tp
                row = {"class": c, "n_positive": n_pos, "n_negative": n_neg, "prevalence": n_pos / n, "roc_auc": aucs[i], "pr_auc_average_precision": average_precision_score(pos, probs[:, i]),
                       "argmax_tp": tp, "argmax_fp": fp, "argmax_fn": fn, "argmax_recall": tp / n_pos, "argmax_precision": tp / max(tp + fp, 1), "argmax_fpr": fp / n_neg}
                for target in (1e-4, 1e-3, 1e-2):
                    row[f"tpr_at_fpr_{target:g}"] = float(np.interp(target, fpr, tpr))
                for r_ in (0.5, 0.8, 0.9):
                    row[f"precision_at_recall_{r_}"] = float(prc[rcc >= r_].max()) if (rcc >= r_).any() else float("nan")
                for other in classes:
                    if other != c:
                        sel = (y == i) | (y == classes.index(other))
                        row[f"auc_vs_{other}_only"] = roc_auc_score(y[sel] == i, probs[sel, i])
                row["false_positives_by_true_class"] = "; ".join(f"{classes[j]}={int(((yp == i) & (y == j)).sum())}" for j in range(k) if j != i and ((yp == i) & (y == j)).sum())
                explain.append(row)
            figure_explain(probs, y, yp, classes, explain, outdir)

    # ---- every seed: recorded per-class AUC reproduced from the refitted predictions
    rows = []
    for name in NAMES:
        for seed in fr["pilot_seeds"]:
            p = load(name, seed)
            probs = p[[f"p_{c}" for c in classes]].to_numpy(dtype=np.float64)
            y = p["true"].to_numpy()
            rec = fits[(fits.arm == "A_decorr") & (fits.method == "ranked") & (fits.tier == rank_len[name]) & (fits.seed == seed)].iloc[0]
            gaps = [abs(roc_auc_score(y == i, probs[:, i]) - rec[f"roc_auc_{c}"]) for i, c in enumerate(classes)]
            rows.append({"config": name, "seed": seed, "max_abs_gap_per_class_roc_auc": max(gaps), "macro_roc_auc_refit": float(np.mean([roc_auc_score(y == i, probs[:, i]) for i in range(k)])),
                         "macro_roc_auc_recorded": rec.roc_auc_macro})
    allseeds = pd.DataFrame(rows)
    check("A58 + A20, seeds 42-46", "recorded per-class ROC-AUC reproduced for every seed", allseeds.max_abs_gap_per_class_roc_auc.max() < 6e-5, f"max gap {allseeds.max_abs_gap_per_class_roc_auc.max():.2e} over {len(allseeds)} fits")

    pd.DataFrame(checks).to_csv(outdir / "checks.csv", index=False)
    pd.DataFrame(explain).to_csv(outdir / "explain_auc_vs_recall.csv", index=False)
    allseeds.to_csv(outdir / "auc_recompute_all_seeds.csv", index=False)
    write_markdown(pd.DataFrame(checks), pd.DataFrame(explain), outdir)
    failed = [c for c in checks if c["result"] == "FAIL"]
    print(f"{len(checks) - len(failed)} of {len(checks)} checks passed" + (f"; FAILED: {[(f['scope'], f['check']) for f in failed]}" if failed else ""))
    return 1 if failed else 0


def figure_explain(probs, y, yp, classes, explain, outdir: Path) -> None:
    f, axes = plt.subplots(len(FOCUS), 3, figsize=(16, 4.4 * len(FOCUS)), facecolor="#fcfcfb")
    for r, c in enumerate(FOCUS):
        i = classes.index(c)
        pos = y == i
        fpr, tpr, _ = roc_curve(pos, probs[:, i])
        prc, rcc, _ = precision_recall_curve(pos, probs[:, i])
        row = next(e for e in explain if e["class"] == c)
        a1, a2, a3 = axes[r]
        a1.plot(fpr, tpr, color="#2a78d6")
        a1.scatter([row["argmax_fpr"]], [row["argmax_recall"]], color="#e34948", s=70, zorder=5, label=f"argmax decision: recall {row['argmax_recall']:.2f}, FPR {row['argmax_fpr']:.4f}")
        a1.set_xscale("symlog", linthresh=1e-4)
        a1.set_title(f"{c}: ROC, AUC {row['roc_auc']:.4f}", fontsize=10, fontweight="bold")
        a1.set_xlabel("false-positive rate (symlog)")
        a1.set_ylabel("true-positive rate")
        a1.legend(frameon=False, fontsize=8, loc="lower right")
        a2.plot(rcc, prc, color="#2a78d6")
        a2.scatter([row["argmax_recall"]], [row["argmax_precision"]], color="#e34948", s=70, zorder=5, label=f"argmax decision: precision {row['argmax_precision']:.2f}")
        a2.set_title(f"{c}: precision-recall, AP {row['pr_auc_average_precision']:.3f}", fontsize=10, fontweight="bold")
        a2.set_xlabel("recall")
        a2.set_ylabel("precision")
        a2.set_ylim(0, 1.02)
        a2.legend(frameon=False, fontsize=8, loc="lower left")
        others = [k for k in row if k.startswith("auc_vs_") and k.endswith("_only")]
        vals = [row["roc_auc"]] + [row[k] for k in others]
        labs = ["all other\nclasses"] + [k[len("auc_vs_"):-len("_only")].replace(" ", "\n") for k in others]
        a3.bar(range(len(vals)), vals, color=["#2a78d6"] + ["#9a9a9a"] * len(others))
        a3.set_xticks(range(len(vals)))
        a3.set_xticklabels(labs, fontsize=6)
        a3.set_ylim(0.5, 1.005)
        a3.set_title(f"{c}: AUC against all negatives vs against one class at a time", fontsize=10, fontweight="bold")
        for ax in (a1, a2, a3):
            ax.grid(alpha=0.3)
            ax.set_facecolor("#fcfcfb")
    f.suptitle("Why ROC-AUC is near 1 while recall is low (arm A, 58 features, seed 42, 440,580 test flows)", fontsize=11)
    f.tight_layout()
    f.savefig(outdir / "roc_vs_recall.png", dpi=150)
    plt.close(f)


def write_markdown(checks: pd.DataFrame, explain: pd.DataFrame, outdir: Path) -> None:
    lines = ["# ROC / AUC verification", "", "Refitted models of the pilot (arm A, 58 and 20 features), recomputed independently from per-flow predictions. See `scripts/verify_roc_auc.py`.", "",
             f"**{int((checks.result == 'PASS').sum())} of {len(checks)} checks passed.**", "", "| scope | check | result | detail |", "|---|---|---|---|"]
    lines += [f"| {r.scope} | {r.check} | {r.result} | {r.detail} |" for r in checks.itertuples()]
    lines += ["", "## Why a class can have ROC-AUC near 1 and low recall", "",
              "ROC-AUC asks whether a class's flows get higher scores than all other flows; recall at the decision threshold asks how many of them are *called* that class. With 440,580 test flows, a class "
              "with a few hundred flows has almost 440,000 negatives, so a false-positive RATE of 0.1% is already hundreds of false positives, as many as the class has true flows: the ROC curve "
              "(whose x axis is that rate) looks perfect while the precision is poor. Precision-recall curves, which count false positives against true positives, show the real difficulty.", "",
              "| class | positives | negatives | ROC-AUC | PR-AUC | recall @ argmax | precision @ argmax | FPR @ argmax | TPR @ FPR 1e-3 | precision @ recall 0.8 | main false-positive sources |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in explain.iterrows():
        lines.append(f"| {r['class']} | {int(r['n_positive'])} | {int(r['n_negative'])} | {r['roc_auc']:.4f} | {r['pr_auc_average_precision']:.3f} | {r['argmax_recall']:.3f} | {r['argmax_precision']:.3f} | "
                     f"{r['argmax_fpr']:.5f} | {r['tpr_at_fpr_0.001']:.3f} | {r['precision_at_recall_0.8']:.3f} | {r['false_positives_by_true_class']} |")
    lines += ["", "![roc vs recall](roc_vs_recall.png)", ""]
    (outdir / "ROC_VERIFICATION.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
