"""Explanation study runner on small synthetic data: faithfulness, additivity and the audit through the dashboard's PredictionService."""
import numpy as np
import pandas as pd
import pytest

from pipelines import run_xai_study as rxs
from src.utils.config_loader import load_config, load_feature_sets


@pytest.fixture
def config(cic_run_base):
    cfg = cic_run_base
    cfg["model"]["params"] = {"n_estimators": 10, "max_depth": 3, "random_state": 0, "n_jobs": 1}
    cfg["tier_study"].update(block_size=100, buffer=20)
    return cfg


def test_faithfulness_and_additivity_run_for_every_tier(config):
    tables = rxs.run_faithfulness(config, load_feature_sets(), "base", seeds=(42,), n_boot=50, per_class=15, unknown_n=10)
    add, runs = tables["additivity"], tables["runs"]
    assert set(add["tier"]) == {"83", "30", "15"} and set(add["source"]) == {"test", "validation"}
    assert (add["max_abs_error"] < rxs.TOLERANCE).all() and (add["n_over_tolerance"] == 0).all()               # SHAP values + expected value reproduce the raw margin
    prim = runs[(runs["method"] == "top_minus_random") & (runs["k"] == 5) & (runs["baseline"] == "median") & (runs["stratum"] == "all")]
    assert len(prim) == 6 and (prim["ci_low"] <= prim["mean_drop"]).all() and (prim["mean_drop"] <= prim["ci_high"]).all()   # 3 tiers x 2 sources
    one = runs[(runs["method"] == "top") & (runs["k"] == 1) & (runs["baseline"] == "median") & (runs["stratum"] == "all") & (runs["tier"] == "83") & (runs["source"] == "test")].iloc[0]
    assert 0 <= one["flip_rate"] <= 1 and one["n"] <= 9 * 15 + 10
    assert set(runs["method"]) == {"top", "least", "random", "top_minus_random"}


def test_audit_runs_through_the_dashboard_service_and_reports_every_check(config, tmp_path):
    tables = rxs.run_audit(config, load_feature_sets(), "base", seeds=(42,), scratch=tmp_path / "scratch", per_class=4, unknown_n=6)
    n, summary = tables["narratives"], tables["summary"]
    assert len(n) > 10 and set(n["stratum"]) >= {"Normal"} and n["narrative"].str.startswith("This flow was flagged as").all()
    assert n["confidence_text_ok"].all() and n["confidence_json_ok"].all()                                       # Step 1: the quoted confidence is the model's probability
    assert n[n["is_unknown"]]["narrative"].str.contains("unrecognized").all()
    assert set(summary["stratum"]) >= {"all", "Normal"} and summary[summary["stratum"] == "all"]["n"].iloc[0] == len(n)
    assert {"a_cited_in_top_k", "b_cue_exact_cite", "c_categorical_cite", "d_action", "e_label", "f_consistent_of_determined"} <= set(summary.columns)
    f = tables["failures"]
    assert set(f["check"]) <= {"confidence", "a_cited_in_top_k", "b_cue", "c_categorical", "d_action", "e_label", "f_direction"} if len(f) else True


def test_audit_catches_a_wrong_narrative(config, tmp_path):
    """A narrative whose label, action, confidence and cue are corrupted must fail the matching checks."""
    from src.xai.narrative_generator import NarrativeGenerator
    features = ["flow_packets_s", "flow_duration", "protocol"]
    cfg = load_config()
    shap_row, values = pd.Series({"flow_packets_s": 2.0, "flow_duration": 1.0, "protocol": 0.5}), pd.Series({"flow_packets_s": -3.0, "flow_duration": 0.0, "protocol": 0.0})
    text = NarrativeGenerator(cfg["narrative"]["suggested_actions"]).generate("DoS Hulk", 0.5, shap_row, values, pd.Series(0.0, index=features), pd.Series(1.0, index=features),
                                                                              categorical_features=frozenset({"protocol"}), top_k=3)
    from src.xai.narrative_audit import check_action, check_cue, check_label_statement, parse_narrative
    parsed = parse_narrative(text, features)
    assert check_cue(parsed["reasons"][0][1], -3.0)["exact"] is True
    assert check_cue("extremely high", -3.0)["direction"] is False                                              # a low value described as high is caught
    assert check_label_statement(parsed, "Portscan", False, text)[0] is False
    assert check_action(parsed["action"], "Portscan", cfg["narrative"]["suggested_actions"]) is False


def test_audit_can_use_validation_flows(config, tmp_path):
    tables = rxs.run_audit(config, load_feature_sets(), "base", seeds=(42,), scratch=tmp_path / "scratch", per_class=3, unknown_n=3, source="validation")
    n = tables["narratives"]
    assert len(n) > 5 and n["confidence_text_ok"].all() and (n["flow"] < 100000).all()


def test_studies_run_on_an_explicit_ranked_feature_list(config):
    """--reference: the reference model's 58 features instead of a pool (here a 20-feature list of the fixture): tiers are the first N of the list and the label names the list size."""
    from src.utils.config_loader import load_feature_sets as lfs
    ranked = lfs()["feature_pool"][:20]
    tables = rxs.run_faithfulness(config, load_feature_sets(), "base", seeds=(42,), n_boot=20, per_class=6, unknown_n=4, ranked=ranked)
    assert set(tables["additivity"]["tier"]) == {"20", "15"} or set(tables["additivity"]["tier"]) == {"20", "30", "15"}
    assert set(tables["additivity"]["pool_label"]) == {"20f"} and (tables["additivity"]["max_abs_error"] < rxs.TOLERANCE).all()
    assert set(tables["additivity"][tables["additivity"]["tier"] == "20"]["n_features"]) == {20}
