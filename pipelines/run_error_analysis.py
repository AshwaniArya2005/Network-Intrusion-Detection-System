"""Error analysis of the three classification problems of the baseline (Normal -> Portscan, Slowhttptest -> Normal, Slowloris <-> Slowhttptest), step 1: refit the baseline models and keep
every test flow's prediction.

    python pipelines/run_error_analysis.py --step fit [--seeds 42 43 44 45 46] [--configs A58 A20]

A58 = arm A of the feature-reduction study with the whole 58-feature decorrelated pool, A20 = its top-20 tier (where Slowhttptest recall is lowest). Each model is refitted exactly as in the
pilot (same seed, split, hyperparameters, validation-only open-set threshold) and must reproduce the recorded pilot metrics to 1e-12, otherwise the run stops: that also shows the optional
`data.include_meta` columns (raw flow identifiers, used for analysis only) change nothing. Nothing of the baseline is modified; everything is written under
results/experiments/error_analysis_v1/:

  _predictions/pred_<config>_seed<s>.parquet   per test flow: true / predicted class index and the 9 class probabilities (local, git-ignored: ~15 MB each)
  test_meta.parquet                            per test flow: raw identifiers (flow id, IPs, ports, timestamp, "Attempted" marker), class label, dst_port (the test frame is identical for every seed)
  class_mapping.json

Analysis of the saved predictions: scripts/error_analysis_report.py; independent verification of the AUC / ROC figures: scripts/verify_roc_auc.py.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from pipelines.run_feature_reduction_study import load_rankings
from pipelines.run_tier_study import model_config
from pipelines.train_pipeline import block_validation_splits, load_split_data, train_and_evaluate
from src.data_loader import load_dataset
from src.utils.config_loader import choose_pool, load_config, load_feature_sets, resolve_path
from src.utils.logger import add_file_logging, get_logger

logger = get_logger(__name__)

OUT = "results/experiments/error_analysis_v1"
CONFIGS = {"A58": None, "A20": 20}          # name -> number of top-ranked features (None = the whole pool)
CHECK = ("accuracy", "f1", "false_positive_rate", "unknown_detection_rate", "unknown_auroc")


def seed_data_meta(config: dict, feature_sets: dict, seed: int):
    """Same as pipelines/run_feature_reduction_study.seed_data, with the raw-identifier columns (`meta_*`) kept in every frame (analysis only; never features)."""
    cfg = model_config(copy.deepcopy(config), "xgboost", seed)
    cfg["data"]["include_meta"] = True
    df = load_dataset(cfg)
    splits = load_split_data(cfg, use_official_split=True, df=df)
    splits = block_validation_splits(cfg, splits, seed, cfg["tier_study"]["block_size"], cfg["tier_study"]["buffer"], df=df)
    cfg, sets = choose_pool(cfg, feature_sets, splits.train.columns)
    return cfg, sets, splits


def fit_step(config: dict, feature_sets: dict, seeds: list[int], names: list[str], out: Path) -> None:
    fr = config["feature_reduction"]
    ranking = load_rankings(resolve_path(fr["out_dir"]))["A_decorr"]
    recorded = pd.read_csv(resolve_path(fr["out_dir"]) / "fits.csv", keep_default_na=False, na_values=[""])
    pdir = out / "_predictions"
    pdir.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        todo = [n for n in names if not (pdir / f"pred_{n}_seed{seed}.parquet").exists()]
        need_meta = seed == fr["ranking_seed"] and not (out / "test_meta.parquet").exists()
        if not todo and not need_meta:
            logger.info(f"seed {seed}: nothing to do")
            continue
        t0 = time.time()
        cfg, sets, splits = seed_data_meta(config, feature_sets, seed)
        if need_meta:
            meta_cols = [c for c in splits.test.columns if c.startswith("meta_")] + ["attack_cat", "dst_port"]
            splits.test[meta_cols].reset_index(drop=True).to_parquet(out / "test_meta.parquet", index=False)
        for name in todo:
            features = ranking if CONFIGS[name] is None else ranking[:CONFIGS[name]]
            pred: dict = {}
            res = train_and_evaluate(cfg, sets, str(len(features)), True, splits, False, pred, features=features)
            row = recorded[(recorded.arm == "A_decorr") & (recorded.method == "ranked") & (recorded.tier == len(features)) & (recorded.seed == seed)].iloc[0]
            for m in CHECK:
                if abs(res[m] - row[m]) > 1e-12:
                    raise RuntimeError(f"{name} seed {seed}: refit {m}={res[m]} differs from the recorded pilot fit {row[m]}")
            classes = [str(c) for c in pred["class_names"]]
            mapping = {"classes": classes, "index": {c: i for i, c in enumerate(classes)}}
            if (out / "class_mapping.json").exists():
                if json.loads((out / "class_mapping.json").read_text()) != mapping:
                    raise RuntimeError("class mapping changed between fits")
            else:
                (out / "class_mapping.json").write_text(json.dumps(mapping, indent=2))
            df = pd.DataFrame(pred["y_proba"].astype("float32"), columns=[f"p_{c}" for c in classes])
            df["true"], df["pred"] = pred["y_test"].astype("int8"), pred["y_pred"].astype("int8")
            df.to_parquet(pdir / f"pred_{name}_seed{seed}.parquet", index=False)
            logger.info(f"[{name}] seed={seed}: refit reproduces the pilot fit (acc={res['accuracy']:.4f}, f1={res['f1']:.4f}); predictions saved")
        logger.info(f"seed {seed} done in {(time.time() - t0) / 60:.1f} min")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", choices=["fit"], required=True)
    ap.add_argument("--seeds", nargs="*", type=int, default=None, help="default: feature_reduction.pilot_seeds")
    ap.add_argument("--configs", nargs="*", choices=list(CONFIGS), default=list(CONFIGS))
    a = ap.parse_args()
    config, feature_sets = load_config(), load_feature_sets()
    out = resolve_path(OUT)
    out.mkdir(parents=True, exist_ok=True)
    add_file_logging(str(out / "error_analysis.log"))
    fit_step(config, feature_sets, a.seeds or config["feature_reduction"]["pilot_seeds"], a.configs, out)


if __name__ == "__main__":
    main()
