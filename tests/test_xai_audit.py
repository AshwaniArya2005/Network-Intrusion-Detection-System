"""Explanation study: narrative audit helpers, checked by hand on narratives from the real generator."""
import pandas as pd
import pytest

from src.xai.narrative_audit import (
    UNRECOGNIZED, check_action, check_categorical, check_cited_in_top, check_cue, check_label_statement, cue_direction, directional_consistency, parse_narrative, shap_trend_phrase,
)
from src.xai.narrative_generator import NarrativeGenerator

FEATURES = ["flow_packets_s", "flow_duration", "total_bytes", "duration_log", "protocol", "ct_srv_src"]
ACTIONS = {"DoS": "Consider rate-limiting.", "Unknown": "Escalate.", "Overlap-Group-1": "Flagged as DoS, Backdoor, or Analysis-type behavior. Escalate."}


def narrative(label="DoS", conf=0.978, shap=None, values=None, unknown=False, top_k=3):
    shap = pd.Series(shap or {"flow_packets_s": 2.0, "flow_duration": 1.5, "protocol": 1.0}, index=FEATURES).fillna(0.0)
    values = pd.Series(values or {"flow_packets_s": 3.0, "flow_duration": -1.5, "protocol": 0.0}, index=FEATURES).fillna(0.0)
    return NarrativeGenerator(ACTIONS).generate(label, conf, shap, values, pd.Series(0.0, index=FEATURES), pd.Series(1.0, index=FEATURES),
                                                categorical_features=frozenset({"protocol"}), top_k=top_k, is_unknown=unknown)


def test_parse_recovers_label_confidence_reasons_and_action():
    text = narrative()
    p = parse_narrative(text, FEATURES)
    assert p["label"] == "DoS" and p["confidence_pct"] == 97.8 and p["action"] == "Consider rate-limiting."
    assert p["reasons"] == [("flow_packets_s", "extremely high", None), ("flow_duration", "unusually low", None), ("protocol", None, "0.0")]


def test_parse_prefers_the_longest_description_and_handles_diffuse_and_unknown():
    text = NarrativeGenerator(ACTIONS).generate("DoS", 0.5, pd.Series({"duration_log": 3.0, "flow_duration": 0.0, "flow_packets_s": 0.0}),
                                                pd.Series({"duration_log": 2.0, "flow_duration": 0.0, "flow_packets_s": 0.0}), pd.Series(0.0, index=["duration_log", "flow_duration", "flow_packets_s"]),
                                                pd.Series(1.0, index=["duration_log", "flow_duration", "flow_packets_s"]), top_k=1)
    assert parse_narrative(text, ["flow_duration", "duration_log", "flow_packets_s"])["reasons"] == [("duration_log", "unusually high", None)]      # "log-scaled flow duration" beats "flow duration"
    diffuse = parse_narrative(NarrativeGenerator(ACTIONS).generate("DoS", 0.5, pd.Series({"flow_packets_s": -1.0})), ["flow_packets_s"])
    assert diffuse["diffuse"] and diffuse["reasons"] == []
    unknown = parse_narrative(narrative(unknown=True), FEATURES)
    assert unknown["label"] == UNRECOGNIZED and unknown["action"] == "Escalate."


def test_cue_check_exact_direction_and_boundaries():
    assert check_cue("extremely high", 3.0) == {"exact": True, "direction": True, "expected": "extremely high"}
    assert check_cue("unusually high", 3.0)["exact"] is False and check_cue("unusually high", 3.0)["direction"] is True      # right direction, wrong strength
    assert check_cue("typical", 0.2)["exact"] is True and check_cue("reduced", 0.2)["direction"] is False
    assert check_cue("elevated", 1.0 - 1e-9)["exact"] is True                                                           # within tolerance of the 1.0 boundary: either neighbour
    assert check_cue("extremely high", -3.0)["direction"] is False                                                      # the double-standardisation failure mode: a low value read as high
    assert cue_direction("notable") == "none" and cue_direction(None) == "none"


