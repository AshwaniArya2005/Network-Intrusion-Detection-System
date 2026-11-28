"""Open-set rejection rules on the max-softmax probability: the global threshold of the pilot and the class-aware variant (see
results/experiments/open_set_thresholds_v1/PREREGISTRATION.md). Pure functions of arrays: thresholds are computed from VALIDATION data only.

    p     max class probability of a flow, c = its argmax class
    A     reject when p < t,        t   = q-quantile of p over all validation flows           (the pilot's rule, q = 0.05)
    B     reject when p < t_c,      t_c = q-quantile of p over validation flows PREDICTED as c (fallback to t when fewer than `n_min` such flows)
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class ClassThresholds:
    thresholds: np.ndarray          # (n_classes,) rejection threshold per predicted class
    from_class: np.ndarray          # (n_classes,) True where the threshold comes from the class's own validation flows, False for the global fallback
    n_validation: np.ndarray        # (n_classes,) validation flows predicted as the class
    global_threshold: float


def global_threshold(val_conf: np.ndarray, q: float) -> float:
    """Rule A: the q-quantile of the max probability of all validation flows (identical to src.models.open_set_wrapper.select_threshold)."""
    return float(np.quantile(np.asarray(val_conf, dtype=float), q))


def class_thresholds(val_conf: np.ndarray, val_pred: np.ndarray, n_classes: int, q: float, n_min: int = 50) -> ClassThresholds:
    """Rule B: per predicted class the q-quantile of the validation max probabilities of the flows predicted as that class; a class with fewer than `n_min` such flows uses the global threshold."""
    val_conf, val_pred = np.asarray(val_conf, dtype=float), np.asarray(val_pred)
    t_global = global_threshold(val_conf, q)
    thr, own, n = np.full(n_classes, t_global), np.zeros(n_classes, dtype=bool), np.zeros(n_classes, dtype=int)
    for c in range(n_classes):
        sel = val_conf[val_pred == c]
        n[c] = len(sel)
        if len(sel) >= n_min:
            thr[c], own[c] = float(np.quantile(sel, q)), True
    return ClassThresholds(thr, own, n, t_global)


def reject(conf: np.ndarray, pred: np.ndarray, thresholds: np.ndarray | float) -> np.ndarray:
    """True where the flow is flagged Unknown: its max probability is below the threshold of its predicted class (a scalar threshold is the global rule)."""
    t = np.asarray(thresholds)
    return np.asarray(conf) < (t[np.asarray(pred)] if t.ndim else float(t))


class ClassECDF:
    """Class-conditional empirical CDF of the validation max probability, the score of rule B: `score(p, c)` is the share of validation flows predicted as c whose max probability is
    <= p (classes without enough validation flows use the pooled validation flows). Rejecting where the score is below q is rule B."""

    def __init__(self, val_conf: np.ndarray, val_pred: np.ndarray, n_classes: int, n_min: int = 50):
        val_conf, val_pred = np.asarray(val_conf, dtype=float), np.asarray(val_pred)
        self.pooled = np.sort(val_conf)
        self.per_class = [np.sort(val_conf[val_pred == c]) if (val_pred == c).sum() >= n_min else self.pooled for c in range(n_classes)]

    def score(self, conf: np.ndarray, pred: np.ndarray) -> np.ndarray:
        conf, pred = np.asarray(conf, dtype=float), np.asarray(pred)
        out = np.empty(len(conf))
        for c in np.unique(pred):
            m = pred == c
            ref = self.per_class[c]
            out[m] = np.searchsorted(ref, conf[m], side="right") / len(ref)
        return out
