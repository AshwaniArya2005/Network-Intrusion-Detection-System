"""Data loading for the corrected CIC-IDS2017 (Liu et al., CNS 2022 "improved" release), the project's dataset.

`load_dataset(config)` is the entry point every pipeline uses: it reads the five day CSVs under `paths.cic_improved_dir`, applies the label map,
the "Attempted" policy, exact-duplicate removal, the split protocol and the per-class training cap of the `data` section, and returns one frame
with the native CICFlowMeter feature columns, `attack_cat`, `label` and `split`. See handoff/data/DATASETS.md for sources and checksums.
The UNSW-NB15 loaders and synthetic generators of the first version of the project were removed (git tag `pre-cic-switch`).
"""
from __future__ import annotations

import functools
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def _class_split_counts(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby(["attack_cat", "split"]).size().unstack(fill_value=0).reindex(columns=["train", "test"], fill_value=0)


# ---------------------------------------------------------------------------------------------
# Corrected CIC-IDS2017 (Liu et al., CNS 2022 "improved" release): the project's primary dataset.
# ---------------------------------------------------------------------------------------------
CIC_IMPROVED_DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
# Identifiers and bookkeeping that are never model features (IPs / source port / flow id identify the lab setup, not the behaviour).
CIC_IMPROVED_NON_FEATURES = {"id", "flow_id", "src_ip", "dst_ip", "src_port", "timestamp", "label", "attempted_category"}
SPLIT_PROTOCOLS = ("temporal", "daynormal", "random")


def _snake(col: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", col.strip().lower()).strip("_")


def _assign_split(y: pd.Series, ts: pd.Series, protocol: str, seed: int, normal: str = "Normal") -> np.ndarray:
    """"train" / "test" / "gap" per row. The pipeline carves its own validation set out of "train", so the temporal cuts are 75 | 1% gap | 24%.
      temporal   per class, flows in time order: first 75% train, 1% gap, last 24% test (a flow never has a near neighbour on the other side)
      daynormal  as temporal for attacks; Normal flows of Mon-Wed train, Thu-Fri test (Normal drift across days, UNSW's failure mode)
      random     stratified random 75 / 25 (optimistic: neighbouring flows leak across the split; kept as the reference)"""
    if protocol not in SPLIT_PROTOCOLS:
        raise ValueError(f"data.split_protocol must be one of {SPLIT_PROTOCOLS}, got {protocol!r}")
    part = np.full(len(y), "gap", dtype=object)
    rng = np.random.default_rng(seed)
    dow = ts.dt.dayofweek.values
    for _, idx in y.groupby(y).groups.items():
        idx = np.asarray(idx)
        if protocol == "daynormal" and y.values[idx[0]] == normal:
            part[idx[dow[idx] <= 2]], part[idx[dow[idx] >= 3]] = "train", "test"
            continue
        if protocol == "random":
            idx, cuts = rng.permutation(idx), (0.75, 0.75)
        else:
            idx, cuts = idx[np.argsort(ts.values[idx], kind="stable")], (0.75, 0.76)
        a, c = (int(len(idx) * f) for f in cuts)
        part[idx[:a]], part[idx[c:]] = "train", "test"
    return part


def _file_key(raw_dir: Path) -> tuple:
    """(path, size, mtime) of the five day files: the cache key of `_cic_base`, so a changed file is never served from the cache."""
    return tuple((str(raw_dir / f"{d}.csv"), (raw_dir / f"{d}.csv").stat().st_size, (raw_dir / f"{d}.csv").stat().st_mtime_ns) for d in CIC_IMPROVED_DAYS)


@functools.lru_cache(maxsize=1)
def _cic_base(file_key: tuple, label_map_items: tuple, attempted: str, drop_duplicates: bool, include_meta: bool) -> tuple[pd.DataFrame, list[str]]:
    """The seed- and split-independent part of loading: parse the five day files, label map, Attempted policy, time order, exact-duplicate removal.
    Cached for ONE configuration (a study loads the same data once per seed; the split and the training cap, which depend on the seed, are applied afterwards by the caller)."""
    files = [Path(k[0]) for k in file_key]
    label_map = dict(label_map_items)
    logger.info(f"Loading corrected CIC-IDS2017 from {files[0].parent}")
    # one day file at a time, features converted to float32 immediately: the peak memory is a fraction of parsing all five files as float64 / int64 first (identical values)
    extra = ["timestamp", "attempted_category", "label"] + (["id", "flow_id", "src_ip", "dst_ip", "src_port"] if include_meta else [])
    xs, rest = [], []
    for f in files:
        part = pd.read_csv(f, low_memory=False)
        part.columns = [_snake(c) for c in part.columns]
        features = [c for c in part.columns if c not in CIC_IMPROVED_NON_FEATURES]
        xs.append(part[features].apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan).astype("float32"))
        rest.append(part[extra].copy())
        del part
    X, df = pd.concat(xs, ignore_index=True), pd.concat(rest, ignore_index=True)
    del xs, rest
    ts = pd.to_datetime(df["timestamp"])
    attempted_mask = df["attempted_category"] != -1
    label = df["label"].str.strip().where(~attempted_mask, "BENIGN").replace({"BENIGN": "Normal"}).replace(label_map)
    out = X.assign(attack_cat=label.values, label=(label != "Normal").astype(int).values, _ts=ts.values)
    if include_meta:
        out = out.assign(**{f"meta_{c}": df[c].values for c in ("id", "flow_id", "src_ip", "dst_ip", "src_port", "attempted_category")}, meta_attempted=attempted_mask.values,
                         meta_raw_label=df["label"].str.strip().values)
    if attempted == "drop":
        out = out[~attempted_mask.values]
        logger.info(f"Dropped {int(attempted_mask.sum())} 'Attempted' flows")
    out = out.sort_values("_ts", kind="stable").reset_index(drop=True)
    n_before = len(out)
    if drop_duplicates:
        out = out.drop_duplicates(subset=features + ["attack_cat"], keep="first").reset_index(drop=True)
    logger.info(f"Dropped {n_before - len(out)} exact duplicate rows ({n_before} -> {len(out)})")
    return out, features


def load_cic_improved(raw_dir: str | Path, label_map: dict[str, str] | None = None, attempted: str = "benign", split_protocol: str = "temporal",
                      max_train_per_class: int | None = None, seed: int = 42, drop_duplicates: bool = True, include_meta: bool = False) -> pd.DataFrame:
    """Load the corrected CIC-IDS2017 day files (data/raw/cic2017_improved/{monday..friday}.csv, see scripts/download_datasets.py).

    Returns native CICFlowMeter feature columns (snake_case), `attack_cat`, `label` (0 Normal / 1 attack) and
    `split` ("train" / "test"), rows in time order. `label_map` renames/merges raw labels (e.g. "Infiltration - Portscan" -> "Portscan").
    `attempted`: the authors' "Attempted" flows (intended attacks showing no malicious behaviour; never a class of their own) become Normal
    ("benign", their recommendation when in doubt) or are removed ("drop"). Exact duplicates (features + label) are dropped. `max_train_per_class`
    caps every class of the TRAIN split (random, seeded; the test split is never subsampled) to bound the cost of the many-fit studies.
    `include_meta` adds the raw flow identifiers as `meta_*` columns (flow id, IPs, source port, timestamp, the "Attempted" marker and category, the raw label) for ERROR ANALYSIS only: they are
    never features (the pipelines name their feature lists explicitly) and the default (False) leaves every frame exactly as before."""
    if attempted not in ("benign", "drop"):
        raise ValueError(f"data.attempted must be 'benign' or 'drop', got {attempted!r}")
    raw_dir = Path(raw_dir)
    missing = [str(raw_dir / f"{d}.csv") for d in CIC_IMPROVED_DAYS if not (raw_dir / f"{d}.csv").exists()]
    if missing:
        raise FileNotFoundError(f"Corrected CIC-IDS2017 files not found: {missing}. See scripts/download_datasets.py for the download.")
    base, _ = _cic_base(_file_key(raw_dir), tuple(sorted((label_map or {}).items())), attempted, bool(drop_duplicates), bool(include_meta))
    out = base.copy()                                                     # the cached frame is never handed out
    out["split"] = _assign_split(out["attack_cat"], pd.Series(pd.to_datetime(out["_ts"])), split_protocol, seed)
    out = out[out["split"] != "gap"]
    out = out.rename(columns={"_ts": "meta_timestamp"}) if include_meta else out.drop(columns="_ts")
    if max_train_per_class:
        rng = np.random.default_rng(seed)
        keep = np.ones(len(out), dtype=bool)
        train_pos = np.flatnonzero((out["split"] == "train").values)
        for cls, pos in pd.Series(train_pos).groupby(out["attack_cat"].values[train_pos]):
            if len(pos) > max_train_per_class:
                keep[rng.choice(pos.values, size=len(pos) - max_train_per_class, replace=False)] = False
        out = out[keep]
    logger.info(f"CIC-IDS2017 split '{split_protocol}': " + ", ".join(f"{k}={v}" for k, v in out["split"].value_counts().items()))
    return out.reset_index(drop=True)


def load_dataset(config: dict) -> pd.DataFrame:
    """The project's dataset, per `config`: corrected CIC-IDS2017 with the label map / Attempted handling / split protocol / train cap of the `data` section."""
    from src.utils.config_loader import resolve_path
    data = config["data"]
    return load_cic_improved(resolve_path(config["paths"]["cic_improved_dir"]), label_map=data.get("label_map"), attempted=data.get("attempted", "benign"),
                             split_protocol=data.get("split_protocol", "temporal"), max_train_per_class=data.get("max_train_per_class"),
                             seed=config["project"]["seed"], include_meta=data.get("include_meta", False))
