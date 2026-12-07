"""Feature-reduction study on the corrected CIC-IDS2017: how far can the feature set shrink without losing closed-set performance, zero-day detection or explanation stability?

    python pipelines/run_feature_reduction_study.py --step rank                       # rank the features once (training data of the seed-42 split only)
    python pipelines/run_feature_reduction_study.py --step run [--seeds 42 43 ...] [--parts ranked baselines dstport original probe] [--smoke]

Arms (all trained with the same hyperparameters, split, validation threshold procedure and test set; the ranking is computed once and shared by every seed):
  A_decorr       pool of ~53 features: the 83 CICFlowMeter features minus those correlated above `feature_reduction.corr_threshold` with a better-ranked one; ranked by mutual
                 information on a CLASS-BALANCED training sample. Tiers: the whole pool and the top-N of `feature_reduction.tiers`.            (part: ranked)
  A baselines    on the same pool and tiers: `random_draws` random subsets per (seed, tier) (the subsets are recorded in fits.csv) and the worst-N features.  (part: baselines)
  C_no_dst_port  arm A without dst_port (a service identifier that can act as a shortcut), same tiers.                                      (part: dstport)
  port_only      one model on dst_port alone, a reference for how much the port explains by itself.                                         (part: portonly, opt-in)
  D_original83   the original design: all 83 features, mutual information on a random 20k-row sample, no decorrelation.                         (part: original)
  probe          mechanism probe on arm A: each feature ranked 21-30 removed one at a time from the 30-feature tier / added one at a time to the 20-feature tier. (part: probe, opt-in)

Outputs (all under feature_reduction.out_dir; nothing outside it is written):
  rankings/            the rankings, the dropped (redundant) features with the feature they duplicate, ranking_meta.json
  fits.csv             one row per trained model: every metric, per-class precision / recall / F1 / ROC-AUC / PR-AUC, open-set numbers, per-family zero-day detection, the feature list
  confusion_long.csv   the test confusion matrix of every fit (counts)
  unknown_routing.csv  where the held-out zero-day flows go: per family, the known class the closed-set model predicts and how many are flagged Unknown
  shap_importance.csv  mean |SHAP| per feature of every ranked fit
  curves_seed42.npz    thinned ROC and precision-recall curves of the seed-42 ranked fits
  class_mapping.json, run_manifest.json
A run resumes where it stopped: finished (arm, method, tier, draw, variant, seed) fits are skipped.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.metrics import auc, precision_recall_curve, roc_curve

from pipelines.run_tier_study import model_config, shap_with_bootstrap
from pipelines.train_pipeline import block_validation_splits, load_split_data, train_and_evaluate
from src.data_loader import load_dataset
from src.feature_selection import (balanced_decorrelated_ranking, class_balanced_sample, compute_feature_ranking, data_signature,
                                   decorrelate_ranking)
from src.preprocessing import Preprocessor
from src.utils.config_loader import choose_pool, load_config, load_feature_sets, resolve_path
from src.utils.logger import add_file_logging, get_logger

logger = get_logger(__name__)

ARMS = {"A_decorr": "A_decorr_balanced.csv", "C_no_dst_port": "C_no_dst_port.csv", "D_original83": "D_original83.csv"}
ALL_PARTS = ["ranked", "baselines", "dstport", "original", "portonly", "probe"]
DEFAULT_PARTS = ["ranked", "baselines", "dstport", "original"]   # the pilot scope: 28 fits per seed with 1 random draw; portonly and probe are run only when asked for
KEY = ["arm", "method", "tier", "draw", "variant", "seed"]


# ------------------------------------------------------------------ small helpers
def out_dir_of(config: dict, override: str | None = None) -> Path:
    d = resolve_path(override or config["feature_reduction"]["out_dir"])
    d.mkdir(parents=True, exist_ok=True)
    return d


def frame_hash(df: pd.DataFrame, columns: list[str]) -> str:
    """Order-sensitive hash of the given columns of `df`: equal hashes mean the same rows with the same values in the same order."""
    h = pd.util.hash_pandas_object(df[columns].reset_index(drop=True), index=False).to_numpy()
    return hashlib.sha256(h.tobytes()).hexdigest()[:16]


def file_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def append_csv(path: Path, rows: list[dict]) -> None:
    """Append rows to a CSV; a file keeps the columns it was created with (an unexpected new column is an error, not a silent schema change)."""
    if not rows:
        return
    df = pd.DataFrame(rows)
    if Path(path).exists():
        cols = list(pd.read_csv(path, nrows=0).columns)
        extra = [c for c in df.columns if c not in cols]
        if extra:
            raise RuntimeError(f"{Path(path).name}: unexpected new columns {extra}")
        df.reindex(columns=cols).to_csv(path, mode="a", header=False, index=False)
    else:
        df.to_csv(path, index=False)


def seed_data(config: dict, feature_sets: dict, seed: int, model_type: str = "xgboost"):
    """(config, feature_sets, splits) of one seed: the dataset is loaded once; the seed changes the model, the per-class training cap sample and the validation blocks.
    The temporal train/test split itself does not depend on the seed. Same procedure as run_tier_study.prepare, without its second dataset load."""
    cfg = model_config(copy.deepcopy(config), model_type, seed)
    df = load_dataset(cfg)
    splits = load_split_data(cfg, use_official_split=True, df=df)
    splits = block_validation_splits(cfg, splits, seed, cfg["tier_study"]["block_size"], cfg["tier_study"]["buffer"], df=df)
    cfg, sets = choose_pool(cfg, feature_sets, splits.train.columns)
    return cfg, sets, splits


# ------------------------------------------------------------------ step: rank
def build_rankings(config: dict, feature_sets: dict, out: Path) -> dict:
    """Rank the features using the TRAINING part of the seed-42 block-grouped split only (never validation, test or zero-day rows)."""
    fr = config["feature_reduction"]
    seed = fr["ranking_seed"]
    cfg, sets, splits = seed_data(config, feature_sets, seed, model_type=config["model"]["type"])
    train, pool, target = splits.train, list(sets["feature_pool"]), cfg["data"]["target_column"]
    rdir = out / "rankings"
    rdir.mkdir(exist_ok=True)

    mi, kept, dropped, counts = balanced_decorrelated_ranking(train, pool, target, fr["ranking_per_class"], fr["corr_threshold"], seed)
    kept.rename("mi").rename_axis("feature").reset_index().to_csv(rdir / ARMS["A_decorr"], index=False)
    mi.rename("mi").rename_axis("feature").reset_index().to_csv(rdir / "A_mi_all_features.csv", index=False)
    dropped.to_csv(rdir / "A_dropped_features.csv", index=False)
    if "dst_port" not in kept.index or (dropped["kept_twin"] == "dst_port").any():
        raise RuntimeError("arm C assumes dst_port is kept and duplicates no dropped feature (mutual information is per feature, so removing it leaves every other score unchanged)")
    kept.drop("dst_port").rename("mi").rename_axis("feature").reset_index().to_csv(rdir / ARMS["C_no_dst_port"], index=False)

    original = compute_feature_ranking(train, pool, target, max_rows=cfg["feature_selection"]["ranking_max_rows"], seed=seed)
    original.rename("mi").rename_axis("feature").reset_index().to_csv(rdir / ARMS["D_original83"], index=False)
    old = resolve_path("results/rankings/feature_ranking_mutual_info_blockval.csv")
    matches_old = bool(old.exists() and list(pd.read_csv(old)["feature"]) == list(original.index))

    sample = class_balanced_sample(train, target, fr["ranking_per_class"], seed)
    X, _ = Preprocessor(feature_list=pool, target_column=target).fit(sample).transform(sample)
    sensitivity = {str(t): int(len(decorrelate_ranking(mi, X, pool, t)[0])) for t in (0.90, 0.95, 0.99)}
    meta = {"ranking_seed": seed, "n_train_rows": int(len(train)), "train_rows_per_class": train[target].value_counts().sort_index().to_dict(),
            "ranking_sample_rows_per_class": {k: int(v) for k, v in counts.items()}, "corr_threshold": fr["corr_threshold"], "pool_size_before": len(pool),
            "pool_size_after_A": int(len(kept)), "kept_features_by_threshold": sensitivity, "n_dropped": int(len(dropped)),
            "original_ranking_reproduces_earlier_tier_study_ranking": matches_old, "train_signature": data_signature(train, seed, "feature_reduction"),
            "uses": "training split only (the validation, test and zero-day rows are never read)"}
    (rdir / "ranking_meta.json").write_text(json.dumps(meta, indent=2))
    logger.info(f"Rankings written to {rdir}: pool {len(pool)} -> {len(kept)} features after decorrelation at {fr['corr_threshold']}; sensitivity {sensitivity}; "
                f"original ranking matches the earlier tier-study ranking: {matches_old}")
    return meta


def load_rankings(out: Path) -> dict[str, list[str]]:
    rdir = out / "rankings"
    missing = [f for f in ARMS.values() if not (rdir / f).exists()]
    if missing:
        raise FileNotFoundError(f"rankings missing in {rdir}: {missing}; run --step rank first")
    return {arm: list(pd.read_csv(rdir / f)["feature"]) for arm, f in ARMS.items()}


# ------------------------------------------------------------------ step: run
def make_jobs(seed: int, rk: dict[str, list[str]], fr: dict, parts: list[str], smoke: bool):
    tiers = [15] if smoke else list(fr["tiers"])
    draws = 1 if smoke else fr["random_draws"]
    A, C, D = rk["A_decorr"], rk["C_no_dst_port"], rk["D_original83"]

    def ranked(arm, ranking):
        for t in ["all", *tiers]:
            n = len(ranking) if t == "all" else min(t, len(ranking))
            yield dict(arm=arm, method="ranked", tier=n, draw=0, variant="", features=ranking[:n], shap=True)

    if "ranked" in parts:
        yield from ranked("A_decorr", A)
    if "baselines" in parts:
        for n in tiers:
            for d in range(draws):
                pick = set(np.random.default_rng([seed, n, d, 20261127]).choice(A, size=n, replace=False))
                yield dict(arm="A_decorr", method="random", tier=n, draw=d, variant="", features=[f for f in A if f in pick], shap=False)
            yield dict(arm="A_decorr", method="worst", tier=n, draw=0, variant="", features=A[-n:], shap=False)
    if "dstport" in parts:
        yield from ranked("C_no_dst_port", C)
    if "portonly" in parts:
        yield dict(arm="A_decorr", method="port_only", tier=1, draw=0, variant="dst_port", features=["dst_port"], shap=False)
    if "original" in parts:
        yield from ranked("D_original83", D)
    if "probe" in parts:
        lo, hi = fr["probe"]["low_tier"], fr["probe"]["high_tier"]
        candidates = A[lo:hi]                      # the features ranked lo+1 .. hi
        for f in (candidates[:1] if smoke else candidates):
            yield dict(arm="A_decorr", method="probe_drop", tier=hi - 1, draw=0, variant=f, features=[x for x in A[:hi] if x != f], shap=False)
            yield dict(arm="A_decorr", method="probe_add", tier=lo + 1, draw=0, variant=f, features=A[:lo] + [f], shap=False)


def thin(x: np.ndarray, y: np.ndarray, n: int = 400, log: bool = False):
    """Keep about n points of a curve whose x is ascending, spread over the x axis (log-spaced near 0 when `log`, so the knee of a ROC curve at tiny false-positive rates survives)
    and evenly over the points; the curves are only for plotting (the AUCs in fits.csv are exact)."""
    grid = np.unique(np.r_[0.0, np.geomspace(1e-6, 1.0, n // 2)]) if log else np.linspace(0.0, 1.0, n // 2)
    idx = np.unique(np.r_[np.linspace(0, len(x) - 1, n // 2).astype(int), np.searchsorted(x, grid).clip(0, len(x) - 1), len(x) - 1])
    return x[idx].astype("float32"), y[idx].astype("float32")


class Run:
    """Per-process state: output paths, the fits already done, the class mapping and the test-set identity seen so far."""

    def __init__(self, out: Path):
        self.out = out
        self.fits, self.conf, self.route, self.shap = (out / n for n in ("fits.csv", "confusion_long.csv", "unknown_routing.csv", "shap_importance.csv"))
        self.curves_path = out / "curves_seed42.npz"
        self.curves = dict(np.load(self.curves_path)) if self.curves_path.exists() else {}
        self.done = set()
        if self.fits.exists():
            d = pd.read_csv(self.fits, usecols=KEY, keep_default_na=False)
            self.done = {tuple(r) for r in zip(d.arm, d.method, d.tier.astype(int), d.draw.astype(int), d.variant.astype(str), d.seed.astype(int))}
        self.manifest_path = out / "run_manifest.json"
        self.manifest = json.loads(self.manifest_path.read_text()) if self.manifest_path.exists() else {"test_hash": None, "unknown_hash": None, "invocations": []}
        self.mapping_path = out / "class_mapping.json"

    def check_split(self, splits, pool: list[str]) -> tuple[str, str]:
        """The temporal test split and the zero-day flows must be identical in every seed and arm: compare their hashes with those recorded by the first seed."""
        cols = [*pool, "attack_cat"]
        test_hash, unknown_hash = frame_hash(splits.test, cols), frame_hash(splits.unknown, cols)
        for name, value in (("test_hash", test_hash), ("unknown_hash", unknown_hash)):
            if self.manifest[name] is None:
                self.manifest[name] = value
            elif self.manifest[name] != value:
                raise RuntimeError(f"{name} changed between seeds ({self.manifest[name]} vs {value}): the test split is not identical across runs")
        return test_hash, unknown_hash

    def check_classes(self, classes: list[str], known: list[str], normal: str, unknown_families: list[str]) -> None:
        mapping = {"classes": classes, "index": {c: i for i, c in enumerate(classes)}, "normal": normal, "unknown_families": unknown_families}
        if classes != known:
            raise RuntimeError(f"class order {classes} is not the sorted known classes {known}")
        if self.mapping_path.exists():
            if json.loads(self.mapping_path.read_text()) != mapping:
                raise RuntimeError("class mapping differs from the one recorded by the first fit")
        else:
            self.mapping_path.write_text(json.dumps(mapping, indent=2))


def run_fit(cfg: dict, sets: dict, splits, job: dict, seed: int, run: Run, hashes: tuple[str, str], fr: dict,
            fit_idx: int | None = None, total_fits: int | None = None) -> None:
    features = list(job["features"])
    if len(set(features)) != len(features) or any(f not in splits.train.columns for f in features):
        raise RuntimeError(f"bad feature list for {job['arm']}/{job['method']}/{job['tier']}")
    if job["arm"] == "C_no_dst_port" and "dst_port" in features:
        raise RuntimeError("dst_port present in an arm that excludes it")
    progress_tag = f"fit {fit_idx}/{total_fits} " if fit_idx is not None and total_fits is not None else ""
    t0 = time.time()
    logger.info(f"[STAGE {progress_tag}seed={seed} arm={job['arm']} tier={len(features)}f] PREPROCESSING_AND_TRAINING started")
    sys.stdout.flush()
    pred: dict = {}
    res = train_and_evaluate(cfg, sets, str(len(features)), True, splits, False, pred, features=features)
    fit_s = time.time() - t0

    target, normal = cfg["data"]["target_column"], cfg["data"]["normal_category"]
    classes = [str(c) for c in pred["class_names"]]
    known = sorted(set(splits.train[target].astype(str)))
    families = sorted(set(splits.unknown["attack_cat"]))
    run.check_classes(classes, known, normal, families)
    k = len(classes)
    y, yp, proba = np.asarray(pred["y_test"]), np.asarray(pred["y_pred"]), np.asarray(pred["y_proba"])
    if proba.shape != (len(y), k) or not np.allclose(proba[:2000].sum(axis=1), 1.0, atol=1e-3) or not (yp == proba.argmax(axis=1)).all():
        raise RuntimeError("probabilities are not (n_test, n_classes), do not sum to 1, or disagree with the predicted class")
    cm = np.bincount(y * k + yp, minlength=k * k).reshape(k, k)
    if abs(np.trace(cm) / cm.sum() - res["accuracy"]) > 1.5e-4 or int(cm.sum()) != len(splits.test):
        raise RuntimeError("the confusion matrix does not reproduce the reported accuracy / test size")

    # threshold selection uses VALIDATION data only: recompute the quantile independently from the validation probabilities and require it to equal the threshold the pipeline applied
    calibration = cfg["open_set"].get("calibration", "all_known")
    val_conf_all = np.asarray(pred["y_proba_val"]).max(axis=1)
    val_labels = np.asarray(pred["val_labels"]).astype(str)
    calibration_mask = (val_labels == normal) if calibration == "normal" else np.ones(len(val_labels), dtype=bool)
    val_conf_calibration = val_conf_all[calibration_mask]
    expected_threshold = float(np.quantile(val_conf_calibration, cfg["open_set"]["target_false_unknown_rate"]))
    if abs(expected_threshold - float(pred["open_set_threshold"])) > 1e-12:
        raise RuntimeError(f"open-set threshold {pred['open_set_threshold']} is not the validation quantile {expected_threshold}")
    flags_all, is_unk_row = np.asarray(pred["open_set_is_unknown"]), np.asarray(pred["is_true_unknown"])
    unk_flag, known_flag = flags_all[is_unk_row], flags_all[~is_unk_row]
    conf_all, closed = np.asarray(pred["open_set_confidence"]), np.asarray(pred["open_set_closed_label"])
    fam = splits.unknown["attack_cat"].to_numpy()
    if len(unk_flag) != len(fam):
        raise RuntimeError("zero-day flag rows do not match the zero-day frame")
    true_known = np.asarray(splits.test[target].astype(str))
    val_fu = res.get("false_unknown_alarm_rate_val", float("nan"))
    calibration_val_fu = float((val_conf_calibration < float(pred["open_set_threshold"])).mean())

    row = {"arm": job["arm"], "method": job["method"], "tier": int(job["tier"]), "draw": int(job["draw"]), "variant": job["variant"], "seed": seed,
           "n_features": len(features), "features": ";".join(features), "features_hash": hashlib.sha1("|".join(features).encode()).hexdigest()[:10],
           "fit_seconds": round(fit_s, 1), "test_hash": hashes[0], "unknown_hash": hashes[1], "n_train": len(splits.train), "n_val": len(splits.val),
           "n_test": len(splits.test), "n_unknown": len(splits.unknown)}
    row.update({kk: v for kk, v in res.items() if isinstance(v, (int, float, np.floating)) and not isinstance(v, bool) and kk not in row})
    row.update(threshold_exact=float(pred["open_set_threshold"]), open_set_calibration=calibration,
               calibration_false_unknown_alarm_rate_val=calibration_val_fu,
               val_false_unknown_ok=bool(0.02 <= calibration_val_fu <= 0.06),
               known_conf_q05=float(np.quantile(conf_all[~is_unk_row], 0.05)), unknown_conf_median=float(np.median(conf_all[is_unk_row])))
    for f in families:
        row[f"detect_{f}"] = float(unk_flag[fam == f].mean())
        row[f"unknown_conf_median_{f}"] = float(np.median(conf_all[is_unk_row][fam == f]))
    for c in classes:
        m = true_known == c
        row[f"false_unknown_{c}"] = float(known_flag[m].mean()) if m.any() else float("nan")
    if not row["val_false_unknown_ok"]:
        logger.warning(f"validation false-unknown rate on the {calibration} calibration population {calibration_val_fu:.4f} is far from the "
                       f"{cfg['open_set']['target_false_unknown_rate']} target (all-known validation rate={val_fu:.4f})")

    logger.info(f"[STAGE {progress_tag}seed={seed} tier={len(features)}f] EVALUATION_DONE ({fit_s:.1f}s): "
                f"acc={res['accuracy']:.4f} f1={res['f1']:.4f} fpr={res['false_positive_rate']:.4f} "
                f"val_calib_fu={calibration_val_fu:.4f} test_fu={res.get('false_unknown_alarm_rate', float('nan')):.4f} "
                f"zero_day={res.get('unknown_detection_rate', float('nan')):.4f}")
    sys.stdout.flush()

    meta = {kk: row[kk] for kk in ("arm", "method", "tier", "draw", "variant", "seed")}
    append_csv(run.conf, [{**meta, "true": classes[i], "pred": classes[j], "count": int(cm[i, j])} for i in range(k) for j in range(k) if cm[i, j]])
    routing = []
    for f in families:
        for ci, c in enumerate(classes):
            sel = (fam == f) & (closed[is_unk_row] == ci)
            if sel.any():
                routing.append({**meta, "family": f, "predicted_class": c, "n": int(sel.sum()), "n_flagged_unknown": int(unk_flag[sel].sum())})
    append_csv(run.route, routing)
    if job["shap"]:
        t_shap = time.time()
        logger.info(f"[STAGE {progress_tag}seed={seed} tier={len(features)}f] SHAP_START (shap_rows={fr['shap_rows']})")
        sys.stdout.flush()
        imp, _ = shap_with_bootstrap(pred["model"], pred["preprocessor"], splits.train, features, fr["shap_rows"], 1, seed)
        append_csv(run.shap, [{**meta, "feature": f, "importance": float(v)} for f, v in imp.items()])
        logger.info(f"[STAGE {progress_tag}seed={seed} tier={len(features)}f] SHAP_DONE ({time.time() - t_shap:.1f}s)")
        sys.stdout.flush()
    if seed == cfg["feature_reduction"]["ranking_seed"] and job["method"] == "ranked":
        aucs = []
        for ci, c in enumerate(classes):
            fpr, tpr, _ = roc_curve(y == ci, proba[:, ci])
            pr, rc, _ = precision_recall_curve(y == ci, proba[:, ci])
            aucs.append(auc(fpr, tpr))
            tag = f"{job['arm']}|{job['tier']}|{c}"
            run.curves[f"{tag}|roc_fpr"], run.curves[f"{tag}|roc_tpr"] = thin(fpr, tpr, log=True)
            run.curves[f"{tag}|pr_recall"], run.curves[f"{tag}|pr_precision"] = thin(rc[::-1], pr[::-1])
        if abs(float(np.mean(aucs)) - res["roc_auc_macro"]) > 1e-3:
            raise RuntimeError("ROC curves do not reproduce the reported macro AUC")
        np.savez_compressed(run.curves_path, **run.curves)
    append_csv(run.fits, [row])       # last: a fit counts as done only when all its other outputs are written
    run.done.add((row["arm"], row["method"], row["tier"], row["draw"], row["variant"], seed))
    logger.info(f"[{job['arm']}/{job['method']} tier={row['tier']} draw={row['draw']} {row['variant']}] seed={seed} acc={row['accuracy']:.4f} f1={row['f1']:.4f} "
                f"fpr={row['false_positive_rate']:.4f} zero-day={row.get('unknown_detection_rate', float('nan')):.3f} ({fit_s:.0f}s)")


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=resolve_path(".")).stdout.strip()
    except OSError:
        return "unknown"


def run_study(config: dict, feature_sets: dict, seeds: list[int], parts: list[str], out: Path, smoke: bool, model_type: str = "xgboost") -> None:
    fr = config["feature_reduction"]
    rank_dir = out.parent if smoke else out
    rankings = load_rankings(rank_dir)   # the rankings always live in the real output directory
    run = Run(out)
    import sklearn
    import xgboost
    declared = config["tier_study"].get("model_params") or {}
    model_params = dict(config["model"]["params"] if model_type == config["model"]["type"] else declared[model_type])
    # model_config applies each fit's seed as random_state, so record the declared
    # hyperparameters separately from that per-fit seed policy.
    model_params.pop("random_state", None)
    calibration = config["open_set"].get("calibration", "all_known")
    run.manifest["invocations"].append({"started": time.strftime("%Y-%m-%d %H:%M:%S"), "seeds": seeds, "parts": parts, "smoke": smoke, "model_type": model_type, "git_commit": git_commit(),
                                        "versions": {"xgboost": xgboost.__version__, "sklearn": sklearn.__version__, "pandas": pd.__version__},
                                        "ranking_files": {f: file_sha(rank_dir / "rankings" / f) for f in ARMS.values()},
                                        "config": {"feature_reduction": fr, "model": {"type": model_type, "params": model_params, "random_state_policy": "fit seed"}, "data": config["data"],
                                                   "open_set": {"calibration": calibration, "target_false_unknown_rate": config["open_set"]["target_false_unknown_rate"]},
                                        "block_validation": {"block_size": config["tier_study"]["block_size"], "buffer": config["tier_study"]["buffer"]}}})
    run.manifest_path.write_text(json.dumps(run.manifest, indent=2))
    pending_by_seed = {}
    for seed in seeds:
        jobs = [j for j in make_jobs(seed, rankings, fr, parts, smoke)]
        pending_by_seed[seed] = [j for j in jobs if (j["arm"], j["method"], int(j["tier"]), int(j["draw"]), j["variant"], seed) not in run.done]
    n_total = sum(len(v) for v in pending_by_seed.values())
    n_done = 0
    study_start = time.time()
    logger.info(f"Starting study: model={model_type}, seeds={seeds}, parts={parts}, total_pending_fits={n_total}, out={out}")
    sys.stdout.flush()
    for seed in seeds:
        todo = pending_by_seed[seed]
        if not todo:
            logger.info(f"seed {seed}: nothing to do")
            continue
        t_seed = time.time()
        logger.info(f"[STAGE seed={seed}] DATA_LOAD_AND_BLOCK_SPLIT started")
        sys.stdout.flush()
        cfg, sets, splits = seed_data(config, feature_sets, seed, model_type)
        hashes = run.check_split(splits, list(sets["feature_pool"]))
        run.manifest_path.write_text(json.dumps(run.manifest, indent=2))
        for job in todo:
            run_fit(cfg, sets, splits, job, seed, run, hashes, fr, fit_idx=n_done + 1, total_fits=n_total)
            n_done += 1
        logger.info(f"[SEED SUMMARY] seed={seed} done in {(time.time() - t_seed) / 60:.1f} min ({len(todo)} fits; total completed {n_done}/{n_total}, study elapsed {(time.time() - study_start) / 60:.1f} min)")
        sys.stdout.flush()
    run.manifest["invocations"][-1]["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    run.manifest_path.write_text(json.dumps(run.manifest, indent=2))
    logger.info(f"Feature-reduction run finished: {n_done} fits of {n_total} planned ({(time.time() - study_start) / 60:.1f} min total)")
    sys.stdout.flush()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--step", choices=["rank", "run"], required=True)
    parser.add_argument("--seeds", nargs="*", type=int, help="default: feature_reduction.pilot_seeds")
    parser.add_argument("--parts", nargs="*", choices=ALL_PARTS, default=DEFAULT_PARTS, help=f"default: {DEFAULT_PARTS}")
    parser.add_argument("--smoke", action="store_true", help="a few fits (seed 42, tier 15 only) into <out_dir>/_smoke to check the machinery; the pilot results are untouched")
    parser.add_argument("--out-dir")
    parser.add_argument("--model", default="xgboost", help="a model.type registered in src/models/model_factory.py (default xgboost, the reference). Another type uses "
                        "tier_study.model_params.<type> and, unless --out-dir is given, writes to <feature_reduction.out_dir>_<type> so it never mixes with the XGBoost pilot")
    args = parser.parse_args()
    config, feature_sets = load_config(), load_feature_sets()
    out = out_dir_of(config, args.out_dir or (None if args.model == "xgboost" else f"{config['feature_reduction']['out_dir'].rstrip('/')}_{args.model}"))
    add_file_logging(str(out / "feature_reduction.log"))
    if args.step == "rank":
        build_rankings(config, feature_sets, out)
        return
    seeds = args.seeds or ([42] if args.smoke else config["feature_reduction"]["pilot_seeds"])
    target = out / "_smoke" if args.smoke else out
    target.mkdir(exist_ok=True)
    run_study(config, feature_sets, seeds, args.parts, target, args.smoke, args.model)


if __name__ == "__main__":
    main()
