"""The corrected-CIC-IDS2017 loader on the synthetic day files of tests/cic_fixture.py (real raw format, real loader)."""
import numpy as np
import pandas as pd
import pytest

from src.data_loader import SPLIT_PROTOCOLS, load_cic_improved, load_dataset
from tests.cic_fixture import FEATURES, ZERO_DAY_NAMES, cic_test_config, make_raw_frame, write_raw_cic


def test_loader_returns_features_labels_and_split(cic_frame):
    assert set(FEATURES) <= set(cic_frame.columns) and {"attack_cat", "label", "split"} <= set(cic_frame.columns)
    assert set(cic_frame["split"]) == {"train", "test"}                                  # the gap rows are dropped
    assert np.isfinite(cic_frame[FEATURES].to_numpy()).all() or cic_frame[FEATURES].isna().any().any()   # +-inf became NaN, nothing infinite is left
    assert not np.isinf(cic_frame[FEATURES].to_numpy()).any()
    assert (cic_frame["label"] == (cic_frame["attack_cat"] != "Normal")).all()


def test_label_map_merges_and_attempted_flows_become_normal(cic_frame):
    cats = set(cic_frame["attack_cat"])
    assert "Portscan" in cats and "Infiltration - Portscan" not in cats and "Web Attack" in cats
    assert not any("Attempted" in c for c in cats)
    assert {"DoS Slowloris", "Normal"} <= cats


def test_attempted_drop_removes_the_flagged_flows(cic_config):
    meta = dict(cic_config, data=dict(cic_config["data"], include_meta=True))
    kept = load_dataset(meta)                                                            # 'benign': flagged flows stay, as Normal
    flagged = kept[kept["meta_attempted"]]
    assert 0 < len(flagged) <= 6 and set(flagged["attack_cat"]) == {"Normal"}            # (flows in the dropped gap rows are not counted)
    dropped = load_dataset(dict(meta, data=dict(meta["data"], attempted="drop")))
    assert not dropped["meta_attempted"].any()
    with pytest.raises(ValueError):
        load_dataset(dict(cic_config, data=dict(cic_config["data"], attempted="maybe")))


def test_temporal_split_is_seed_independent_and_ordered_per_class(cic_raw_dir):
    a = load_cic_improved(cic_raw_dir, seed=1, include_meta=True, max_train_per_class=None)
    b = load_cic_improved(cic_raw_dir, seed=99, include_meta=True, max_train_per_class=None)
    pd.testing.assert_frame_equal(a, b)                                                  # no randomness without the training cap
    for cls, g in a.groupby("attack_cat"):
        last_train = g.loc[g["split"] == "train", "meta_timestamp"].max()
        first_test = g.loc[g["split"] == "test", "meta_timestamp"].min()
        assert last_train <= first_test, cls                                             # a class's test flows all come after its training flows


def test_training_cap_never_touches_the_test_split(cic_raw_dir):
    full = load_cic_improved(cic_raw_dir, max_train_per_class=None)
    capped = load_cic_improved(cic_raw_dir, max_train_per_class=20)
    assert (capped[capped["split"] == "train"].groupby("attack_cat").size() <= 20).all()
    assert (full["split"] == "test").sum() == (capped["split"] == "test").sum()


def test_include_meta_adds_identifiers_without_changing_the_rest(cic_raw_dir):
    plain = load_cic_improved(cic_raw_dir)
    meta = load_cic_improved(cic_raw_dir, include_meta=True)
    assert {"meta_flow_id", "meta_src_ip", "meta_attempted", "meta_raw_label", "meta_timestamp"} <= set(meta.columns)
    pd.testing.assert_frame_equal(plain, meta[plain.columns])


def test_unknown_split_protocol_and_missing_files_fail_loudly(cic_raw_dir, tmp_path):
    with pytest.raises(ValueError):
        load_cic_improved(cic_raw_dir, split_protocol="nope")
    with pytest.raises(FileNotFoundError):
        load_cic_improved(tmp_path)
    assert set(SPLIT_PROTOCOLS) == {"temporal", "daynormal", "random"}


def test_exact_duplicates_are_removed(tmp_path):
    folder = write_raw_cic(tmp_path)
    monday = folder / "monday.csv"
    df = pd.read_csv(monday)
    pd.concat([df, df.iloc[:5]], ignore_index=True).to_csv(monday, index=False)
    assert len(load_cic_improved(folder, max_train_per_class=None)) == len(load_cic_improved(write_raw_cic(tmp_path / "again"), max_train_per_class=None))


def test_fixture_covers_all_zero_day_families_and_features():
    raw = make_raw_frame()
    assert len(FEATURES) == 83 and raw.shape[1] == 83 + 8
    assert {"Botnet", "Heartbleed"} <= set(raw["Label"]) and set(ZERO_DAY_NAMES) == {"Botnet", "Web Attack", "Infiltration", "Heartbleed"}


def test_repeated_loads_hit_the_cache_return_equal_independent_frames_and_see_changed_files(tmp_path):
    from src.data_loader import _cic_base
    folder = write_raw_cic(tmp_path)
    _cic_base.cache_clear()
    a = load_cic_improved(folder, seed=1, max_train_per_class=30)
    hits = _cic_base.cache_info().hits
    b = load_cic_improved(folder, seed=1, max_train_per_class=30)
    assert _cic_base.cache_info().hits == hits + 1 and a.equals(b)
    a.iloc[0, 0] = -999.0                                                                 # a caller changing its frame must not change the cached one
    assert load_cic_improved(folder, seed=1, max_train_per_class=30).equals(b)
    c = load_cic_improved(folder, seed=2, max_train_per_class=30)                         # another seed: same cached base, another training sample
    assert not c.equals(b) and _cic_base.cache_info().misses == 1
    monday = folder / "monday.csv"
    monday.write_text(monday.read_text().replace("BENIGN", "Heartbleed", 3))               # a changed file changes the key
    load_cic_improved(folder, seed=1, max_train_per_class=30)
    assert _cic_base.cache_info().misses == 2
