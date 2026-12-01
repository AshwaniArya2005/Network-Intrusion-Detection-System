"""The merged slow-DoS model with the Normal-5% open-set calibration (variant slow_dos_normal5), from committed files only."""
import hashlib
import json
import shutil

import pandas as pd
import pytest
import yaml

from dashboard.backend.prediction_service import PredictionService
from src.utils.config_loader import load_config
from tests.cic_fixture import ROOT

REF = ROOT / "handoff" / "checkpoints" / "reference_slow_dos_normal5"
RECORD = json.loads((ROOT / "handoff" / "checkpoints" / "reference_model_slow_dos_normal5.json").read_text())


def test_checkpoint_files_match_the_recorded_sha256_and_carry_the_variant_tag():
    for name, art in RECORD["artifacts"].items():
        assert hashlib.sha256((REF / art["file"]).read_bytes()).hexdigest() == art["sha256"], name
        assert "_slow_dos_normal5" in art["file"]


def test_the_record_says_merged_scheme_calibrated_on_normal_flows():
    rep = RECORD["reproduces_this_scheme"]
    assert RECORD["label_scheme"] == "slow_dos" and RECORD["open_set_calibration"] == "normal" and RECORD["open_set_target"] == 0.05
    assert "Slow DoS" in RECORD["classes"] and len(RECORD["classes"]) == 8
    assert rep["n_test"] == 440580 and rep["n_zero_day"] == 879 and rep["unknown_detection_rate"]["checkpoint"] > 0.99
    saved = json.loads((REF / "open_set_58_slow_dos_normal5.json").read_text())
    assert saved["calibration"] == "normal" and abs(saved["confidence_threshold"] - rep["open_set_threshold"]) < 1e-12


def test_the_generated_config_combines_the_scheme_and_the_calibration():
    cfg = yaml.safe_load((ROOT / "configs" / "slow_dos_normal5.yaml").read_text(encoding="utf-8"))
    assert cfg["data"]["label_scheme"] == "slow_dos" and cfg["feature_selection"]["variant_tag"] == "_normal5"
    assert cfg["open_set"]["calibration"] == "normal" and cfg["paths"]["results_dir"] == "results/experiments/slow_dos_normal5_model_v1"


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    models = tmp_path_factory.mktemp("models")
    (models / "xgboost").mkdir()
    for f in REF.iterdir():
        shutil.copy(f, models / "xgboost" / f.name)
    cfg = yaml.safe_load((ROOT / "configs" / "slow_dos_normal5.yaml").read_text(encoding="utf-8"))
    cfg["paths"]["models_dir"] = str(models)
    cfg["dashboard"]["feature_set"] = "58"
    cfg["dashboard"]["max_rows"] = 50
    return PredictionService(cfg)


def test_dashboard_service_serves_the_checkpoint(service):
    out = service.predict(pd.read_csv(ROOT / "data" / "samples" / "sample_flows.csv").head(12))
    assert len(out) == 12 and {r["prediction"] for r in out} <= set(RECORD["classes"]) | {"Unknown"}
