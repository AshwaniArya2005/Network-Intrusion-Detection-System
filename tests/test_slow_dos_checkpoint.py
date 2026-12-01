"""The slow_dos label scheme (Slowhttptest + Slowloris as one "Slow DoS" class) end to end from committed files only: config, artifact naming, checkpoint record and hashes, dashboard service."""
import copy
import hashlib
import json
import shutil

import pandas as pd
import pytest
import yaml

from dashboard.backend.prediction_service import PredictionService
from scripts.make_reference_checkpoint import artifact_paths, record_path
from src.utils.config_loader import get_label_scheme, load_config, scheme_tag
from tests.cic_fixture import ROOT

REF = ROOT / "handoff" / "checkpoints" / "reference_slow_dos"
RECORD = json.loads((ROOT / "handoff" / "checkpoints" / "reference_model_slow_dos.json").read_text())
SAMPLES = ROOT / "data" / "samples"


def _scheme_config():
    cfg = copy.deepcopy(load_config())
    cfg["data"]["label_scheme"] = "slow_dos"
    cfg["dashboard"]["feature_set"] = "58"
    return cfg


def test_the_scheme_merges_exactly_the_two_slow_classes_and_has_a_remediation_text():
    cfg = load_config()
    name, groups, hierarchical = get_label_scheme(_scheme_config())
    assert (name, groups, hierarchical) == ("slow_dos", {"Slow DoS": ["DoS Slowhttptest", "DoS Slowloris"]}, False)
    assert "Slow DoS" in cfg["narrative"]["suggested_actions"] and cfg["data"]["label_scheme"] == "current"      # the default stays the 9-class scheme


def test_artifact_and_record_names_carry_the_scheme_and_the_default_names_are_unchanged():
    default, merged = artifact_paths(load_config()), artifact_paths(_scheme_config())
    assert scheme_tag(_scheme_config()) == "_slow_dos" and scheme_tag(load_config()) == ""
    assert all("_slow_dos" in p.name for p in merged.values()) and not any("_slow_dos" in p.name for p in default.values())
    assert default["model"].name == "xgboost_58_closed.json" and merged["model"].name == "xgboost_58_closed_slow_dos.json"
    assert merged["open_set_threshold"].name == "open_set_58_slow_dos.json" and default["open_set_threshold"].name == "open_set_58.json"
    assert record_path(load_config()).name == "reference_model.json" and record_path(_scheme_config()).name == "reference_model_slow_dos.json"


def test_the_generated_config_selects_the_scheme_and_keeps_results_out_of_the_frozen_folders():
    cfg = yaml.safe_load((ROOT / "configs" / "slow_dos.yaml").read_text(encoding="utf-8"))
    assert cfg["data"]["label_scheme"] == "slow_dos" and cfg["paths"]["models_dir"] == "models_saved"
    assert cfg["paths"]["results_dir"] == "results/experiments/slow_dos_model_v1" and "results/metrics" not in json.dumps(cfg["paths"])


def test_checkpoint_files_match_the_recorded_sha256():
    for name, art in RECORD["artifacts"].items():
        assert hashlib.sha256((REF / art["file"]).read_bytes()).hexdigest() == art["sha256"], name


def test_the_record_describes_an_eight_class_model_evaluated_on_the_same_flows():
    rep = RECORD["reproduces_this_scheme"]
    assert RECORD["label_scheme"] == "slow_dos" and len(RECORD["classes"]) == 8 and "Slow DoS" in RECORD["classes"]
    assert not {"DoS Slowloris", "DoS Slowhttptest"} & set(RECORD["classes"])
    assert rep["n_test"] == 440580 and rep["n_zero_day"] == 879 and set(rep["false_unknown_by_class"]) == set(RECORD["classes"])
    assert rep["accuracy"]["checkpoint"] > 0.99 and rep["f1"]["checkpoint"] > 0.97


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    models = tmp_path_factory.mktemp("models")
    (models / "xgboost").mkdir()
    for f in REF.iterdir():
        shutil.copy(f, models / "xgboost" / f.name)
    cfg = _scheme_config()
    cfg["paths"]["models_dir"] = str(models)
    cfg["dashboard"]["max_rows"] = 50
    return PredictionService(cfg)


def test_dashboard_service_serves_the_merged_model_with_the_new_class_and_its_action(service):
    flows, answers = pd.read_csv(SAMPLES / "sample_flows.csv"), pd.read_csv(SAMPLES / "sample_flows_answers.csv")
    out = service.predict(flows.head(60))
    assert len(out) == 60 and all(r["narrative"].startswith("This flow was flagged as") for r in out)
    assert {r["prediction"] for r in out} <= set(RECORD["classes"]) | {"Unknown"} and service.features == RECORD["features"]
    slow = [r for r, a in zip(out, answers["attack_cat"]) if a in ("DoS Slowloris", "DoS Slowhttptest") and r["prediction"] == "Slow DoS"]
    assert slow and all("slow HTTP attacks" in r["narrative"] for r in slow)               # a confidently classified slow-DoS flow gets the merged class and its remediation text
