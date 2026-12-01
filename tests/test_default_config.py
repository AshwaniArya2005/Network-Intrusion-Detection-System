"""The shipped default (configs/config.yaml): the merged slow_dos scheme with the open-set threshold calibrated on Normal validation flows (5% budget). The rest of the suite runs on the
frozen 9-class configuration (tests/conftest.py); this file reads the real default file."""
import json
from pathlib import Path

import yaml

from scripts.make_reference_checkpoint import artifact_paths, record_path
from src.utils.config_loader import load_yaml, scheme_tag
from tests.cic_fixture import ROOT


def _default():
    return load_yaml(ROOT / "configs" / "config.yaml")


def test_the_default_is_the_merged_scheme_calibrated_on_normal_flows():
    cfg = _default()
    assert cfg["data"]["label_scheme"] == "slow_dos" and cfg["open_set"]["calibration"] == "normal" and cfg["open_set"]["target_false_unknown_rate"] == 0.05
    assert cfg["data"]["label_schemes"]["slow_dos"]["merge_groups"] == {"Slow DoS": ["DoS Slowhttptest", "DoS Slowloris"]}
    assert scheme_tag(cfg) == "_slow_dos_normal5"


def test_the_default_names_are_the_committed_slow_dos_normal5_checkpoint():
    cfg = _default()
    cfg["dashboard"]["feature_set"] = "58"
    assert record_path(cfg).as_posix() == "handoff/checkpoints/reference_model_slow_dos_normal5.json"
    record = json.loads((ROOT / record_path(cfg)).read_text())
    committed = {f.name for f in (ROOT / "handoff" / "checkpoints" / "reference_slow_dos_normal5").iterdir()}
    assert {p.name for p in artifact_paths(cfg).values()} == committed and record["label_scheme"] == "slow_dos" and record["open_set_calibration"] == "normal"


def test_the_frozen_9class_reference_is_still_one_command_away():
    for name, scheme, calibration in (("current", "current", "all_known"), ("slow_dos", "slow_dos", "all_known"), ("slow_dos_normal5", "slow_dos", "normal")):
        cfg = yaml.safe_load((ROOT / "configs" / f"{name}.yaml").read_text(encoding="utf-8"))
        assert cfg["data"]["label_scheme"] == scheme and cfg["open_set"]["calibration"] == calibration and cfg["paths"]["results_dir"] == f"results/experiments/{name}_model_v1"
    assert scheme_tag(yaml.safe_load((ROOT / "configs" / "current.yaml").read_text(encoding="utf-8"))) == ""
