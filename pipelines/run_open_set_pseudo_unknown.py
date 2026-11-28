"""Choosing the open-set threshold with pseudo-unknown validation (protocol: results/experiments/open_set_pseudo_unknown_v1/PREREGISTRATION.md).

    python pipelines/run_open_set_pseudo_unknown.py --stage select      # validation data ONLY: writes pseudo_validation.csv and selection.json
    python pipelines/run_open_set_pseudo_unknown.py --stage evaluate    # reads selection.json, evaluates ONCE on the test split and the zero-day flows

Stage `select`: for every seed and every pseudo-unknown class X, an inner model is trained WITHOUT X (the same recipe and features as the reference model); the validation flows of X play the
role of never-seen traffic. Rules A (global q-quantile) and B (per predicted class q-quantile) are scored out of sample on two validation halves (thresholds on one half, false-Unknown and
detection on the other, then swapped). The test split and the real zero-day flows are never USED in this stage (the shared loader puts them in memory, but the inner models get a slice of validation
flows where the pipeline wants a test frame and nothing is scored on the real ones). Stage `evaluate` refits the reference model per seed, applies the selected target rates (thresholds from the reference model's validation flows) and the frozen
reference (q = 5%), and evaluates once. Nothing is adopted automatically.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from pipelines.run_feature_reduction_study import frame_hash, load_rankings, seed_data
from pipelines.run_open_set_study import validation_halves
from pipelines.run_open_set_thresholds import ABS_GRID, N_MIN, Q_GRID, SEEDS, TIER, closed_set_table, evaluate_rule
from pipelines.train_pipeline import train_and_evaluate
from src.open_set_thresholds import ClassECDF, class_thresholds, global_threshold, reject
from src.utils.config_loader import load_config, load_feature_sets, resolve_path
from src.utils.logger import add_file_logging, get_logger

logger = get_logger(__name__)

PSEUDO = ("Portscan", "DDoS", "DoS Hulk", "FTP-Patator")
KNOWN = sorted(["DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest", "DoS Slowloris", "FTP-Patator", "Normal", "Portscan", "SSH-Patator"])      # fixed column order of the false-Unknown table
BASE_COLS = ["seed", "pseudo_class", "rule", "q", "detection", "macro_false_unknown", "n_known_classes_scored", "n_pseudo_val"]
MIN_VAL_PER_CLASS = 20
MIN_PSEUDO_VAL = 20            # a pseudo-unknown class needs at least this many validation flows in a seed, otherwise it is skipped for that seed and the skip is recorded
FROZEN_Q = 0.05
B_MIN_GAIN, B_MIN_SEEDS = 0.02, 4
OUT = "results/experiments/open_set_pseudo_unknown_v1"


def score_rule(rule: str, q: float, p_thr: np.ndarray, y_thr: np.ndarray, p_eval: np.ndarray, y_eval: np.ndarray, p_x: np.ndarray, n_classes: int) -> dict:
    """One rule at one q: thresholds from the THRESHOLD half (probabilities `p_thr`), measured on the EVALUATION half (`p_eval`, true classes `y_eval`) and on the pseudo-unknown flows `p_x`."""
    conf_t, pred_t = p_thr.max(axis=1), p_thr.argmax(axis=1)
    thr = global_threshold(conf_t, q) if rule == "A" else class_thresholds(conf_t, pred_t, n_classes, q, N_MIN).thresholds
    conf_e, pred_e = p_eval.max(axis=1), p_eval.argmax(axis=1)
    rej = reject(conf_e, pred_e, thr)
    fu = {k: float(rej[y_eval == k].mean()) for k in range(n_classes) if (y_eval == k).sum() >= MIN_VAL_PER_CLASS}
    det = float(reject(p_x.max(axis=1), p_x.argmax(axis=1), thr).mean())
    return {"detection": det, "macro_false_unknown": float(np.mean(list(fu.values()))), "false_unknown_by_class": fu}


def select_seed(config: dict, feature_sets: dict, seed: int, features: list[str]) -> tuple[list[dict], list[dict]]:
    """Validation-only: the inner-model scoring of both rules over the q grid for one seed. Returns (rows, skipped pseudo classes)."""
    cfg, sets, splits = seed_data(config, feature_sets, seed)
    target = cfg["data"]["target_column"]
    block = cfg["tier_study"]["block_size"]
    rows, skipped = [], []
    for x in PSEUDO:
        n_x = int((splits.val[target] == x).sum())
        if n_x < MIN_PSEUDO_VAL:
            skipped.append({"seed": seed, "pseudo_class": x, "n_pseudo_val": n_x, "reason": f"fewer than {MIN_PSEUDO_VAL} validation flows of the class in this seed"})
            logger.warning(f"seed {seed}: pseudo class {x} skipped ({n_x} validation flows)")
            continue
        keep_t, keep_v = splits.train[target] != x, splits.val[target] != x
        val_i, val_x = splits.val[keep_v].reset_index(drop=True), splits.val[~keep_v].reset_index(drop=True)
        dummy_test = val_i.head(2000)                                                    # train_and_evaluate wants a test frame: it gets validation flows, never the real test split
        no_zero_day = splits.unknown.iloc[:0]
        inner = dataclasses.replace(splits, train=splits.train[keep_t].reset_index(drop=True), val=val_i, test=dummy_test, unknown=no_zero_day)
        pred = {}
        train_and_evaluate(cfg, sets, str(TIER), False, inner, False, pred, features=features)
        model, pre = pred["model"], pred["preprocessor"]
        classes = list(pre.target_encoder.classes_)
        k = len(classes)
        p_val = model.predict_proba(pre.transform_features(val_i))
        y_val = pre.target_encoder.transform(val_i[target].astype(str))
        p_x = model.predict_proba(pre.transform_features(val_x))
        half = validation_halves(val_i, block, seed)                                      # True: calibration half; the other half is the threshold half
        halves_x = validation_halves(val_x, block, seed + 1)
        for rule in ("A", "B"):
            for q in Q_GRID:
                folds = []
                for thr_mask, ev_mask, xs in ((~half, half, halves_x), (half, ~half, ~halves_x)):       # two folds: thresholds on one half, scoring on the other
                    folds.append(score_rule(rule, q, p_val[thr_mask], y_val[thr_mask], p_val[ev_mask], y_val[ev_mask], p_x[xs] if xs.sum() else p_x, k))
                fu_by = {classes[c]: float(np.mean([f["false_unknown_by_class"][c] for f in folds if c in f["false_unknown_by_class"]])) for c in range(k)
                         if all(c in f["false_unknown_by_class"] for f in folds)}
                rows.append({"seed": seed, "pseudo_class": x, "rule": rule, "q": q, "detection": float(np.mean([f["detection"] for f in folds])),
                             "macro_false_unknown": float(np.mean(list(fu_by.values()))), "n_known_classes_scored": len(fu_by), "n_pseudo_val": int(len(val_x)),
                             **{f"fu_{c}": v for c, v in fu_by.items()}})
        logger.info(f"seed {seed}, pseudo class {x} ({n_x} validation flows): A(q=.05) detection {next(r for r in rows[::-1] if r['rule'] == 'A' and r['q'] == 0.05)['detection']:.3f}")
    return rows, skipped


def choose(val: pd.DataFrame) -> dict:
    """The pre-registered selection from the pooled validation results: q*_A, q*_B and whether B is supported."""
    val = val.assign(J=val["detection"] - val["macro_false_unknown"])
    per_rule = val.groupby(["rule", "q"])["J"].mean().reset_index()
    best = {}
    for rule in ("A", "B"):
        g = per_rule[per_rule["rule"] == rule].sort_values("q")
        top = g["J"].max()
        best[rule] = float(g[np.isclose(g["J"], top)]["q"].min())                       # ties: the smaller q
    seed_j = val.groupby(["rule", "q", "seed"])["J"].mean().reset_index()
    j_a = seed_j[(seed_j["rule"] == "A") & np.isclose(seed_j["q"], best["A"])].set_index("seed")["J"]
    j_b = seed_j[(seed_j["rule"] == "B") & np.isclose(seed_j["q"], best["B"])].set_index("seed")["J"]
    gain = (j_b - j_a)
    supported = bool(gain.mean() >= B_MIN_GAIN and (gain > 0).sum() >= B_MIN_SEEDS)
    return {"q_star_A": best["A"], "q_star_B": best["B"], "J_A": float(j_a.mean()), "J_B": float(j_b.mean()), "J_gain_B_over_A_mean": float(gain.mean()), "seeds_B_better": int((gain > 0).sum()),
            "n_seeds": int(len(gain)), "B_supported_by_validation_evidence": supported, "J_by_rule_q": {f"{r.rule}@{r.q}": float(r.J) for r in per_rule.itertuples()},
            "rule": "J = detection of the pseudo-unknown class - macro false-Unknown of the known classes, mean over seeds and pseudo classes; ties -> smaller q; B supported iff mean gain >= 0.02 and better in >= 4 of 5 seeds"}


def stage_select(args, out: Path) -> None:
    config, feature_sets = load_config(), load_feature_sets()
    features = load_rankings(resolve_path(config["feature_reduction"]["out_dir"]))["A_decorr"][:TIER]
    path = out / "pseudo_validation.csv"
    done = set(pd.read_csv(path)["seed"]) if path.exists() else set()
    for seed in args.seeds:
        if seed in done:
            logger.info(f"seed {seed}: done, skipped")
            continue
        rows, skipped = select_seed(config, feature_sets, seed, features)
        if skipped:
            pd.DataFrame(skipped).to_csv(out / "pseudo_skipped.csv", mode="a", header=not (out / "pseudo_skipped.csv").exists(), index=False)
        pd.DataFrame(rows).reindex(columns=BASE_COLS + [f"fu_{c}" for c in KNOWN]).to_csv(path, mode="a", header=not path.exists(), index=False)       # one column order for every pseudo class
    val = pd.read_csv(path)
    selection = choose(val)
    (out / "selection.json").write_text(json.dumps(selection, indent=1))
    logger.info(f"selection: {json.dumps({k: v for k, v in selection.items() if k != 'J_by_rule_q'})}")


def stage_evaluate(args, out: Path) -> None:
    sel = json.loads((out / "selection.json").read_text())
    config, feature_sets = load_config(), load_feature_sets()
    features = load_rankings(resolve_path(config["feature_reduction"]["out_dir"]))["A_decorr"][:TIER]
    fits = pd.read_csv(resolve_path("results/experiments/feature_reduction_v1/fits.csv"))
    rules = [("A_frozen", FROZEN_Q, "A"), ("A_pseudo", sel["q_star_A"], "A")] + ([("B_pseudo", sel["q_star_B"], "B")] if sel["B_supported_by_validation_evidence"] else [])
    files = {k: out / f"{k}.csv" for k in ("per_class", "overall", "thresholds", "integrity")}
    done = set(pd.read_csv(files["integrity"])["seed"]) if files["integrity"].exists() else set()
    for seed in args.seeds:
        if seed in done:
            continue
        pilot = fits[(fits["arm"] == "A_decorr") & (fits["method"] == "ranked") & (fits["tier"] == TIER) & (fits["seed"] == seed)].iloc[0]
        cfg, sets, splits = seed_data(config, feature_sets, seed)
        pred = {}
        res = train_and_evaluate(cfg, sets, str(TIER), True, splits, False, pred, features=features)
        model, pre = pred["model"], pred["preprocessor"]
        classes = [str(c) for c in pre.target_encoder.classes_]
        k = len(classes)
        cols = [*list(sets["feature_pool"]), "attack_cat"]
        p_val = np.asarray(pred["y_proba_val"])
        val_conf, val_pred = p_val.max(axis=1), p_val.argmax(axis=1)
        integrity = {"seed": seed, "accuracy": res["accuracy"], "pilot_accuracy": float(pilot["accuracy"]), "f1": res["f1"], "pilot_f1": float(pilot["f1"]),
                     "frozen_threshold": round(global_threshold(val_conf, FROZEN_Q), 5), "pilot_threshold": round(float(pilot["open_set_threshold"]), 5),
                     "threshold_equals_pipeline": abs(global_threshold(val_conf, FROZEN_Q) - float(pred["open_set_threshold"])) < 1e-12,
                     "test_hash_equals_pilot": frame_hash(splits.test, cols) == pilot["test_hash"], "unknown_hash_equals_pilot": frame_hash(splits.unknown, cols) == pilot["unknown_hash"]}
        if not (integrity["threshold_equals_pipeline"] and integrity["test_hash_equals_pilot"] and integrity["unknown_hash_equals_pilot"]
                and abs(res["accuracy"] - integrity["pilot_accuracy"]) < 1.5e-4 and abs(res["f1"] - integrity["pilot_f1"]) < 1.5e-4):
            raise RuntimeError(f"seed {seed}: the refit is not the pilot's fit: {integrity}")
        # thresholds are fixed from VALIDATION flows only; only now are the test and zero-day flows read
        y = np.asarray(pred["y_test"])
        p_test = np.asarray(pred["y_proba"])
        conf_k, pred_k = p_test.max(axis=1), p_test.argmax(axis=1)
        p_zero = model.predict_proba(pre.transform_features(splits.unknown))
        conf_z, pred_z = p_zero.max(axis=1), p_zero.argmax(axis=1)
        fam = splits.unknown["attack_cat"].to_numpy()
        closed = closed_set_table(y, pred_k, k)
        labels = np.r_[np.zeros(len(conf_k)), np.ones(len(conf_z))]
        ecdf = ClassECDF(val_conf, val_pred, k, N_MIN)
        score = {"A": 1 - np.r_[conf_k, conf_z], "B": 1 - np.r_[ecdf.score(conf_k, pred_k), ecdf.score(conf_z, pred_z)]}
        onehot = np.eye(k)[y]
        closed_auc = {"closed_auroc_macro_ovr": float(roc_auc_score(onehot[:, np.unique(y)], p_test[:, np.unique(y)], average="macro")),
                      "closed_pr_auc_macro": float(average_precision_score(onehot[:, np.unique(y)], p_test[:, np.unique(y)], average="macro"))}
        per_class, overall, thresholds = [], [], []
        for name, q, kind in rules:
            thr = global_threshold(val_conf, q) if kind == "A" else class_thresholds(val_conf, val_pred, k, q, N_MIN).thresholds
            auc = {"zd_auroc": float(roc_auc_score(labels, score[kind])), "zd_pr_auc": float(average_precision_score(labels, score[kind])), **closed_auc}
            rows, ov = evaluate_rule(name, q, thr, y, pred_k, conf_k, pred_z, conf_z, fam, classes, seed, closed, auc, float(reject(val_conf, val_pred, thr).mean()))
            per_class += rows
            overall.append(ov)
            thresholds += [{"seed": seed, "rule": name, "param": q, "class": c, "threshold": float(np.asarray(thr)[i] if np.ndim(thr) else thr)} for i, c in enumerate(classes)]
        logger.info(f"seed {seed}: " + "; ".join(f"{o['rule']}(q={o['param']}) detection {o['zero_day_detection']:.3f} false-Unknown {o['false_unknown_known_test']:.3f}" for o in overall))
        for name, rows in zip(("per_class", "overall", "thresholds", "integrity"), (per_class, overall, thresholds, [integrity])):
            pd.DataFrame(rows).to_csv(files[name], mode="a", header=not files[name].exists(), index=False)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["select", "evaluate"], required=True)
    ap.add_argument("--seeds", nargs="*", type=int, default=list(SEEDS))
    ap.add_argument("--out-dir", default=OUT)
    args = ap.parse_args()
    out = resolve_path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    add_file_logging(str(out / f"pseudo_unknown_{args.stage}.log"))
    (stage_select if args.stage == "select" else stage_evaluate)(args, out)


if __name__ == "__main__":
    main()
