"""The 83-feature CIC pool: tiers, exclusions, narrative coverage and the dataset checksum list."""
import pytest

from src.utils.config_loader import choose_pool, load_config, load_feature_sets, scheme_tag, tagged
from src.xai.narrative_generator import FEATURE_DESCRIPTIONS
from tests.cic_fixture import FEATURES, ROOT


def test_pool_is_the_83_cic_features_and_tier_names_match_sizes():
    fsets = load_feature_sets()
    assert fsets["feature_pool"] == FEATURES and len(set(FEATURES)) == 83
    assert all(int(name) == size for name, size in fsets["feature_sets"].items()) and list(fsets["feature_sets"]) == ["83", "40", "30", "20", "15"]


def test_choose_pool_uses_the_base_pool_and_rejects_bad_options(cic_frame):
    config, fsets = load_config(), load_feature_sets()
    cfg, fs = choose_pool(config, fsets, cic_frame.columns)
    assert fs["pool_name"] == "base" and len(fs["feature_pool"]) == 83 and scheme_tag(cfg) == ""
    assert cfg["experiments"]["feature_sets"] == config["experiments"]["feature_sets"]
    with pytest.raises(ValueError, match="auto, base or full"):
        choose_pool(dict(config, feature_selection=dict(config["feature_selection"], pool="x")), fsets, cic_frame.columns)


def test_exclude_removes_a_feature_and_tags_the_outputs(cic_frame):
    config, fsets = load_config(), load_feature_sets()
    excl = dict(config, feature_selection=dict(config["feature_selection"], exclude=["dst_port"]))
    cfg, fs = choose_pool(excl, fsets, cic_frame.columns)
    assert "dst_port" not in fs["feature_pool"] and len(fs["feature_pool"]) == 82
    assert cfg["experiments"]["feature_sets"][0] == "82" and tagged(cfg, "experiment_results.csv") == "experiment_results_82f.csv"
    with pytest.raises(ValueError, match="not in the"):
        choose_pool(dict(config, feature_selection=dict(config["feature_selection"], exclude=["not_a_feature"])), fsets, cic_frame.columns)


def test_narrative_describes_every_feature_of_the_pool():
    assert set(FEATURES) <= set(FEATURE_DESCRIPTIONS)


def test_dataset_checksum_list_covers_the_five_day_files():
    lines = [ln.split() for ln in (ROOT / "handoff" / "data" / "checksums.sha256").read_text().splitlines() if ln.strip()]
    names = {n.lstrip("*") for _, n in lines}
    assert {f"{d}.csv" for d in ("monday", "tuesday", "wednesday", "thursday", "friday")} <= names
    assert all(len(h) == 64 for h, _ in lines)
