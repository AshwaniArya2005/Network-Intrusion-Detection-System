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

# The shipped default (configs/config.yaml) is the merged slow_dos scheme with the Normal-5% open-set calibration. The machinery tests below run on small synthetic data that has no
# Slow classes and no Normal validation flows, and they assert the untagged names of the frozen 9-class reference, so they run on that configuration: the same file with the three
# settings reset. tests/test_default_config.py checks the real default. Set at import time, before any test module calls load_config().
def _frozen_reference_config() -> str:
    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "configs" / "config.yaml").read_text(encoding="utf-8"))
    cfg["data"]["label_scheme"] = "current"
    cfg["open_set"]["calibration"] = "all_known"
    cfg["feature_selection"]["variant_tag"] = ""
    path = Path(tempfile.mkdtemp(prefix="xai_ids_test_config_")) / "frozen_reference.yaml"
    path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return str(path)


os.environ["XAI_IDS_CONFIG"] = _frozen_reference_config()


MODEL_TYPES = ["xgboost", "random_forest", "logistic_regression"]
N_FEATURES = 8
N_CLASSES = 3
FAST_PARAMS = {"n_estimators": 20, "max_depth": 3, "random_state": 0}


def params_for(model_type: str) -> dict:
    """FAST_PARAMS plus params only the given model accepts (max_iter is sklearn-LR-only;
    XGBoost warns about unused parameters)."""
    return dict(FAST_PARAMS, **({"max_iter": 200} if model_type == "logistic_regression" else {}))


@pytest.fixture(scope="session")
def data():
    X, y = make_classification(n_samples=300, n_features=N_FEATURES, n_informative=5,
                               n_classes=N_CLASSES, random_state=0)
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
    """Five synthetic day CSVs in the real raw format (tests/cic_fixture.py), written once per session."""
    return write_raw_cic(tmp_path_factory.mktemp("cic_raw"))


@pytest.fixture(scope="session")
def cic_config(cic_raw_dir):
    """The project config pointing at the synthetic day files (outputs are NOT redirected: tests that write must set their own paths)."""
    return cic_test_config(cic_raw_dir)


@pytest.fixture(scope="session")
def cic_frame(cic_config):
    """The loaded frame: 83 features + attack_cat + label + split, produced by the real loader."""
    from src.data_loader import load_dataset
    return load_dataset(cic_config)


@pytest.fixture
def cic_run_base(cic_config, tmp_path):
    """The project config on the synthetic CIC day files with every OUTPUT path inside tmp_path (nothing is written to the repository); settings otherwise as in configs/config.yaml."""
    import copy
    cfg = copy.deepcopy(cic_config)
    cfg["paths"].update(models_dir=str(tmp_path / "models"), results_dir=str(tmp_path / "results"), feature_ranking=str(tmp_path / "ranking_{source}.csv"),
                        rating_dir=str(tmp_path / "rating"), processed_dir=str(tmp_path / "processed"))
    cfg["logging"]["log_file"] = str(tmp_path / "pipeline.log")
    return cfg


@pytest.fixture
def run_config(cic_run_base):
    """`cic_run_base` with a tiny model and the single tier "15" (the fast default of the pipeline tests)."""
    cfg = cic_run_base
    cfg["model"]["params"] = {"n_estimators": 8, "max_depth": 3, "random_state": 0, "n_jobs": 1}
    cfg["experiments"].update(feature_sets=["15"])
    cfg["feature_selection"]["active_set"] = "15"
    return cfg
