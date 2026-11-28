"""A tiny synthetic stand-in for the corrected CIC-IDS2017 day files, in the real raw format (91 columns: the 83 CICFlowMeter features plus
id, Flow ID, Src IP, Src Port, Dst IP, Timestamp, Label, Attempted Category), so tests exercise the REAL loader (`src.data_loader.load_dataset`),
split and pipelines on a few thousand rows in seconds. The numbers are not results: classes differ by a few shifted features, nothing more.

    raw = write_raw_cic(tmp_path)                    # five day CSVs under tmp_path/cic2017_improved
    cfg = cic_test_config(raw)                       # the project config pointing at them, small caps
    df = load_dataset(cfg)                           # 83 features + attack_cat + label + split
"""
from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
FEATURES = yaml.safe_load((ROOT / "configs" / "feature_sets.yaml").read_text(encoding="utf-8"))["feature_pool"]
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
# raw label -> (rows, the features that shift for it)
KNOWN = {"BENIGN": 260, "DoS Hulk": 120, "DDoS": 100, "DoS GoldenEye": 70, "DoS Slowloris": 70, "DoS Slowhttptest": 60, "FTP-Patator": 70, "SSH-Patator": 70,
         "Infiltration - Portscan": 120}
ZERO_DAY = {"Botnet": 40, "Web Attack - XSS": 30, "Infiltration": 20, "Heartbleed": 12}
RAW_NAMES = {"dst_port": "Dst Port"}                    # snake_case is accepted by the loader as is; one real name kept as an example of the original header style


def _frame(label: str, n: int, k: int, rng: np.random.Generator, start: pd.Timestamp) -> pd.DataFrame:
    X = np.abs(rng.normal(10.0, 3.0, size=(n, len(FEATURES))))
    X[:, (k * 3) % len(FEATURES)] += 25 + 4 * k                      # every class shifts a few distinct features
    X[:, (k * 3 + 1) % len(FEATURES)] += 15 + 3 * k
    X[:, (k * 3 + 2) % len(FEATURES)] *= 1 + 0.4 * k
    df = pd.DataFrame(X.round(3), columns=FEATURES)
    df["dst_port"] = rng.integers(1, 9000, n)
    df["protocol"] = rng.choice([6, 17], n)
    # one unrepresentable value as in the real files, to keep the +-inf handling honest
    df.loc[0, "flow_bytes_s"] = np.inf
    span = pd.Timedelta(hours=2 + k)
    df["Timestamp"] = (start + pd.to_timedelta(np.sort(rng.random(n)) * span.total_seconds(), unit="s")).strftime("%Y-%m-%d %H:%M:%S")
    df["Label"] = label
    df["Attempted Category"] = -1
    return df


def make_raw_frame(seed: int = 0, scale: float = 1.0, attempted: int = 6) -> pd.DataFrame:
    """The concatenated raw frame of all days (before it is split into files). `attempted` Normal-looking flows are marked as 'Attempted' attacks."""
    rng = np.random.default_rng(seed)
    parts = []
    for k, (label, n) in enumerate({**KNOWN, **ZERO_DAY}.items()):
        day = pd.Timestamp("2017-07-03") + pd.Timedelta(days=k % 5, hours=8)
        parts.append(_frame(label, max(8, int(n * scale)), k, rng, day))
    df = pd.concat(parts, ignore_index=True)
    benign = np.flatnonzero((df["Label"] == "BENIGN").to_numpy())[:attempted]
    df.loc[benign, "Label"] = "Infiltration - Portscan - Attempted"
    df.loc[benign, "Attempted Category"] = 1
    df.insert(0, "id", np.arange(len(df)))
    df.insert(1, "Flow ID", [f"10.0.0.{i % 200}-10.0.1.{i % 90}-{i % 60000}-80-6" for i in range(len(df))])
    df.insert(2, "Src IP", [f"10.0.0.{i % 200}" for i in range(len(df))])
    df.insert(3, "Src Port", rng.integers(1024, 65000, len(df)))
    df.insert(4, "Dst IP", [f"10.0.1.{i % 90}" for i in range(len(df))])
    return df


def write_raw_cic(root: Path, seed: int = 0, scale: float = 1.0) -> Path:
    """Write the five day files (monday.csv ... friday.csv) under root/cic2017_improved and return that folder."""
    folder = Path(root) / "cic2017_improved"
    folder.mkdir(parents=True, exist_ok=True)
    df = make_raw_frame(seed, scale)
    day = pd.to_datetime(df["Timestamp"]).dt.dayofweek.clip(upper=4)
    for i, name in enumerate(DAYS):
        part = df[day == i]
        part.rename(columns=RAW_NAMES).to_csv(folder / f"{name}.csv", index=False)
    return folder


def cic_test_config(raw_dir: Path, seed: int = 42, base: dict | None = None) -> dict:
    """The real project config pointing at the fixture, with a small training cap. Paths for outputs are NOT redirected: pass tmp paths when a test writes."""
    from src.utils.config_loader import load_config
    cfg = copy.deepcopy(base) if base is not None else load_config()
    cfg["paths"]["cic_improved_dir"] = str(raw_dir)
    cfg["project"]["seed"] = seed
    cfg["data"]["max_train_per_class"] = 150
    cfg["data"]["unknown_attack_categories"] = list(ZERO_DAY_NAMES)
    return cfg


ZERO_DAY_NAMES = ("Botnet", "Web Attack", "Infiltration", "Heartbleed")
