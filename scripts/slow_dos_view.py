"""Second reporting view: Slowhttptest and Slowloris counted as ONE "slow DoS" alert class (the 9-class result stays the main result).

    python scripts/slow_dos_view.py        # reads the stored per-flow predictions of the 5 seeds; no dataset, no retraining

The two classes are confused with each other (92% of their flows are called one of the two, ERROR_ANALYSIS.md), so as an alert they are one class. Labels are merged AFTER the fact on the
stored test predictions of the reference configuration (58 features, seeds 42-46, results/experiments/error_analysis_v1/_predictions/): this is a reporting view, not a retrained model.
Accuracy moves by about 0.001: the macro-F1 gain comes from removing the hard distinction, not from detecting more. Attack -> Normal misses are listed because they do not change.
Writes results/experiments/slow_dos_view_v1/{per_seed.csv, summary.csv, figures/confusion_9_classes_seed42.png, figures/confusion_slow_dos_merged_seed42.png}.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support

from src.evaluation.plots import plot_confusion_matrix
from src.utils.config_loader import resolve_path

CLASSES = ["DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest", "DoS Slowloris", "FTP-Patator", "Normal", "Portscan", "SSH-Patator"]
SLOW = {"DoS Slowhttptest": "Slow DoS", "DoS Slowloris": "Slow DoS"}
SEEDS = (42, 43, 44, 45, 46)


def view_metrics(true: np.ndarray, pred: np.ndarray, merge: dict[str, str] | None = None, normal: str = "Normal") -> dict[str, float]:
    """Accuracy, macro F1, attack -> Normal misses and the lowest class recall of the (optionally merged) labels; with a merge also the recall / precision of each merged class."""
    merge = merge or {}
    t, p = np.array([merge.get(c, c) for c in true]), np.array([merge.get(c, c) for c in pred])
    labels = sorted(set(t))
    prec, rec, _, _ = precision_recall_fscore_support(t, p, labels=labels, zero_division=0)
    out = {"n_classes": len(labels), "accuracy": accuracy_score(t, p), "macro_f1": f1_score(t, p, average="macro"), "lowest_class_recall": float(rec.min()),
           "attack_to_normal_misses": int(((t != normal) & (p == normal)).sum())}
    for g in sorted(set(merge.values())):
        out[f"{g}_recall"], out[f"{g}_precision"] = float(rec[labels.index(g)]), float(prec[labels.index(g)])
    return out


def main() -> int:
    src = resolve_path("results/experiments/error_analysis_v1/_predictions")
    rows = []
    for seed in SEEDS:
        f = pd.read_parquet(src / f"pred_A58_seed{seed}.parquet", columns=["true", "pred"])
        true, pred = np.array(CLASSES)[f["true"].to_numpy()], np.array(CLASSES)[f["pred"].to_numpy()]
        if seed == SEEDS[0]:
            seed0 = (true, pred)
        rows += [{"seed": seed, "view": "9 classes (main result)", **view_metrics(true, pred)}, {"seed": seed, "view": "slow DoS merged (8 classes)", **view_metrics(true, pred, SLOW)}]
    per_seed = pd.DataFrame(rows)
    out = resolve_path("results/experiments/slow_dos_view_v1")
    out.mkdir(parents=True, exist_ok=True)
    merged_names = sorted({SLOW.get(c, c) for c in CLASSES})
    for name, names, merge, title in (("confusion_9_classes_seed42", CLASSES, {}, "Reference model, seed 42, 9 classes (main result)"),
                                      ("confusion_slow_dos_merged_seed42", merged_names, SLOW, "Reference model, seed 42, Slowhttptest + Slowloris counted as one 'Slow DoS' alert class (reporting view: labels merged after the fact, not retrained)")):
        t, p = (np.array([names.index(merge.get(c, c)) for c in seed0[i]]) for i in (0, 1))
        plot_confusion_matrix(t, p, names, out / "figures" / f"{name}.png", title=title)
    per_seed.round(4).to_csv(out / "per_seed.csv", index=False)
    metrics = [c for c in per_seed.columns if c not in ("seed", "view", "n_classes")]
    summary = per_seed.groupby("view", sort=False)[metrics].agg(["mean", "std"])
    summary.columns = [f"{m}_{s}" for m, s in summary.columns]
    summary.round(4).to_csv(out / "summary.csv")
    print(summary.round(4).T.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