def test_cited_features_must_be_positive_and_in_the_top_k():
    shap = pd.Series({"flow_packets_s": 2.0, "flow_duration": -3.0, "total_bytes": 1.0, "ct_srv_src": 0.1})
    assert check_cited_in_top(["flow_packets_s", "total_bytes"], shap, 3) is True            # top 3 by |SHAP|: dur (negative), rate, total_bytes
    assert check_cited_in_top(["flow_duration"], shap, 3) is False                           # negative SHAP is never a reason
    assert check_cited_in_top(["ct_srv_src"], shap, 3) is False                    # fourth by magnitude


def test_categorical_check_names_the_real_category_and_flags_unseen_values():
    assert check_categorical("protocol", None, "tcp", "tcp", True) == (True, "")
    assert check_categorical("protocol", "extremely high", None, "tcp", True)[0] is False
    ok, reason = check_categorical("protocol", None, "udp", "tcp", True)
    assert ok is False and "udp" in reason and "tcp" in reason
    ok, reason = check_categorical("service", None, "__unseen__", "weird", False)
    assert ok is False and "never seen in training" in reason


def test_action_and_label_checks():
    assert check_action("Consider rate-limiting.", "DoS", ACTIONS) is True
    assert check_action("Escalate.", "DoS", ACTIONS) is False
    assert check_action(None, "Normal", ACTIONS) is True                           # no configured action: none expected
    text = narrative(label="Overlap-Group-1")
    assert check_label_statement(parse_narrative(text, FEATURES), "Overlap-Group-1", False, text) == (True, "")
    wrong = narrative(label="DoS")
    ok, reason = check_label_statement(parse_narrative(wrong, FEATURES), "Overlap-Group-1", False, wrong)
    assert ok is False and "DoS" in reason                                          # says "flagged as DoS" when the prediction is the group
    unk = narrative(unknown=True)
    assert check_label_statement(parse_narrative(unk, FEATURES), "DoS", True, unk) == (True, "")
    ok, _ = check_label_statement(parse_narrative(narrative(label="DoS"), FEATURES), "DoS", True, narrative(label="DoS"))
    assert ok is False                                                              # flagged Unknown but the narrative names the class


def test_directional_consistency_rule():
    assert directional_consistency("unusually high", 0.5) == "consistent"
    assert directional_consistency("unusually high", -0.5) == "inconsistent"
    assert directional_consistency("reduced", -0.4) == "consistent" and directional_consistency("reduced", 0.4) == "inconsistent"
    assert directional_consistency("unusually high", 0.05) == "no monotone relation"
    assert directional_consistency("typical", 0.9) == "no direction claimed" and directional_consistency("notable", 0.9) == "no direction claimed"


def test_failure_reason_states_the_real_shap_trend():
    """Regression test: the (f) failure reason always said 'falls as the value rises', which is wrong for a 'reduced' cue (those fail because SHAP RISES with the value)."""
    assert shap_trend_phrase(0.4) == "rises" and shap_trend_phrase(-0.4) == "falls"
    assert directional_consistency("reduced", 0.4) == "inconsistent" and shap_trend_phrase(0.4) == "rises"      # a failing low cue: the trend is upward
    assert directional_consistency("unusually high", -0.4) == "inconsistent" and shap_trend_phrase(-0.4) == "falls"


def test_standardised_values_need_mean_zero_std_one():
    """Regression test: feature values from Preprocessor.transform are already z-scores. Passing the scaler's raw mean / scale standardised them twice, so a flow 3 standard deviations above
    the training mean of a feature whose raw mean is 1000 read as 'extremely low'. Callers must use the shared helper."""
    from src.xai.narrative_generator import standardised_value_statistics
    means, stds = standardised_value_statistics(["flow_packets_s", "flow_duration"])
    assert means.tolist() == [0.0, 0.0] and stds.tolist() == [1.0, 1.0]
    gen = NarrativeGenerator({})
    z_values = pd.Series({"flow_packets_s": 3.0})
    ok = gen.generate("DoS", 0.9, pd.Series({"flow_packets_s": 1.0}), z_values, means, stds, top_k=1)
    assert "extremely high packets per second" in ok
    twice = gen.generate("DoS", 0.9, pd.Series({"flow_packets_s": 1.0}), z_values, pd.Series({"flow_packets_s": 1000.0}), pd.Series({"flow_packets_s": 50.0}), top_k=1)
    assert "extremely low packets per second" in twice                                    # what the second standardisation did


