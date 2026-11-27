"""Unit checks of the feature-reduction study's selection machinery (no model training)."""
import numpy as np
import pandas as pd
import pytest

from pipelines.run_feature_reduction_study import make_jobs
from src.feature_selection import class_balanced_sample, decorrelate_ranking


def test_class_balanced_sample_caps_large_and_keeps_small_classes():
    df = pd.DataFrame({"y": ["a"] * 500 + ["b"] * 50 + ["c"] * 5, "x": range(555)})
    s = class_balanced_sample(df, "y", per_class=100, seed=1)
    assert s["y"].value_counts().to_dict() == {"a": 100, "b": 50, "c": 5}
    assert s.index.is_unique and set(s.index) <= set(df.index)


def test_decorrelate_ranking_drops_the_worse_twin_and_keeps_order():
    rng = np.random.default_rng(0)
    base = rng.normal(size=2000)
    X = np.column_stack([base, base * 2 + 1, rng.normal(size=2000), base + rng.normal(scale=0.01, size=2000)])
    names = ["a", "a_twin", "b", "a_noisy_twin"]
    ranking = pd.Series([0.9, 0.8, 0.5, 0.7], index=names).sort_values(ascending=False)
    kept, dropped = decorrelate_ranking(ranking, X, names, threshold=0.95)
    assert list(kept.index) == ["a", "b"]                       # best-first order, twins removed
    assert set(dropped["dropped"]) == {"a_twin", "a_noisy_twin"} and set(dropped["kept_twin"]) == {"a"}
    assert (dropped["abs_r"] > 0.95).all()
    kept_hi, dropped_hi = decorrelate_ranking(ranking, X, names, threshold=0.999999)
    assert len(dropped_hi) == 1 and dropped_hi.iloc[0]["dropped"] == "a_twin"   # only the exact (linear) twin is above the strict threshold


FR = {"tiers": [40, 30, 25, 20, 15], "random_draws": 3, "probe": {"low_tier": 20, "high_tier": 30}}
RK = {"A_decorr": [f"f{i}" for i in range(53)], "C_no_dst_port": [f"f{i}" for i in range(1, 53)], "D_original83": [f"g{i}" for i in range(83)]}
RK["A_decorr"][7] = "dst_port"
RK["C_no_dst_port"] = [f for f in RK["A_decorr"] if f != "dst_port"]


def test_jobs_are_unique_complete_and_use_the_right_features():
    jobs = list(make_jobs(42, RK, FR, ["ranked", "baselines", "dstport", "original", "probe"], smoke=False))
    keys = [(j["arm"], j["method"], j["tier"], j["draw"], j["variant"]) for j in jobs]
    assert len(keys) == len(set(keys))
    by = lambda m, a="A_decorr": [j for j in jobs if j["method"] == m and j["arm"] == a]
    assert [j["tier"] for j in by("ranked")] == [53, 40, 30, 25, 20, 15]
    assert [j["tier"] for j in by("ranked", "D_original83")] == [83, 40, 30, 25, 20, 15]
    assert all("dst_port" not in j["features"] for j in by("ranked", "C_no_dst_port"))
    assert len(by("random")) == 5 * 3 and len(by("worst")) == 5
    for j in by("worst"):
        assert j["features"] == RK["A_decorr"][-j["tier"]:]
    for j in by("random"):
        assert len(j["features"]) == j["tier"] and set(j["features"]) <= set(RK["A_decorr"])
    assert len({tuple(j["features"]) for j in by("random") if j["tier"] == 20}) == 3        # three different draws
    drop, add = by("probe_drop"), by("probe_add")
    assert len(drop) == len(add) == 10
    assert all(len(j["features"]) == 29 and j["variant"] not in j["features"] for j in drop)
    assert all(len(j["features"]) == 21 and j["features"][-1] == j["variant"] and j["features"][:20] == RK["A_decorr"][:20] for j in add)
    assert {j["variant"] for j in drop} == set(RK["A_decorr"][20:30])


def test_random_subsets_depend_on_the_seed_but_not_on_the_run():
    a = [j["features"] for j in make_jobs(42, RK, FR, ["baselines"], False) if j["method"] == "random"]
    b = [j["features"] for j in make_jobs(42, RK, FR, ["baselines"], False) if j["method"] == "random"]
    c = [j["features"] for j in make_jobs(43, RK, FR, ["baselines"], False) if j["method"] == "random"]
    assert a == b and a != c


def test_default_pilot_scope_is_28_fits_per_seed_with_one_random_draw():
    from pipelines.run_feature_reduction_study import DEFAULT_PARTS
    fr = {**FR, "random_draws": 1}
    jobs = list(make_jobs(42, RK, fr, DEFAULT_PARTS, smoke=False))
    counts = {}
    for j in jobs:
        counts[(j["arm"], j["method"])] = counts.get((j["arm"], j["method"]), 0) + 1
    assert len(jobs) == 28
    assert counts == {("A_decorr", "ranked"): 6, ("A_decorr", "random"): 5, ("A_decorr", "worst"): 5, ("C_no_dst_port", "ranked"): 6, ("D_original83", "ranked"): 6}
    assert not any(j["method"] in ("port_only", "probe_drop", "probe_add") for j in jobs)
