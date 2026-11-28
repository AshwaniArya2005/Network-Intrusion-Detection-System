"""Train, save and verify the REFERENCE model the dashboard serves, and regenerate the dashboard's sample flows.

    python scripts/make_reference_checkpoint.py            # train (~3 min incl. data loading), verify against the pilot, write the record and the samples
    python scripts/make_reference_checkpoint.py --check    # no training: verify the artifacts already in models_saved/ (e.g. copied from handoff/checkpoints/reference/)

Reference model = XGBoost, seed 42, the 58 decorrelated features of arm A of the feature-reduction study, trained exactly like the pilot fit
(`pipelines/run_feature_reduction_study.seed_data` + `train_and_evaluate`). The artifacts go where the dashboard looks for them
(models_saved/xgboost/: xgboost_58_closed.json, preprocessor_58.pkl, open_set_58.json, calibration_58.json, class_reference_58.npz; set `dashboard.feature_set: "58"`).

Verification (works from the SAVED files, not from the training run): the saved model's accuracy, macro F1, Normal false-positive rate and zero-day detection
(max probability below the saved threshold) on the temporal test split must equal the pilot's seed-42 fit (results/experiments/feature_reduction_v1/fits.csv,
arm A_decorr, ranked, 58 features). Writes handoff/checkpoints/reference_model.json (SHA-256 of every artifact, versions, commit, reproduced numbers) and
data/samples/sample_flows.csv + sample_flows_answers.csv (60 flows of the test split / zero-day set, raw feature columns, for the dashboard upload form).

Security: preprocessor_58.pkl is a joblib pickle; only load a checkpoint you trained yourself or got from the project owner (check the SHA-256 in the record).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost

from pipelines.run_feature_reduction_study import load_rankings, seed_data
from pipelines.run_xai_study import train_and_save
from src.models.model_factory import create_model
from src.utils.config_loader import get_dashboard_paths, get_models_dir, load_config, load_feature_sets, resolve_path

SEED, TIER = 42, 58
RECORD = Path("handoff/checkpoints/reference_model.json")
SAMPLES = Path("data/samples")
PER_KNOWN, PER_ZERO_DAY = 5, {"Botnet": 8, "Web Attack": 4, "Infiltration": 3}
TOL = 1e-4                                                         # the pilot table is rounded to 4 decimals


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def artifact_paths(cfg: dict) -> dict[str, Path]:
    model_path, pre_path = get_dashboard_paths(cfg)
    d = model_path.parent
    return {"model": model_path, "preprocessor": pre_path, "open_set_threshold": d / f"open_set_{TIER}.json",
            "calibration": d / f"calibration_{TIER}.json", "class_reference": d / f"class_reference_{TIER}.npz"}


def pilot_row() -> pd.Series:
    fits = pd.read_csv(resolve_path("results/experiments/feature_reduction_v1/fits.csv"))
    row = fits[(fits["arm"] == "A_decorr") & (fits["method"] == "ranked") & (fits["tier"] == TIER) & (fits["seed"] == SEED)]
    assert len(row) == 1, "the pilot fit (A_decorr, ranked, 58 features, seed 42) is not unique in fits.csv"
    return row.iloc[0]


def verify(cfg: dict, splits, paths: dict[str, Path]) -> dict:
    """Numbers of the SAVED artifacts on the test split and the zero-day flows, next to the pilot's."""
    missing = [str(p) for p in paths.values() if not p.exists()]
    if missing:
        raise SystemExit(f"checkpoint files missing: {missing}. Run without --check to train them.")
    pre = joblib.load(paths["preprocessor"])        # our own artifact (see the module docstring)
    model = create_model(cfg["model"]["type"], cfg["model"]["params"])
    model.load(str(paths["model"]))
    threshold = json.loads(paths["open_set_threshold"].read_text())["confidence_threshold"]
    X, y = pre.transform(splits.test)
    proba = model.predict_proba(X)
    pred = proba.argmax(axis=1)
    classes = list(pre.target_encoder.classes_)
    normal = classes.index(cfg["data"]["normal_category"])
    from sklearn.metrics import f1_score
    unknown_proba = model.predict_proba(pre.transform_features(splits.unknown))
    got = {"accuracy": float((pred == y).mean()), "f1": float(f1_score(y, pred, average="macro")),
           "false_positive_rate": float((pred[y == normal] != normal).mean()), "unknown_detection_rate": float((unknown_proba.max(axis=1) < threshold).mean())}
    want = pilot_row()
    out = {k: {"checkpoint": round(v, 4), "pilot": round(float(want[k]), 4), "match": bool(abs(round(v, 4) - round(float(want[k]), 4)) <= TOL)} for k, v in got.items()}
    out["n_test"], out["n_zero_day"], out["open_set_threshold"] = int(len(y)), int(len(unknown_proba)), float(threshold)
    # the false-Unknown rate is not the same for every class: the overall 5-8% is dominated by the three large classes
    flagged = proba.max(axis=1) < threshold
    by_class = pd.DataFrame({"class": [classes[i] for i in range(len(classes))],
                             "n_test": [int((y == i).sum()) for i in range(len(classes))],
                             "false_unknown_rate": [round(float(flagged[y == i].mean()), 4) for i in range(len(classes))]})
    d = resolve_path("results/experiments/reference_checkpoint")
    d.mkdir(parents=True, exist_ok=True)
    by_class.to_csv(d / "false_unknown_by_class.csv", index=False)
    out["false_unknown_by_class"] = dict(zip(by_class["class"], by_class["false_unknown_rate"]))
    out["false_unknown_overall"] = round(float(flagged.mean()), 4)
    return out


