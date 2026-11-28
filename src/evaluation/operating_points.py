"""Attack-vs-normal operating points: each rule's threshold is chosen on VALIDATION data and its rates are then read on the test split
(moved here from the retired pipelines/run_operating_point.py; used by pipelines/run_tier_study.py)."""
from __future__ import annotations

import numpy as np

from src.evaluation.metrics import attack_rates, select_attack_threshold

RULES = {"argmax": None, "det95": {"target_detection": 0.95}, "fpr10": {"target_fpr": 0.10}}


def operating_points(pred: dict, normal: str, rules: dict = RULES) -> list[dict]:
    """The rows for one trained model: each rule's validation-chosen threshold and its validation / test rates.
    `pred` is train_and_evaluate's predictions_out (needs the validation outputs)."""
    classes = list(pred["class_names"])
    k = classes.index(normal)
    val_attack, test_attack = np.asarray(pred["val_labels"]) != normal, np.asarray(pred["fine_grained_true"]) != normal
    score_val, score_test = 1 - pred["y_proba_val"][:, k], 1 - pred["y_proba"][:, k]
    rows = []
    for name, target in rules.items():
        if target is None:  # argmax: an attack iff Normal is not the most probable class
            called_val, called_test = pred["y_proba_val"].argmax(axis=1) != k, pred["y_proba"].argmax(axis=1) != k
            val_det, val_fpr = called_val[val_attack].mean(), called_val[~val_attack].mean()
            test_det, test_fpr = called_test[test_attack].mean(), called_test[~test_attack].mean()
            threshold = float("nan")
        else:
            threshold = select_attack_threshold(val_attack, score_val, **target)
            val_det, val_fpr = attack_rates(val_attack, score_val, threshold)
            test_det, test_fpr = attack_rates(test_attack, score_test, threshold)
        rows.append({"rule": name, "threshold": round(threshold, 4), "val_detection": round(float(val_det), 4),
                     "val_fpr": round(float(val_fpr), 4), "test_detection": round(float(test_det), 4),
                     "test_fpr": round(float(test_fpr), 4), "detection_gap": round(float(test_det - val_det), 4),
                     "fpr_gap": round(float(test_fpr - val_fpr), 4)})
    return rows
