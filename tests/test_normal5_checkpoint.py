"""The normal-5 reference model (a tagged variant of the default 9-class checkpoint) from committed files only: record, hashes, generated config, dashboard service."""
import hashlib
import json
import shutil

import pandas as pd
import pytest
import yaml

from dashboard.backend.prediction_service import PredictionService
from src.utils.config_loader import load_config
from tests.cic_fixture import ROOT

REF = ROOT / "handoff" / "checkpoints" / "reference_normal5"
RECORD = json.loads((ROOT / "handoff" / "checkpoints" / "reference_model_normal5.json").read_text())
SAMPLES = ROOT / "data" / "samples"


def _normal5_config():
    cfg = load_config()
    cfg["feature_selection"]["variant_tag"] = "_normal5"
    cfg["dashboard"]["feature_set"] = "58"
    return cfg


def test_checkpoint_files_match_the_recorded_sha256_and_carry_the_variant_tag():
    for name, art in RECORD["artifacts"].items():
        assert hashlib.sha256((REF / art["file"]).read_bytes()).hexdigest() == art["sha256"], name
        assert "_normal5" in art["file"]


def test_the_record_says_the_model_is_the_pilots_and_only_the_calibration_differs():
    rep = RECORD["reproduces_pilot_seed_42"]
    assert RECORD["label_scheme"] == "current" and RECORD["open_set_calibration"] == "normal" and RECORD["open_set_target"] == 0.05 and len(RECORD["classes"]) == 9
    assert rep["accuracy"]["match"] and rep["f1"]["match"] and rep["false_positive_rate"]["match"]                  # the same model as the pilot's seed-42 fit
    assert "match" not in rep["unknown_detection_rate"]                                                          # the pilot's detection rate belongs to the original calibration: not compared
    assert rep["n_test"] == 440580 and rep["n_zero_day"] == 879 and 0.99 < rep["unknown_detection_rate"]["checkpoint"] <= 1.0
    saved = json.loads((REF / "open_set_58_normal5.json").read_text())
    assert saved["calibration"] == "normal" and abs(saved["confidence_threshold"] - rep["open_set_threshold"]) < 1e-12
    assert rep["open_set_threshold"] < json.loads((ROOT / "handoff/checkpoints/reference/open_set_58.json").read_text())["confidence_threshold"]    # looser than the original rule


def test_the_generated_config_selects_the_calibration_variant_and_keeps_results_out_of_the_frozen_folders():
    cfg = yaml.safe_load((ROOT / "configs" / "current_normal5.yaml").read_text(encoding="utf-8"))
    assert cfg["feature_selection"]["variant_tag"] == "_normal5" and cfg["data"]["label_scheme"] == "current"
    assert cfg["open_set"]["calibration"] == "normal" and cfg["open_set"]["target_false_unknown_rate"] == 0.05
    assert cfg["paths"]["results_dir"] == "results/experiments/current_normal5_model_v1" and cfg["paths"]["models_dir"] == "models_saved"
    assert load_config()["open_set"]["calibration"] == "all_known"                                              # the default calibration is unchanged


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    models = tmp_path_factory.mktemp("models")
    (models / "xgboost").mkdir()
    for f in REF.iterdir():
        shutil.copy(f, models / "xgboost" / f.name)
    cfg = _normal5_config()
    cfg["paths"]["models_dir"] = str(models)
    cfg["dashboard"]["max_rows"] = 50
    return PredictionService(cfg)


def test_dashboard_service_serves_the_normal5_checkpoint(service):
    out = service.predict(pd.read_csv(SAMPLES / "sample_flows.csv").head(12))
    assert len(out) == 12 and all(r["narrative"].startswith("This flow was flagged as") and r["shap_top_features"] for r in out)
    assert service.features == RECORD["features"] and {r["prediction"] for r in out} <= set(RECORD["classes"]) | {"Unknown"}
