"""The confusion matrix, the classification report and the figures describe the same predictions in the same class order, and the figures do not hide rare classes."""
import numpy as np
import pytest
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from src.evaluation import plots as P
from src.evaluation.metrics import confusion_matrix_tables, per_class_metrics

CLASSES = ["DDoS", "DoS Hulk", "Normal", "Rare slow DoS", "Unseen"]      # sorted like the label encoder; "Unseen" is never true and never predicted


def _flows():
    """5,000 Normal flows (one called Rare slow DoS), 20 DDoS, 3 Rare slow DoS (one called Normal), 10 DoS Hulk."""
    true = np.array([2] * 5000 + [0] * 20 + [3] * 3 + [1] * 10)
    pred = true.copy()
    pred[0] = 3          # Normal -> Rare slow DoS: 1 flow in 5,000, a share that prints as 0.00
    pred[5020] = 2       # Rare slow DoS -> Normal
    return true, pred


def test_matrix_report_and_accuracy_come_from_the_same_predictions_in_the_same_order():
    true, pred = _flows()
    counts, share = confusion_matrix_tables(np.array(CLASSES)[true], np.array(CLASSES)[pred], CLASSES)
    assert list(counts.index) == list(counts.columns) == CLASSES and counts.to_numpy().sum() == len(true)      # nothing omitted, sums to the evaluated flows
    assert counts.loc["Unseen"].sum() == 0 and counts["Unseen"].sum() == 0                                   # a class with no flows keeps its row and column
    p, r, _, support = precision_recall_fscore_support(true, pred, labels=range(5), zero_division=0)
    cm = counts.to_numpy()
    assert np.allclose(np.diag(cm) / np.maximum(cm.sum(1), 1), r) and np.allclose(np.diag(cm) / np.maximum(cm.sum(0), 1), p) and (cm.sum(1) == support).all()
    assert abs(np.trace(cm) / cm.sum() - accuracy_score(true, pred)) < 1e-12
    report = per_class_metrics(true, pred, CLASSES)
    assert [k[7:] for k in report if k.startswith("recall_")] == CLASSES                                      # the report's keys follow the same order
    assert all(abs(report[f"recall_{c}"] - round(float(r[i]), 4)) < 1e-12 for i, c in enumerate(CLASSES))
    assert np.allclose(np.diag(share.to_numpy())[:4], r[:4], atol=5e-5)                                      # row share on the diagonal is recall


def test_the_confusion_figure_prints_every_count_and_each_class_size(monkeypatch, tmp_path):
    true, pred = _flows()
    seen = {}
    monkeypatch.setattr(P, "_save", lambda fig, path: seen.update(texts=[t.get_text() for t in fig.axes[0].texts], rows=[t.get_text() for t in fig.axes[0].get_yticklabels()],
                                                                 cbar=fig.axes[1].get_ylabel()))
    P.plot_confusion_matrix(true, pred, CLASSES, tmp_path / "c.png")
    cm = confusion_matrix_tables(np.array(CLASSES)[true], np.array(CLASSES)[pred], CLASSES)[0].to_numpy()
    n = len(CLASSES)
    drawn = np.array([int(t.split("\n")[0].replace(",", "")) for t in seen["texts"]]).reshape(n, n)       # cells are drawn row by row
    assert (drawn == cm).all()                                                                               # the figure shows the raw counts of the table
    assert seen["texts"][2 * n + 3] == "1\n0.0%"                                                             # Normal -> Rare slow DoS: one flow, visible, not a bare 0.00
    assert seen["rows"] == [f"{c} (n={int(cm[i].sum()):,})" for i, c in enumerate(CLASSES)] and "Normal (n=5,000)" in seen["rows"][2]
    assert seen["rows"][3] == "Rare slow DoS (n=3)" and "% of the true class" in seen["cbar"]               # a 3-flow class is labelled as such, and the unit is stated


def test_every_roc_curve_is_visually_distinct_even_with_more_classes_than_palette_hues(monkeypatch, tmp_path):
    n = len(P.CATEGORICAL_8) + 1
    rng = np.random.default_rng(0)
    y = np.arange(200) % n
    proba = rng.dirichlet(np.ones(n), 200) * 0.3
    proba[np.arange(200), y] += 0.7
    seen = {}
    monkeypatch.setattr(P, "_save", lambda fig, path: seen.update(lines=[(l.get_color(), l.get_linestyle(), l.get_label()) for l in fig.axes[0].lines]))
    P.plot_roc_curve(y, proba, [f"class{i}" for i in range(n)], tmp_path / "r.png")
    per_class = [(c, ls) for c, ls, label in seen["lines"] if label.startswith("class")]
    assert len(per_class) == n and len(set(per_class)) == n                                                 # 9 classes, 9 different (colour, line style) pairs
