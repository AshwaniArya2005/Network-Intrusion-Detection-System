"""Independent check that the open-set threshold of the seed-42 pilot fits (run before the per-fit assertion existed) was chosen on VALIDATION data only.

    python scripts/verify_pilot_thresholds.py

Refits two seed-42 models from the recorded feature lists (arm A at 15 features, arm D at 83), then checks that (1) the threshold the pipeline applied equals the 5% quantile of the max-probability
of the KNOWN VALIDATION flows recomputed here, (2) it equals the threshold recorded in fits.csv, and (3) the metrics reproduce the recorded ones exactly (also a determinism check).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from pipelines.run_feature_reduction_study import seed_data
from pipelines.train_pipeline import train_and_evaluate
from src.utils.config_loader import load_config, load_feature_sets, resolve_path

config, feature_sets = load_config(), load_feature_sets()
out = resolve_path(config["feature_reduction"]["out_dir"])
fits = pd.read_csv(out / "fits.csv", keep_default_na=False, na_values=[""])
cfg, sets, splits = seed_data(config, feature_sets, 42)
ok = True
for arm, tier in (("A_decorr", 15), ("D_original83", 83)):
    row = fits[(fits.arm == arm) & (fits.method == "ranked") & (fits.tier == tier) & (fits.seed == 42)].iloc[0]
    features = row.features.split(";")
    pred: dict = {}
    res = train_and_evaluate(cfg, sets, str(len(features)), True, splits, False, pred, features=features)
    quantile = float(np.quantile(np.asarray(pred["y_proba_val"]).max(axis=1), cfg["open_set"]["target_false_unknown_rate"]))
    thr = float(pred["open_set_threshold"])
    same_metrics = all(abs(res[m] - row[m]) < 1e-12 for m in ("accuracy", "f1", "false_positive_rate", "unknown_detection_rate", "unknown_auroc"))
    checks = {"threshold == validation quantile": abs(thr - quantile) < 1e-12, "threshold == recorded threshold_exact": abs(thr - row.threshold_exact) < 1e-12, "metrics reproduce the recorded fit": same_metrics}
    print(f"{arm} tier {tier}: threshold {thr:.10f} | validation quantile {quantile:.10f} | recorded {row.threshold_exact:.10f}")
    for name, passed in checks.items():
        print(f"   {'PASS' if passed else 'FAIL'}: {name}")
    ok &= all(checks.values())
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
