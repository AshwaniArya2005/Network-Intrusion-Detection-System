"""The slow-DoS reporting view merges labels after the fact and changes nothing else."""
import numpy as np

from scripts.slow_dos_view import SLOW, view_metrics

TRUE = np.array(["DoS Slowloris"] * 4 + ["DoS Slowhttptest"] * 2 + ["Normal"] * 4 + ["DoS Hulk"] * 2)
PRED = np.array(["DoS Slowhttptest", "DoS Slowloris", "DoS Slowloris", "Normal"] + ["DoS Slowloris", "DoS Slowhttptest"] + ["Normal"] * 4 + ["DoS Hulk"] * 2)


def test_merging_slow_classes_counts_their_mutual_confusion_as_correct_but_not_a_miss_to_normal():
    nine, merged = view_metrics(TRUE, PRED), view_metrics(TRUE, PRED, SLOW)
    assert nine["n_classes"] == 4 and merged["n_classes"] == 3
    assert abs(nine["accuracy"] - 9 / 12) < 1e-12 and abs(merged["accuracy"] - 11 / 12) < 1e-12        # the 2 slow-DoS flows called the other slow class become correct
    assert nine["attack_to_normal_misses"] == merged["attack_to_normal_misses"] == 1                      # the one slow flow called Normal stays a miss
    assert abs(merged["Slow DoS_recall"] - 5 / 6) < 1e-12 and merged["Slow DoS_precision"] == 1.0
    assert merged["macro_f1"] > nine["macro_f1"]


def test_without_a_merge_the_view_is_the_plain_metrics():
    plain = view_metrics(TRUE, PRED)
    assert "Slow DoS_recall" not in plain and plain["lowest_class_recall"] == 0.5
