"""Pseudo-unknown threshold selection (pipelines/run_open_set_pseudo_unknown.py): the pre-registered selection rule by hand, the out-of-sample scoring, and a smoke run of the validation stage."""
import numpy as np
import pandas as pd
import pytest

from pipelines.run_open_set_pseudo_unknown import B_MIN_GAIN, PSEUDO, choose, score_rule, select_seed
from pipelines.run_open_set_thresholds import Q_GRID


def _val(j_a: dict, j_b: dict, seeds=(1, 2, 3, 4, 5), b_noise=None) -> pd.DataFrame:
    """Rows whose J (= detection - macro_false_unknown) is the given value per (rule, q): detection = J, macro false-Unknown = 0."""
    rows = []
    for seed in seeds:
        for rule, table in (("A", j_a), ("B", j_b)):
            for q, j in table.items():
                bump = (b_noise or {}).get((rule, seed), 0.0)
                rows.append({"seed": seed, "pseudo_class": "Portscan", "rule": rule, "q": q, "detection": j + bump, "macro_false_unknown": 0.0})
    return pd.DataFrame(rows)


def test_selection_takes_the_best_q_per_rule_ties_go_to_the_smaller_q_and_b_needs_a_clear_gain_in_enough_seeds():
    flat = {q: 0.5 for q in Q_GRID}
    j_a = {**flat, 0.02: 0.80, 0.05: 0.80, 0.1: 0.60}                               # a tie between q = 0.02 and 0.05: the smaller wins
    j_b = {**flat, 0.01: 0.85}                                                       # gain 0.05 in every seed: supported
    s = choose(_val(j_a, j_b))
    assert s["q_star_A"] == 0.02 and s["q_star_B"] == 0.01 and s["B_supported_by_validation_evidence"] and s["seeds_B_better"] == 5
    assert s["J_gain_B_over_A_mean"] == pytest.approx(0.05)
    small = choose(_val(j_a, {**flat, 0.01: 0.81}))                                  # gain 0.01 < 0.02: not supported
    assert not small["B_supported_by_validation_evidence"] and B_MIN_GAIN == 0.02
    few = choose(_val(j_a, {**flat, 0.01: 0.90}, b_noise={("B", 1): -0.2, ("B", 2): -0.2}))   # mean gain is large but B is better in only 3 of 5 seeds
    assert few["seeds_B_better"] == 3 and not few["B_supported_by_validation_evidence"]


def test_scoring_uses_the_threshold_half_for_thresholds_and_the_evaluation_half_for_the_rates_by_hand():
    # 3 classes; threshold half: class-0 flows with max probability 0.9 .. 1.0, so the 20% quantile is 0.92; evaluation half: class 0 flows at 0.91 and 0.99
    n = 100
    conf_thr = np.linspace(0.9, 1.0, n)
    p_thr = np.zeros((n, 3))
    p_thr[:, 0], p_thr[:, 1] = conf_thr, 1 - conf_thr
    y_thr = np.zeros(n, int)
    p_eval = np.array([[0.91, 0.09, 0.0], [0.99, 0.01, 0.0]] * 30)                  # 60 flows of class 0
    y_eval = np.zeros(60, int)
    p_x = np.array([[0.5, 0.5, 0.0], [0.97, 0.03, 0.0]])                            # pseudo-unknown flows: one clearly low, one above the threshold
    r = score_rule("A", 0.20, p_thr, y_thr, p_eval, y_eval, p_x, 3)
    t = np.quantile(conf_thr, 0.20)
    assert t == pytest.approx(0.92) and r["detection"] == 0.5
    assert r["false_unknown_by_class"] == {0: 0.5} and r["macro_false_unknown"] == 0.5          # the 0.91 flows are rejected, the 0.99 flows are not; classes with < 20 flows are not scored


def test_validation_stage_runs_on_the_synthetic_fixture_and_selection_comes_from_it(cic_run_base, tmp_path):
    from tests.cic_fixture import write_raw_cic
    cfg = cic_run_base
    cfg["paths"]["cic_improved_dir"] = str(write_raw_cic(tmp_path / "big", scale=6))
    cfg["model"]["params"] = {"n_estimators": 6, "max_depth": 3, "random_state": 0, "n_jobs": 1}
    cfg["tier_study"].update(block_size=40, buffer=5)
    cfg["data"]["val_size"] = 0.5
    from src.utils.config_loader import load_feature_sets
    features = load_feature_sets()["feature_pool"][:15]
    rows, skipped = select_seed(cfg, load_feature_sets(), 42, features)
    df = pd.DataFrame(rows)
    assert not skipped
    assert set(df["pseudo_class"]) == set(PSEUDO) and set(df["rule"]) == {"A", "B"} and set(df["q"]) == set(Q_GRID)
    assert df["detection"].between(0, 1).all() and df["macro_false_unknown"].between(0, 1).all()
    s = choose(df)
    assert s["q_star_A"] in Q_GRID and s["q_star_B"] in Q_GRID and isinstance(s["B_supported_by_validation_evidence"], bool)
