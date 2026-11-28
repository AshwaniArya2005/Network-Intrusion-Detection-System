"""The committed reference checkpoint (handoff/checkpoints/reference/) and the dashboard sample flows: files match their recorded SHA-256, the samples cover the
feature pool, and the dashboard service loads the checkpoint and explains sample flows. Uses only committed files (no dataset needed)."""
import hashlib
import json
import shutil

import pandas as pd
import pytest

from dashboard.backend.prediction_service import PredictionService
from src.utils.config_loader import load_config, load_feature_sets
from tests.cic_fixture import ROOT

REF = ROOT / "handoff" / "checkpoints" / "reference"
RECORD = json.loads((ROOT / "handoff" / "checkpoints" / "reference_model.json").read_text())
SAMPLES = ROOT / "data" / "samples"


def test_checkpoint_files_match_the_recorded_sha256():
    for name, art in RECORD["artifacts"].items():
        assert hashlib.sha256((REF / art["file"]).read_bytes()).hexdigest() == art["sha256"], name


def test_the_record_says_the_checkpoint_reproduces_the_pilot_and_names_the_per_class_false_unknown_rates():
    rep = RECORD["reproduces_pilot_seed_42"]
    assert all(v["match"] for v in rep.values() if isinstance(v, dict) and "match" in v)
    assert rep["n_test"] == 440580 and rep["n_zero_day"] == 879
    assert set(rep["false_unknown_by_class"]) >= {"Normal", "DoS Slowhttptest", "SSH-Patator"} and 0 < rep["false_unknown_overall"] < 0.2


def test_sample_flows_cover_the_feature_pool_and_have_matching_answers():
    flows, answers = pd.read_csv(SAMPLES / "sample_flows.csv"), pd.read_csv(SAMPLES / "sample_flows_answers.csv")
    assert list(flows.columns) == load_feature_sets()["feature_pool"] and len(flows) == len(answers) == 60
    assert set(answers["source"]) == {"test", "zero-day"} and {"Normal", "Portscan", "Botnet"} <= set(answers["attack_cat"])


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    models = tmp_path_factory.mktemp("models")
    (models / "xgboost").mkdir()
    for f in REF.iterdir():
        shutil.copy(f, models / "xgboost" / f.name)
    cfg = load_config()
    cfg["paths"]["models_dir"] = str(models)
    cfg["dashboard"]["feature_set"] = str(RECORD["n_features"])
    cfg["dashboard"]["max_rows"] = 50
    return PredictionService(cfg)                          # joblib-loads the preprocessor of the committed checkpoint (its SHA-256 was checked above)


def test_dashboard_service_serves_the_committed_checkpoint(service):
    flows = pd.read_csv(SAMPLES / "sample_flows.csv").head(6)
    out = service.predict(flows)
    assert len(out) == 6 and all(r["narrative"].startswith("This flow was flagged as") and r["shap_top_features"] for r in out)
    assert service.features == RECORD["features"]
    assert {r["prediction"] for r in out} <= set(load_config()["narrative"]["suggested_actions"]) | {"Unknown"}


def test_zero_day_sample_flows_are_flagged_unknown(service):
    flows, answers = pd.read_csv(SAMPLES / "sample_flows.csv"), pd.read_csv(SAMPLES / "sample_flows_answers.csv")
    zero = flows[(answers["source"] == "zero-day").to_numpy()].head(8)
    assert all(r["is_unknown"] for r in service.predict(zero))


def test_api_fields_separate_the_closest_class_probability_from_the_open_set_decision(service):
    flows = pd.read_csv(SAMPLES / "sample_flows.csv")
    out = service.predict(flows.head(30))
    threshold = json.loads((REF / "open_set_58.json").read_text())["confidence_threshold"]
    assert any(r["is_unknown"] for r in out) and any(not r["is_unknown"] for r in out)                # the first 30 sample flows contain both decisions
    for r in out:
        assert r["open_set_threshold"] == pytest.approx(threshold) and r["top_known_class"] in service.preprocessor.target_encoder.classes_
        assert r["max_known_probability"] == pytest.approx(r["confidence"], abs=1e-4)
        if r["is_unknown"]:
            assert r["prediction"] == "Unknown" and r["open_set_decision"] == "rejected_below_threshold" and r["max_known_probability"] < threshold
            assert "below the rejection threshold of" in r["narrative"] and "confidence." not in r["narrative"].split(" Main reasons")[0]
            assert f"the closest known class is {r['top_known_class']}" in r["narrative"]
        else:
            assert r["prediction"] == r["top_known_class"] and r["open_set_decision"] == "accepted" and r["max_known_probability"] >= threshold
            assert "% confidence." in r["narrative"]


def test_service_prefers_a_json_preprocessor_and_gives_identical_predictions(service, tmp_path_factory):
    """The pickle-free path: the committed preprocessor saved as JSON (in a temp copy; the committed checkpoint is untouched) serves the same predictions."""
    models = tmp_path_factory.mktemp("models_json")
    (models / "xgboost").mkdir()
    for f in REF.iterdir():
        if f.name != "preprocessor_58.pkl":
            shutil.copy(f, models / "xgboost" / f.name)
    service.preprocessor.save_json(models / "xgboost" / "preprocessor_58.json")
    cfg = dict(service.config, paths=dict(service.config["paths"], models_dir=str(models)))
    json_service = PredictionService(cfg)                                    # no .pkl in that folder: it can only have loaded the JSON
    flows = pd.read_csv(SAMPLES / "sample_flows.csv").head(8)
    assert json_service.predict(flows) == service.predict(flows)


def test_committed_json_preprocessor_transforms_bit_for_bit_like_the_committed_pickle_and_its_hash_is_recorded():
    import joblib
    from src.preprocessing import Preprocessor
    assert hashlib.sha256((REF / "preprocessor_58.json").read_bytes()).hexdigest() == RECORD["artifacts"]["preprocessor_json"]["sha256"]
    assert b"\r\n" not in (REF / "preprocessor_58.json").read_bytes()                  # LF only: the same bytes (and hash) on every OS
    flows = pd.read_csv(SAMPLES / "sample_flows.csv")
    from_pickle = joblib.load(REF / "preprocessor_58.pkl")                              # its SHA-256 is checked in the first test of this file
    from_json = Preprocessor.load_json(REF / "preprocessor_58.json")
    assert (from_pickle.transform_features(flows) == from_json.transform_features(flows)).all()            # identical, not close
    assert list(from_pickle.target_encoder.classes_) == list(from_json.target_encoder.classes_) and from_pickle.feature_list == from_json.feature_list == RECORD["features"]


def test_service_serves_the_committed_checkpoint_from_the_json_alone(tmp_path):
    (tmp_path / "xgboost").mkdir()
    for f in REF.iterdir():
        if f.name != "preprocessor_58.pkl":                                          # no pickle in the folder: only the committed JSON can have been loaded
            shutil.copy(f, tmp_path / "xgboost" / f.name)
    cfg = load_config()
    cfg["paths"]["models_dir"] = str(tmp_path)
    cfg["dashboard"].update(feature_set=str(RECORD["n_features"]), max_rows=50)
    flows = pd.read_csv(SAMPLES / "sample_flows.csv").head(4)
    assert len(PredictionService(cfg).predict(flows)) == 4
