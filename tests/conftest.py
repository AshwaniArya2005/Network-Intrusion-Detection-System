
"""Shared fixtures. Every model-facing test is parametrized over MODEL_TYPES, so a
new model only needs its name added here to get the full contract test suite."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest
import yaml
from sklearn.datasets import make_classification

from src.models.model_factory import create_model
from tests.cic_fixture import cic_test_config, write_raw_cic


# The shipped default uses the slow_dos scheme with Normal-5% open-set
# calibration. Machinery tests use synthetic data without Slow classes or
# Normal validation flows, so they use the frozen 9-class reference settings.
# tests/test_default_config.py checks the real default configuration.
def _frozen_reference_config() -> str:
    cfg = yaml.safe_load(
        (Path(__file__).resolve().parents[1] / "configs" / "config.yaml")
        .read_text(encoding="utf-8")
    )
    cfg["data"]["label_scheme"] = "current"
    cfg["open_set"]["calibration"] = "all_known"
    cfg["feature_selection"]["variant_tag"] = ""

    path = Path(tempfile.mkdtemp(prefix="xai_ids_test_config_")) / "frozen_reference.yaml"
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return str(path)


os.environ["XAI_IDS_CONFIG"] = _frozen_reference_config()


MODEL_TYPES = ["xgboost", "random_forest", "logistic_regression", "mlp"]
N_FEATURES = 8
N_CLASSES = 3
FAST_PARAMS = {"n_estimators": 20, "max_depth": 3, "random_state": 0}


def params_for(model_type: str) -> dict:
    """Return fast test parameters supported by the selected model."""
    if model_type == "logistic_regression":
        return dict(FAST_PARAMS, max_iter=200)
    if model_type == "mlp":
        return dict(
            FAST_PARAMS,
            hidden_layer_sizes=(20, 10),
            max_iter=300,
            early_stopping=False,
            random_state=0,
        )
    return FAST_PARAMS


@pytest.fixture(scope="session")
def data():
    X, y = make_classification(
        n_samples=300,
        n_features=N_FEATURES,
        n_informative=5,
        n_classes=N_CLASSES,
        random_state=0,
    )
    return X, y


@pytest.fixture(scope="session")
def feature_names():
    return [f"f{i}" for i in range(N_FEATURES)]


@pytest.fixture(scope="session", params=MODEL_TYPES)
def model_type(request):
    return request.param


@pytest.fixture(scope="session")
def fitted_model(model_type, data):
    X, y = data
    return create_model(model_type, params_for(model_type)).fit(X, y)


@pytest.fixture(scope="session")
def cic_raw_dir(tmp_path_factory):
    """Five synthetic day CSVs in the real raw format, written once per session."""
    return write_raw_cic(tmp_path_factory.mktemp("cic_raw"))


@pytest.fixture(scope="session")
def cic_config(cic_raw_dir):
    """Project config pointing at the synthetic CIC day files."""
    return cic_test_config(cic_raw_dir)


@pytest.fixture(scope="session")
def cic_frame(cic_config):
    """Loaded frame: 83 features + attack_cat + label + split."""
    from src.data_loader import load_dataset
    return load_dataset(cic_config)


@pytest.fixture
def cic_run_base(cic_config, tmp_path):
    """Synthetic CIC config with all output paths redirected inside tmp_path."""
    import copy

    cfg = copy.deepcopy(cic_config)
    cfg["paths"].update(
        models_dir=str(tmp_path / "models"),
        results_dir=str(tmp_path / "results"),
        feature_ranking=str(tmp_path / "ranking_{source}.csv"),
        rating_dir=str(tmp_path / "rating"),
        processed_dir=str(tmp_path / "processed"),
    )
    cfg["logging"]["log_file"] = str(tmp_path / "pipeline.log")
    return cfg


@pytest.fixture
def run_config(cic_run_base):
    """Tiny model and single feature tier for fast pipeline tests."""
    cfg = cic_run_base
    cfg["model"]["params"] = {
        "n_estimators": 8,
        "max_depth": 3,
        "random_state": 0,
        "n_jobs": 1,
    }
    cfg["experiments"].update(feature_sets=["15"])
    cfg["feature_selection"]["active_set"] = "15"
    return cfg
