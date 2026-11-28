"""Configurable label schemes (`current`: no merge, `hierarchical`: attack-vs-normal then family): lookup, end-to-end pipeline, file naming."""
import numpy as np
import pytest

from pipelines.train_pipeline import generate_feature_ranking, load_split_data, train_and_evaluate
from src.models.hierarchical_model import HierarchicalModel
from src.models.model_factory import create_model
from src.preprocessing import add_merged_label
from src.utils.config_loader import choose_pool, get_label_scheme, load_feature_sets, resolve_path, scheme_tag, tagged

SCHEMES = ["current", "hierarchical"]


def test_default_scheme_merges_nothing(run_config):
    assert run_config["data"]["label_scheme"] == "current"
    assert get_label_scheme(run_config) == ("current", {}, False)
    assert get_label_scheme(dict(run_config, data=dict(run_config["data"], label_scheme="hierarchical")))[2] is True
    assert scheme_tag(run_config) == "" and tagged(run_config, "experiment_results.csv") == "experiment_results.csv"


def test_a_merge_group_relabels_only_its_members(cic_frame):
    merged = add_merged_label(cic_frame, {"Slow-DoS": ["DoS Slowloris", "DoS Slowhttptest"]})
    members = cic_frame["attack_cat"].isin(["DoS Slowloris", "DoS Slowhttptest"])
    assert set(merged.loc[members, "label_merged"]) == {"Slow-DoS"}
    assert (merged.loc[~members, "label_merged"] == cic_frame.loc[~members, "attack_cat"]).all()
    plain = add_merged_label(cic_frame, {})
    assert (plain["label_merged"] == plain["attack_cat"]).all()


def test_hierarchical_model_composes_valid_probabilities():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 4, 600)
    X = rng.normal(size=(600, 5)) + y[:, None]
    model = HierarchicalModel(lambda: create_model("xgboost", {"n_estimators": 8, "max_depth": 3}), normal_index=2).fit(X, y)
    proba = model.predict_proba(X)
    assert proba.shape == (600, 4) and np.allclose(proba.sum(axis=1), 1.0, atol=1e-5)
    assert (model.predict(X) == y).mean() > 0.5


@pytest.mark.parametrize("name", SCHEMES)
def test_pipeline_runs_end_to_end_for_each_scheme(run_config, name):
    run_config["data"]["label_scheme"] = name
    splits = load_split_data(run_config)
    config, fsets = choose_pool(run_config, load_feature_sets(), splits.train.columns)
    generate_feature_ranking(config, fsets, splits.train)
    result = train_and_evaluate(config, fsets, "15", True, splits)

    assert result["label_scheme"] == name
    assert {"fine_recall_Portscan", "fine_recall_Normal", "unknown_auroc"} <= set(result)
    model_dir = resolve_path(config["paths"]["models_dir"]) / "xgboost"
    tag = scheme_tag(config)
    assert (model_dir / f"preprocessor_15{tag}.pkl").exists() and (model_dir / f"open_set_15{tag}.json").exists()


def test_scheme_outputs_never_overwrite_the_defaults(run_config):
    other = dict(run_config, data=dict(run_config["data"], label_scheme="hierarchical"))
    assert tagged(other, "experiment_results.csv") == "experiment_results_hierarchical.csv"
    assert tagged(run_config, "experiment_results.csv") == "experiment_results.csv"
