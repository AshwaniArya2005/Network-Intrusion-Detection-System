"""Global vs class-aware open-set thresholds on the reference model (protocol: results/experiments/open_set_thresholds_v1/PREREGISTRATION.md).

    python pipelines/run_open_set_thresholds.py [--seeds 42 43 44 45 46] [--out-dir results/experiments/open_set_thresholds_v1]

Per seed: the pilot's fit (XGBoost, 58 decorrelated features, temporal split, block-grouped validation), checked against its row in feature_reduction_v1/fits.csv; thresholds of every
rule computed from the VALIDATION flows only; then, with every threshold fixed, the rules are evaluated on the test split and the zero-day flows. Writes per_class.csv, overall.csv,
thresholds.csv and integrity.csv into the output folder (resumable per seed: a seed whose rows exist is skipped). Needs the dataset; ~1 min per seed once the data is loaded.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from pipelines.run_feature_reduction_study import frame_hash, load_rankings, seed_data
from pipelines.train_pipeline import train_and_evaluate
from src.open_set_thresholds import ClassECDF, class_thresholds, global_threshold, reject
from src.utils.config_loader import load_config, load_feature_sets, resolve_path
from src.utils.logger import add_file_logging, get_logger

logger = get_logger(__name__)

TIER, N_MIN, PREREG_Q = 58, 50, 0.05
Q_GRID = (0.001, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20)
ABS_GRID = (0.5, 0.7, 0.9, 0.99, 0.999, 0.9999, 0.99995, 0.99999)
SEEDS = (42, 43, 44, 45, 46)
OUT = "results/experiments/open_set_thresholds_v1"


def prf(tp: np.ndarray, fp: np.ndarray, fn: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    precision = np.where(tp + fp > 0, tp / np.maximum(tp + fp, 1), 0.0)
    recall = np.where(tp + fn > 0, tp / np.maximum(tp + fn, 1), 0.0)
    f1 = np.where(precision + recall > 0, 2 * precision * recall / np.maximum(precision + recall, 1e-12), 0.0)
    return precision, recall, f1


def closed_set_table(y: np.ndarray, pred: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cm = np.bincount(y * k + pred, minlength=k * k).reshape(k, k)
    tp = np.diag(cm).astype(float)
    return prf(tp, cm.sum(axis=0) - tp, cm.sum(axis=1) - tp)


def evaluate_rule(rule: str, param: float, thr, y: np.ndarray, pred_k: np.ndarray, conf_k: np.ndarray, pred_z: np.ndarray, conf_z: np.ndarray,
                  fam: np.ndarray, classes: list[str], seed: int, closed: tuple, auc: dict, val_rejected: float) -> tuple[list[dict], dict]:
    """One rule with FIXED thresholds on the test flows (`y`, `pred_k`, `conf_k`) and the zero-day flows (`pred_z`, `conf_z`, families `fam`)."""
    k = len(classes)
    rej_k, rej_z = reject(conf_k, pred_k, thr), reject(conf_z, pred_z, thr)
    acc_k, acc_z = ~rej_k, ~rej_z
    n_test = np.bincount(y, minlength=k)
    tp = np.bincount(y[acc_k & (pred_k == y)], minlength=k).astype(float)
    fp = (np.bincount(pred_k[acc_k & (pred_k != y)], minlength=k) + np.bincount(pred_z[acc_z], minlength=k)).astype(float)      # accepted zero-day flows count against the class they are accepted as
    open_p, open_r, open_f = prf(tp, fp, n_test - tp)
    t_arr = np.asarray(thr, dtype=float)
    rows = [{"seed": seed, "rule": rule, "param": param, "class": c, "n_test": int(n_test[i]), "threshold": float(t_arr[i]) if t_arr.ndim else float(t_arr),
             "false_unknown": float(rej_k[y == i].mean()), "closed_precision": closed[0][i], "closed_recall": closed[1][i], "closed_f1": closed[2][i],
             "open_precision": open_p[i], "open_recall": open_r[i], "open_f1": open_f[i]} for i, c in enumerate(classes)]
    detection = float(rej_z.mean())
    overall = {"seed": seed, "rule": rule, "param": param, "false_unknown_val": val_rejected, "false_unknown_known_test": float(rej_k.mean()), "zero_day_detection": detection,
               **{f"zd_{f}": float(rej_z[fam == f].mean()) for f in sorted(set(fam))},
               "unknown_precision": float(rej_z.sum() / max(rej_z.sum() + rej_k.sum(), 1)), "open_macro_f1": float(open_f.mean()), "closed_macro_f1": float(closed[2].mean()),
               "open_accuracy": float(tp.sum() / len(y)), "closed_accuracy": float((pred_k == y).mean()), **auc}
    return rows, overall


def run_seed(config: dict, feature_sets: dict, seed: int, features: list[str], pilot: pd.Series) -> tuple[list, list, list, dict]:
    cfg, sets, splits = seed_data(config, feature_sets, seed)
    pred = {}
    res = train_and_evaluate(cfg, sets, str(TIER), True, splits, False, pred, features=features)
    model, pre = pred["model"], pred["preprocessor"]
    classes = [str(c) for c in pre.target_encoder.classes_]
    k = len(classes)

    # ---- VALIDATION ONLY: everything the rules need ----
    p_val = np.asarray(pred["y_proba_val"])
    val_conf, val_pred = p_val.max(axis=1), p_val.argmax(axis=1)
    t_global = {q: global_threshold(val_conf, q) for q in Q_GRID}
    t_class = {q: class_thresholds(val_conf, val_pred, k, q, N_MIN) for q in Q_GRID}
    ecdf = ClassECDF(val_conf, val_pred, k, N_MIN)

    # integrity: this is the pilot's fit and the pilot's global threshold
    pool = list(sets["feature_pool"])
    cols = [*pool, "attack_cat"]
    integrity = {"seed": seed, "accuracy": res["accuracy"], "pilot_accuracy": float(pilot["accuracy"]), "f1": res["f1"], "pilot_f1": float(pilot["f1"]),
                 "global_threshold_q05": round(t_global[PREREG_Q], 4), "pilot_threshold": round(float(pilot["open_set_threshold"]), 4),
                 "threshold_equals_pipeline": abs(t_global[PREREG_Q] - float(pred["open_set_threshold"])) < 1e-12,
                 "test_hash_equals_pilot": frame_hash(splits.test, cols) == pilot["test_hash"], "unknown_hash_equals_pilot": frame_hash(splits.unknown, cols) == pilot["unknown_hash"],
                 "n_val_per_class": {c: int((val_pred == i).sum()) for i, c in enumerate(classes)}}
    bad = [key for key in ("threshold_equals_pipeline", "test_hash_equals_pilot", "unknown_hash_equals_pilot") if not integrity[key]]
    if bad or abs(res["accuracy"] - integrity["pilot_accuracy"]) > 1.5e-4 or abs(res["f1"] - integrity["pilot_f1"]) > 1.5e-4:
        raise RuntimeError(f"seed {seed}: the refit is not the pilot's fit: {integrity}")

    # ---- thresholds are fixed; only now are the test flows and the zero-day flows read ----
    y = np.asarray(pred["y_test"])
    p_test = np.asarray(pred["y_proba"])
    conf_k, pred_k = p_test.max(axis=1), p_test.argmax(axis=1)
    p_zero = model.predict_proba(pre.transform_features(splits.unknown))
    conf_z, pred_z = p_zero.max(axis=1), p_zero.argmax(axis=1)
    fam = splits.unknown["attack_cat"].to_numpy()
    closed = closed_set_table(y, pred_k, k)
    labels = np.r_[np.zeros(len(conf_k)), np.ones(len(conf_z))]
    score_a = 1 - np.r_[conf_k, conf_z]
    score_b = 1 - np.r_[ecdf.score(conf_k, pred_k), ecdf.score(conf_z, pred_z)]
    auc_a = {"zd_auroc": float(roc_auc_score(labels, score_a)), "zd_pr_auc": float(average_precision_score(labels, score_a))}
    auc_b = {"zd_auroc": float(roc_auc_score(labels, score_b)), "zd_pr_auc": float(average_precision_score(labels, score_b))}
    onehot = np.eye(k)[y]
    closed_auc = {"closed_auroc_macro_ovr": float(roc_auc_score(onehot[:, np.unique(y)], p_test[:, np.unique(y)], average="macro")),
                  "closed_pr_auc_macro": float(average_precision_score(onehot[:, np.unique(y)], p_test[:, np.unique(y)], average="macro"))}

    per_class, overall, thresholds = [], [], []
    args = (y, pred_k, conf_k, pred_z, conf_z, fam, classes, seed, closed)
    for q in Q_GRID:
        a_val = float((val_conf < t_global[q]).mean())
        b_val = float(reject(val_conf, val_pred, t_class[q].thresholds).mean())
        rows, ov = evaluate_rule("A_global", q, t_global[q], *args, {**auc_a, **closed_auc}, a_val)
        per_class += rows
        overall.append(ov)
        rows, ov = evaluate_rule("B_class", q, t_class[q].thresholds, *args, {**auc_b, **closed_auc}, b_val)
        per_class += rows
        overall.append(ov)
        for i, c in enumerate(classes):
            thresholds.append({"seed": seed, "rule": "B_class", "param": q, "class": c, "threshold": float(t_class[q].thresholds[i]), "from_class_validation": bool(t_class[q].from_class[i]),
                               "n_validation": int(t_class[q].n_validation[i])})
        thresholds.append({"seed": seed, "rule": "A_global", "param": q, "class": "(all)", "threshold": float(t_global[q]), "from_class_validation": False, "n_validation": int(len(val_conf))})
    for t in ABS_GRID:
        rows, ov = evaluate_rule("A_abs", t, t, *args, {**auc_a, **closed_auc}, float((val_conf < t).mean()))
        per_class += rows
        overall.append(ov)
    logger.info(f"seed {seed}: A(q=.05) detection {overall[8]['zero_day_detection']:.3f} false-Unknown {overall[8]['false_unknown_known_test']:.3f}; "
                f"B(q=.05) detection {overall[9]['zero_day_detection']:.3f} false-Unknown {overall[9]['false_unknown_known_test']:.3f}")
    return per_class, overall, thresholds, integrity


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", nargs="*", type=int, default=list(SEEDS))
    ap.add_argument("--out-dir", default=OUT)
    args = ap.parse_args()
    out = resolve_path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    add_file_logging(str(out / "open_set_thresholds.log"))
    config, feature_sets = load_config(), load_feature_sets()
    features = load_rankings(resolve_path(config["feature_reduction"]["out_dir"]))["A_decorr"][:TIER]
    fits = pd.read_csv(resolve_path("results/experiments/feature_reduction_v1/fits.csv"))
    files = {"per_class": out / "per_class.csv", "overall": out / "overall.csv", "thresholds": out / "thresholds.csv", "integrity": out / "integrity.csv"}
    done = set(pd.read_csv(files["integrity"])["seed"]) if files["integrity"].exists() else set()
    for seed in args.seeds:
        if seed in done:
            logger.info(f"seed {seed}: done, skipped")
            continue
        pilot = fits[(fits["arm"] == "A_decorr") & (fits["method"] == "ranked") & (fits["tier"] == TIER) & (fits["seed"] == seed)].iloc[0]
        tables = run_seed(config, feature_sets, seed, features, pilot)
        for name, rows in zip(("per_class", "overall", "thresholds", "integrity"), (tables[0], tables[1], tables[2], [tables[3]])):
            pd.DataFrame(rows).to_csv(files[name], mode="a", header=not files[name].exists(), index=False)       # integrity is written last: a seed counts as done only when all four are


if __name__ == "__main__":
    main()