def write_samples(splits) -> None:
    rng = np.random.default_rng(SEED)
    features = list(load_feature_sets()["feature_pool"])
    parts = []
    for cls, g in splits.test.groupby("attack_cat"):
        parts.append(g.sample(min(PER_KNOWN, len(g)), random_state=int(rng.integers(1 << 31))).assign(source="test"))
    for cls, n in PER_ZERO_DAY.items():
        g = splits.unknown[splits.unknown["attack_cat"] == cls]
        parts.append(g.sample(min(n, len(g)), random_state=int(rng.integers(1 << 31))).assign(source="zero-day"))
    sample = pd.concat(parts).sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    SAMPLES.mkdir(parents=True, exist_ok=True)
    sample[features].to_csv(SAMPLES / "sample_flows.csv", index=False)
    pd.DataFrame({"flow_id": range(len(sample)), "attack_cat": sample["attack_cat"], "source": sample["source"]}).to_csv(SAMPLES / "sample_flows_answers.csv", index=False)


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=resolve_path(".")).stdout.strip()
    except OSError:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verify the existing artifacts in models_saved/ (SHA-256 against the committed record first, then the metrics) without training or rewriting anything")
    args = ap.parse_args()

    config, feature_sets = load_config(), load_feature_sets()
    config["dashboard"]["feature_set"] = str(TIER)
    cfg, sets, splits = seed_data(config, feature_sets, SEED)
    cfg["dashboard"]["feature_set"] = str(TIER)
    features = load_rankings(resolve_path(cfg["feature_reduction"]["out_dir"]))["A_decorr"][:TIER]
    assert len(features) == TIER and len(set(features)) == TIER

    if not args.check:
        train_and_save(cfg, sets, splits, features, get_models_dir(cfg).parent)        # -> models_saved/xgboost/*_58*
        write_samples(splits)
    paths = artifact_paths(cfg)
    if args.check and RECORD.exists():                 # never unpickle a file whose SHA-256 differs from the committed record
        expected = json.loads(RECORD.read_text())["artifacts"]
        bad = [k for k, p in paths.items() if p.exists() and sha256(p) != expected[k]["sha256"]]
        if bad:
            print(f"SHA-256 MISMATCH with {RECORD} for {bad}: these are not the committed checkpoint files (retrain with this script, or restore them from handoff/checkpoints/reference/).")
            return 2
    result = verify(cfg, splits, paths)
    ok = all(v["match"] for v in result.values() if isinstance(v, dict) and "match" in v)
    print(json.dumps(result, indent=1))
    if not args.check:
        record = {"description": "Reference model of the handoff: XGBoost, seed 42, the 58 decorrelated features (arm A of the feature-reduction study), temporal split.",
                  "git_commit": git_commit(), "seed": SEED, "n_features": TIER, "features": features,
                  "versions": {"xgboost": xgboost.__version__, "scikit-learn": sklearn.__version__, "pandas": pd.__version__, "numpy": np.__version__},
                  "artifacts": {k: {"file": p.name, "bytes": p.stat().st_size, "sha256": sha256(p)} for k, p in paths.items()},
                  "reproduces_pilot_seed_42": result, "dashboard_config": {"model.type": cfg["model"]["type"], "dashboard.feature_set": str(TIER)},
                  "note": "SHA-256 of a freshly trained model can differ on another CPU / library version even when the metrics match to 4 decimals; the metrics above are the portable check."}
        RECORD.parent.mkdir(parents=True, exist_ok=True)
        RECORD.write_text(json.dumps(record, indent=1))
        print(f"wrote {RECORD}")
    print("REPRODUCES THE PILOT" if ok else "MISMATCH WITH THE PILOT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
