"""The seed-44 reference model (a tagged variant of the default 9-class checkpoint) from committed files only: record, hashes, generated config, dashboard service."""
import hashlib
import json
import shutil

import pandas as pd
import pytest
import yaml

from dashboard.backend.prediction_service import PredictionService
from src.utils.config_loader import load_config
from tests.cic_fixture import ROOT

REF = ROOT / "handoff" / "checkpoints" / "reference_seed44"
RECORD = json.loads((ROOT / "handoff" / "checkpoints" / "reference_model_seed44.json").read_text())
SAMPLES = ROOT / "data" / "samples"


def _seed44_config():
    cfg = load_config()
    cfg["feature_selection"]["variant_tag"] = "_seed44"
    cfg["dashboard"]["feature_set"] = "58"
    return cfg


def test_checkpoint_files_match_the_recorded_sha256_and_carry_the_seed_tag():
    for name, art in RECORD["artifacts"].items():
        assert hashlib.sha256((REF / art["file"]).read_bytes()).hexdigest() == art["sha256"], name
        assert "_seed44" in art["file"]


def test_the_record_says_seed_44_reproduces_the_pilot_fit_of_that_seed():
    rep = RECORD["reproduces_pilot_seed_44"]
    assert RECORD["seed"] == 44 and RECORD["label_scheme"] == "current" and len(RECORD["classes"]) == 9
    assert all(v["match"] for v in rep.values() if isinstance(v, dict) and "match" in v)
    assert rep["n_test"] == 440580 and rep["n_zero_day"] == 879 and abs(rep["accuracy"]["checkpoint"] - 0.9946) < 1e-9


def test_the_generated_config_selects_the_seed_variant_and_keeps_results_out_of_the_frozen_folders():
    cfg = yaml.safe_load((ROOT / "configs" / "current_seed44.yaml").read_text(encoding="utf-8"))
    assert cfg["feature_selection"]["variant_tag"] == "_seed44" and cfg["data"]["label_scheme"] == "current"
    assert cfg["paths"]["results_dir"] == "results/experiments/current_seed44_model_v1" and cfg["paths"]["models_dir"] == "models_saved"


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    models = tmp_path_factory.mktemp("models")
    (models / "xgboost").mkdir()
    for f in REF.iterdir():
        shutil.copy(f, models / "xgboost" / f.name)
    cfg = _seed44_config()
    cfg["paths"]["models_dir"] = str(models)
    cfg["dashboard"]["max_rows"] = 50
    return PredictionService(cfg)


def test_dashboard_service_serves_the_seed_44_checkpoint(service):
    out = service.predict(pd.read_csv(SAMPLES / "sample_flows.csv").head(12))
    assert len(out) == 12 and all(r["narrative"].startswith("This flow was flagged as") and r["shap_top_features"] for r in out)
    assert service.features == RECORD["features"] and {r["prediction"] for r in out} <= set(RECORD["classes"]) | {"Unknown"}
