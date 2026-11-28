"""The deployed (open-set) confusion matrix: class order, empty classes, row / column sums, Unknown handling, zero-day handling, and its link to the closed-set matrix."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluation import plots as P
from src.evaluation.metrics import confusion_matrix_tables, open_set_confusion_tables
from src.open_set_thresholds import reject

CLASSES = ["DDoS", "Normal", "Rare", "Unused"]          # sorted like the encoder; "Unused" has no flows and is never predicted
T = 0.9


def _proba(rows):
    """Rows of (class index, confidence): the rest of the probability goes to the next class."""
    p = np.zeros((len(rows), len(CLASSES)))
    for r, (c, conf) in enumerate(rows):
        p[r, c], p[r, (c + 1) % 3] = conf, 1 - conf
    return p


def _known():
    # true class, (argmax, confidence): DDoS x3 (one rejected), Normal x4 (two rejected, one called Rare), Rare x2 (both rejected); Unused: no rows
    true = np.array(["DDoS"] * 3 + ["Normal"] * 4 + ["Rare"] * 2)
    proba = _proba([(0, .99), (0, .95), (0, .60), (1, .99), (1, .50), (2, .97), (1, .30), (2, .60), (2, .70)])
    return true, proba


def test_axes_follow_the_class_order_with_unknown_last_and_empty_classes_are_kept():
    true, proba = _known()
    counts, share = open_set_confusion_tables(true, proba, CLASSES, T)
    assert list(counts.index) == CLASSES and list(counts.columns) == CLASSES + ["Unknown"] and list(share.columns) == list(counts.columns)
    assert counts.loc["Unused"].sum() == 0 and counts["Unused"].sum() == 0 and share.loc["Unused"].sum() == 0          # an empty class keeps its row and its column (no division error)
    assert counts.index.name == "true" and counts.columns.name == "predicted"


def test_row_sums_are_the_support_and_column_sums_the_number_of_flows_called_each_class():
    true, proba = _known()
    counts, share = open_set_confusion_tables(true, proba, CLASSES, T)
    assert counts.to_numpy().sum() == len(true) and counts.sum(axis=1).to_dict() == {"DDoS": 3, "Normal": 4, "Rare": 2, "Unused": 0}
    called = np.where(proba.max(axis=1) < T, "Unknown", np.array(CLASSES, dtype=object)[proba.argmax(axis=1)])
    assert counts.sum(axis=0).to_dict() == pd.Series(called).value_counts().reindex(CLASSES + ["Unknown"], fill_value=0).to_dict()
    assert counts.loc["DDoS", "DDoS"] == 2 and counts.loc["Normal", "Rare"] == 1 and counts.loc["Rare", "Unknown"] == 2
    assert np.allclose(share.loc[["DDoS", "Normal", "Rare"]].sum(axis=1), 1, atol=5e-4) and share.loc["Normal", "Unknown"] == 0.5


def test_unknown_means_strictly_below_the_threshold_like_the_experiments_rule():
    p = np.array([[0.9, 0.1, 0, 0], [0.8999999, 0.1000001, 0, 0], [0.9000001, 0.0999999, 0, 0]])
    counts, _ = open_set_confusion_tables(np.array(["DDoS"] * 3), p, CLASSES, 0.9)
    assert counts.loc["DDoS", "Unknown"] == 1 and counts.loc["DDoS", "DDoS"] == 2                 # a flow exactly at the threshold is kept
    assert (np.where(p.max(axis=1) < 0.9, 1, 0) == reject(p.max(axis=1), p.argmax(axis=1), 0.9)).all()   # the same rule as src.open_set_thresholds.reject


def test_unknown_is_never_a_row_and_the_open_matrix_is_the_closed_matrix_minus_the_rejected_flows():
    true, proba = _known()
    counts, _ = open_set_confusion_tables(true, proba, CLASSES, T)
    assert "Unknown" not in counts.index
    closed, _ = confusion_matrix_tables(true, np.array(CLASSES)[proba.argmax(axis=1)], CLASSES)
    rejected = proba.max(axis=1) < T
    back = pd.crosstab(pd.Categorical(true[rejected], categories=CLASSES), pd.Categorical(np.array(CLASSES)[proba.argmax(axis=1)][rejected], categories=CLASSES), dropna=False)
    assert (counts[CLASSES].to_numpy() + back.to_numpy() == closed.to_numpy()).all()                # putting the rejected flows back in their argmax class gives the closed-set matrix


def test_zero_day_families_are_a_separate_view_where_unknown_is_the_detection():
    families = ["Botnet", "Heartbleed", "Phantom"]                      # "Phantom" has no flows
    z_true = np.array(["Botnet"] * 4 + ["Heartbleed"] * 2)
    z_proba = _proba([(0, .50), (1, .40), (2, .60), (0, .99), (1, .70), (0, .995)])      # Botnet: 3 rejected, 1 called DDoS; Heartbleed: 1 rejected, 1 called DDoS
    counts, _ = open_set_confusion_tables(z_true, z_proba, CLASSES, T, row_names=families)
    assert list(counts.index) == families and list(counts.columns) == CLASSES + ["Unknown"] and counts.sum().sum() == 6
    assert counts["Unknown"].to_dict() == {"Botnet": 3, "Heartbleed": 1, "Phantom": 0}              # correctly rejected
    assert counts[CLASSES].sum(axis=1).to_dict() == {"Botnet": 1, "Heartbleed": 1, "Phantom": 0}    # assigned a known class = missed
    assert counts.loc["Botnet", "DDoS"] == 1 and counts.loc["Phantom"].sum() == 0


def test_the_figure_shows_both_views_with_support_rejection_rate_counts_and_the_unknown_column(monkeypatch, tmp_path):
    true, proba = _known()
    known, _ = open_set_confusion_tables(true, proba, CLASSES, T)
    zero, _ = open_set_confusion_tables(np.array(["Botnet"] * 2), _proba([(0, .5), (0, .99)]), CLASSES, T, row_names=["Botnet", "Phantom"])
    seen = {}
    monkeypatch.setattr(P.plt, "close", lambda fig: seen.update(fig=fig))
    P.plot_open_set_confusion(known, zero, tmp_path / "o.png", "demo")
    assert (tmp_path / "o.png").stat().st_size > 1000
    top, bottom = seen["fig"].axes[0], seen["fig"].axes[1]
    assert [t.get_text() for t in top.get_xticklabels()] == CLASSES + ["Unknown"]
    assert [t.get_text() for t in top.get_yticklabels()][:3] == ["DDoS (n=3, rejected 33.3%)", "Normal (n=4, rejected 50.0%)", "Rare (n=2, rejected 100.0%)"]
    assert [t.get_text() for t in bottom.get_yticklabels()] == ["Botnet (n=2, rejected 50.0%)", "Phantom (n=0, rejected 0.0%)"]
    drawn = np.array([int(t.get_text().split("\n")[0].replace(",", "")) for t in top.texts]).reshape(known.shape)
    assert (drawn == known.to_numpy()).all()                                                         # every cell prints its raw count


def test_the_committed_reconciliation_passes_and_covers_the_stored_reports():
    checks = pd.read_csv(Path(__file__).resolve().parents[1] / "results/experiments/open_set_confusion_v1/checks.csv")
    assert len(checks) >= 19 and set(checks["result"]) == {"PASS"}, checks[checks["result"] != "PASS"]
    text = " ".join(checks["check"])
    for needle in ("counts sum", "row sums", "column sums", "closed-set matrix", "per-class rejection rate", "zero-day detection", "precision of Unknown", "threshold"):
        assert needle in text, needle