def test_summary_readings_by_hand():
    import numpy as np
    from scripts.xai_summary import is_faithful, primary_rows, shift_row
    runs = pd.DataFrame([{"pool_label": "40f", "tier": "40", "n_features": 40, "seed": s, "source": "test", "stratum": "all", "method": "top_minus_random", "baseline": "median",
                          "k": 5, "n": 100, "mean_drop": d, "ci_low": lo, "ci_high": hi} for s, d, lo, hi in [(42, 0.20, 0.15, 0.25), (43, 0.10, 0.04, 0.16)]])
    rows = primary_rows(runs)
    assert len(rows) == 2 and is_faithful(rows)
    assert not is_faithful(rows.assign(ci_low=[0.15, -0.01]))                       # an interval reaching zero in one seed
    assert not is_faithful(rows.assign(mean_drop=[0.20, 0.03]))                     # an effect below 0.05
    rng = np.random.default_rng(0)
    lost = shift_row(rng.normal(0.05, 0.2, 3000), rng.normal(0.20, 0.2, 3000))
    assert lost["lost_under_shift"] is True and lost["difference"] < -0.05
    kept = shift_row(rng.normal(0.19, 0.2, 3000), rng.normal(0.20, 0.2, 3000))
    assert kept["lost_under_shift"] is False


def test_human_audit_sheet_allocation_is_stratified_seeded_and_unlabelled():
    from scripts.make_human_audit_sheet import ALLOCATION, RATING_COLUMNS, pick_rows
    rows = pd.DataFrame([{"stratum": s, "flow": i, "seed": 42, "narrative": f"n{i}"} for i, s in enumerate(["Normal"] * 10 + ["Overlap-Group-1"] * 10 + ["Exploits"] * 10 + ["Fuzzers"] * 10 +
                                                                                                ["Generic"] * 10 + ["Reconnaissance"] * 10 + ["Unknown"] * 3)])
    chosen = pick_rows(rows, ALLOCATION)
    counts = chosen["stratum"].value_counts().to_dict()
    assert len(chosen) == 28 and counts["Unknown"] == 3 and counts["Overlap-Group-1"] == 5 and counts["Normal"] == 4             # Unknown has only 3 narratives here
    assert chosen["flow"].is_unique and chosen.equals(pick_rows(rows, ALLOCATION))
    assert sum(ALLOCATION.values()) == 30 and not any(c in ("attack_cat", "true_label") for c in RATING_COLUMNS)


def test_audit_shift_table_compares_the_two_sources_by_hand():
    from scripts.xai_summary import render_audit_shift
    def frame(f):
        return pd.DataFrame([{"pool_label": "40f", "seed": s, "stratum": "all", "a_cited_in_top_k": 1.0, "b_cue_exact_cite": 1.0, "c_categorical_cite": 1.0, "d_action": 1.0, "e_label": 1.0,
                              "f_consistent_of_determined": f, "f_share_typical_cue": 0.4, "f_share_no_monotone_relation": 0.05} for s in (42, 43)])
    text = render_audit_shift(frame(0.70), frame(0.80))
    assert "| (f) directional consistency | 40f | 0.700 +/- 0.000 | 0.800 +/- 0.000 | -0.100 |" in text


def test_probability_format_keeps_enough_digits_to_tell_a_rejected_flow_from_a_certain_one():
    from src.xai.narrative_generator import format_probability
    assert [format_probability(p) for p in (0.5, 0.978, 0.9899)] == ["50.0%", "97.8%", "99.0%"]
    assert format_probability(0.99991) == "99.991%" and format_probability(0.99995) == "99.995%" and format_probability(1.0) == "100.000%"
    assert format_probability(0.99991) != format_probability(0.99995)                          # the old one-decimal format showed both as 100.0%


