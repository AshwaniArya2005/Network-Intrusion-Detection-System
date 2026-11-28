"""Global and class-aware open-set rules (src/open_set_thresholds.py) and the per-rule evaluation of pipelines/run_open_set_thresholds.py, checked by hand."""
import numpy as np
import pytest

from pipelines.run_open_set_thresholds import closed_set_table, evaluate_rule, prf
from src.models.open_set_wrapper import select_threshold
from src.open_set_thresholds import ClassECDF, class_thresholds, global_threshold, reject


def test_global_threshold_is_the_pilots_quantile_rule():
    conf = np.linspace(0.5, 1.0, 101)
    assert global_threshold(conf, 0.05) == select_threshold(conf, 0.05) == pytest.approx(0.525)


def test_class_thresholds_use_the_predicted_class_and_fall_back_when_too_few_flows():
    conf = np.r_[np.linspace(0.90, 1.0, 100), np.linspace(0.50, 0.60, 100), [0.99] * 10]
    pred = np.r_[np.zeros(100, int), np.ones(100, int), np.full(10, 2)]            # class 2 has only 10 validation flows
    t = class_thresholds(conf, pred, 3, q=0.10, n_min=50)
    assert t.n_validation.tolist() == [100, 100, 10] and t.from_class.tolist() == [True, True, False]
    assert t.thresholds[0] == pytest.approx(np.quantile(np.linspace(0.90, 1.0, 100), 0.10)) and t.thresholds[1] == pytest.approx(np.quantile(np.linspace(0.50, 0.60, 100), 0.10))
    assert t.thresholds[2] == t.global_threshold == pytest.approx(np.quantile(conf, 0.10))


def test_reject_is_strictly_below_the_threshold_of_the_predicted_class():
    conf, pred = np.array([0.6, 0.6, 0.95, 0.95]), np.array([0, 1, 0, 1])
    assert reject(conf, pred, np.array([0.7, 0.5])).tolist() == [True, False, False, False]
    assert reject(conf, pred, 0.95).tolist() == [True, True, False, False]


def test_class_ecdf_score_is_a_class_conditional_rank_and_rule_b_is_a_cut_of_it():
    rng = np.random.default_rng(0)
    conf = np.r_[rng.uniform(0.9, 1.0, 300), rng.uniform(0.5, 0.7, 300)]
    pred = np.r_[np.zeros(300, int), np.ones(300, int)]
    e = ClassECDF(conf, pred, 2, n_min=50)
    assert e.score(np.array([0.95, 0.60]), np.array([0, 1])) == pytest.approx([0.5, 0.5], abs=0.1)   # the same confidence means different things in the two classes
    assert e.score(np.array([0.60]), np.array([0]))[0] == 0.0 and e.score(np.array([0.99]), np.array([1]))[0] == 1.0
    t = class_thresholds(conf, pred, 2, 0.05, 50)
    x, c = np.array([0.905, 0.95, 0.52, 0.66]), np.array([0, 0, 1, 1])
    assert (e.score(x, c) < 0.05).tolist() == reject(x, c, t.thresholds).tolist()


def test_precision_recall_f1_by_hand():
    tp, fp, fn = np.array([8.0, 0.0]), np.array([2.0, 0.0]), np.array([0.0, 5.0])
    p, r, f = prf(tp, fp, fn)
    assert p.tolist() == [0.8, 0.0] and r.tolist() == [1.0, 0.0] and f[0] == pytest.approx(2 * 0.8 / 1.8) and f[1] == 0.0


def test_evaluate_rule_counts_rejections_misses_and_accepted_zero_days_by_hand():
    # 6 known test flows: classes 0,0,1,1,1,0 ; predictions: 0,1,1,1,0,0 ; confidences
    y = np.array([0, 0, 1, 1, 1, 0])
    pred_k = np.array([0, 1, 1, 1, 0, 0])
    conf_k = np.array([0.99, 0.60, 0.99, 0.40, 0.95, 0.98])
    pred_z, conf_z, fam = np.array([0, 1]), np.array([0.99, 0.30]), np.array(["Botnet", "Heartbleed"])
    closed = (np.array([2 / 3, 2 / 4]), np.array([2 / 3, 2 / 3]), np.array([0.0, 0.0]))
    rows, ov = evaluate_rule("A_global", 0.05, 0.9, y, pred_k, conf_k, pred_z, conf_z, fam, ["a", "b"], 42, closed, {"zd_auroc": 0.5, "zd_pr_auc": 0.5}, 0.05)
    rej_known = [False, True, False, True, False, False]                          # confidences below 0.9
    by = {r["class"]: r for r in rows}
    assert by["a"]["false_unknown"] == pytest.approx(1 / 3) and by["b"]["false_unknown"] == pytest.approx(1 / 3)
    assert ov["false_unknown_known_test"] == pytest.approx(2 / 6) and ov["zero_day_detection"] == 0.5 and ov["zd_Botnet"] == 0.0 and ov["zd_Heartbleed"] == 1.0
    # open-set class "a": accepted & correct = flows 0 and 5 (TP 2); accepted wrong as "a": flow 4 (true b) and the accepted zero-day Botnet flow (FP 2); FN = 3 - 2 = 1
    assert by["a"]["open_precision"] == pytest.approx(2 / 4) and by["a"]["open_recall"] == pytest.approx(2 / 3)
    # class "b": TP = flow 2 only (flow 3 rejected, flow 1 is a true "a"), FP = flow 1 rejected -> not counted; none accepted
    assert by["b"]["open_precision"] == pytest.approx(1.0) and by["b"]["open_recall"] == pytest.approx(1 / 3)
    assert ov["unknown_precision"] == pytest.approx(1 / 3)                          # 1 zero-day + 2 known rejected
    assert closed_set_table(np.array([0, 0, 1]), np.array([0, 1, 1]), 2)[1].tolist() == [0.5, 1.0]