def test_rejected_flow_narrative_names_the_closest_class_the_probability_and_the_threshold_and_round_trips_through_the_audit():
    from src.xai.narrative_audit import check_label_statement, parse_narrative
    gen = NarrativeGenerator(ACTIONS)
    shap, values = pd.Series({"flow_packets_s": 2.0}), pd.Series({"flow_packets_s": 3.0})
    kwargs = dict(shap_row=shap, feature_values=values, feature_means=pd.Series(0.0, index=["flow_packets_s"]), feature_stds=pd.Series(1.0, index=["flow_packets_s"]), top_k=1)
    text = gen.generate("DoS", 0.99991, is_unknown=True, open_set_threshold=0.99995, **kwargs)
    assert text.startswith("This flow was flagged as an unrecognized (potential zero-day) pattern: the closest known class is DoS (probability 99.991%), below the rejection threshold of 99.995%.")
    assert "confidence" not in text.split(" Main reasons")[0]                                  # no "100% confidence" for a flow that was rejected
    parsed = parse_narrative(text, ["flow_packets_s"])
    assert parsed["confidence_pct"] == 99.991 and parsed["rejection"] == {"closest_class": "DoS", "threshold_pct": 99.995}
    assert parsed["label"] == "an unrecognized (potential zero-day) pattern" and check_label_statement(parsed, "DoS", True, text)[0] is True
    # an accepted flow keeps the confidence wording (with the same number format); a rejected flow of an older caller (no threshold) keeps the old wording
    accepted = gen.generate("DoS", 0.99997, **kwargs)
    assert accepted.startswith("This flow was flagged as DoS with 99.997% confidence.") and parse_narrative(accepted, ["flow_packets_s"])["rejection"] is None
    legacy = gen.generate("DoS", 0.4, is_unknown=True, **kwargs)
    assert legacy.startswith("This flow was flagged as an unrecognized (potential zero-day) pattern with 40.0% confidence.")


def test_remediation_consistency_by_hand():
    from math import comb
    from scripts.remediation_consistency import JUSTIFYING, chance_hit, consistency
    assert chance_hit(10, 3, 2) == pytest.approx(1 - comb(7, 2) / comb(10, 2)) and chance_hit(10, 3, 0) == 0.0 and chance_hit(10, 10, 1) == 1.0
    features = ["flow_duration", "flow_iat_mean", "dst_port", "total_fwd_packet", "flow_packets_s"]
    groups = {"timing": ["flow_duration", "flow_iat_mean"], "rate_load": ["flow_packets_s"], "volume_size": ["total_fwd_packet"], "service_identity": ["dst_port"], "tcp_flags": []}
    text_slow = "This flow was flagged as DoS Slowloris with 90.0% confidence. Main reasons: extremely high flow duration, elevated mean gap between packets. Suggested action: x"
    text_wrong = "This flow was flagged as DoS Slowloris with 90.0% confidence. Main reasons: elevated destination port. Suggested action: x"
    n = pd.DataFrame({"predicted": ["DoS Slowloris"] * 2 + ["DoS Hulk"], "is_unknown": [False, False, True], "narrative": [text_slow, text_wrong, text_slow]})
    t = consistency(n, features, groups).set_index("class")
    assert list(t.index) == ["DoS Slowloris"] and JUSTIFYING["DoS Slowloris"] == ["timing"]       # the Unknown flow is not counted; Hulk has no narrative left
    assert t.loc["DoS Slowloris", "narratives"] == 2 and t.loc["DoS Slowloris", "supported"] == 0.5                  # one of the two cites a timing feature
    assert t.loc["DoS Slowloris", "chance"] == pytest.approx((chance_hit(5, 2, 2) + chance_hit(5, 2, 1)) / 2)


def test_quoted_probability_check_uses_the_precision_the_narrative_prints():
    from pipelines.run_xai_study import quoted_probability_ok
    assert quoted_probability_ok(99.95, 0.999497)                       # "99.950%" against 99.9497%: the case an earlier one-decimal comparison got wrong
    assert quoted_probability_ok(97.8, 0.97849) and quoted_probability_ok(100.0, 0.999996)       # "100.000%" is the correct 3-decimal rendering of 99.9996%
    assert not quoted_probability_ok(100.0, 0.9998)                                                 # but not of 99.98%
    assert quoted_probability_ok(99.9996, 0.999996) and not quoted_probability_ok(97.9, 0.978) and not quoted_probability_ok(None, 0.9)
