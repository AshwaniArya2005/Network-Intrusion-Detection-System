"""Experiment 0: audit before any temporal-feature work. Reads data, changes nothing outside its output folder.

    python -I scripts/audit_temporal_prereqs.py --step raw2017   # raw day files: timestamps, IPs, who sends what
    python -I scripts/audit_temporal_prereqs.py --step raw2018   # the same, streamed from the 2018 zip (all rows, never extracted)
    python -I scripts/audit_temporal_prereqs.py --step splits    # does the current per-class temporal split survive time windows?
    python -I scripts/audit_temporal_prereqs.py --step scores    # score direction of the scrapped detectors; One-Class SVM on 2018 per family
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

OUT = ROOT / "results/experiments/temporal_features_v1/audit"
SAMPLE = ROOT / "data/processed/cic2018_sample.parquet"
COLS = ["Src IP", "Dst IP", "Protocol", "Timestamp", "Flow Duration", "Label", "Attempted Category"]
WINDOWS = (1, 5, 10, 30, 60)


def family_of(label: pd.Series, attempted: pd.Series) -> pd.Series:
    """The pipeline's rule: BENIGN and "Attempted" flows are Normal."""
    label = label.astype(str).str.strip()
    return label.where((attempted == -1) & (label.str.upper() != "BENIGN"), "Normal")


def scan(chunks, day: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Per-(family) time facts and per-(family, source / destination) counts of one day file."""
    facts, src, dst = [], [], []
    for c in chunks:
        ts = pd.to_datetime(c["Timestamp"], errors="coerce")
        c = c.assign(family=family_of(c["Label"], c["Attempted Category"]), ts=ts, second=ts.dt.floor("s"), dur=c["Flow Duration"] / 1e6)
        facts.append(c.groupby("family").agg(flows=("family", "size"), bad_timestamps=("ts", lambda s: int(s.isna().sum())), first=("ts", "min"), last=("ts", "max"),
                                             median_duration_s=("dur", "median")))
        src.append(c.groupby(["family", "Src IP"]).size())
        dst.append(c.groupby(["family", "Dst IP"]).size())
    facts = pd.concat(facts).groupby("family").agg(flows=("flows", "sum"), bad_timestamps=("bad_timestamps", "sum"), first=("first", "min"), last=("last", "max"),
                                                   median_duration_s=("median_duration_s", "median"))  # median of chunk medians: indicative only
    join = lambda parts, name: pd.concat(parts).groupby(level=[0, 1]).sum().rename("flows").reset_index().rename(columns={"Src IP": "ip", "Dst IP": "ip"}).assign(role=name, day=day)
    return facts.reset_index().assign(day=day), join(src, "source"), join(dst, "destination")


def write_raw(year: str, scans: list) -> None:
    facts = pd.concat([s[0] for s in scans])
    facts.to_csv(OUT / f"facts_{year}.csv", index=False)
    ips = pd.concat([s[i] for s in scans for i in (1, 2)])
    normal = ips[ips["family"] == "Normal"].groupby(["role", "ip"])["flows"].sum()
    rows = []
    for (role, family), g in ips[ips["family"] != "Normal"].groupby(["role", "family"]):
        per_ip = g.groupby("ip")["flows"].sum().sort_values(ascending=False)
        has_normal = per_ip.index.isin(normal.loc[role].index)
        rows.append({"role": role, "family": family, "attack_flows": int(per_ip.sum()), "distinct_ips": len(per_ip), "top_ip_share": per_ip.iloc[0] / per_ip.sum(),
                     "share_from_ips_never_in_normal": per_ip[~has_normal].sum() / per_ip.sum(),
                     "normal_flows_of_the_same_ips": int(normal.loc[role].reindex(per_ip.index).fillna(0).sum())})
    pd.DataFrame(rows).round(4).to_csv(OUT / f"ip_overlap_{year}.csv", index=False)
    print(facts.to_string(index=False))
    print(pd.DataFrame(rows).round(3).to_string(index=False))


def raw2017() -> None:
    days = ("monday", "tuesday", "wednesday", "thursday", "friday")
    write_raw("2017", [scan([pd.read_csv(ROOT / f"data/raw/cic2017_improved/{d}.csv", usecols=COLS)], d) for d in days])


def raw2018() -> None:
    scans = []
    with zipfile.ZipFile(ROOT / "data/raw/cic2018_improved/CSECICIDS2018_improved.zip") as zf:
        for name in sorted(n for n in zf.namelist() if n.lower().endswith(".csv")):
            with zf.open(name) as fh:
                scans.append(scan(pd.read_csv(fh, usecols=COLS, chunksize=500_000), name.rsplit(".", 1)[0]))
            print("done", name, flush=True)
    write_raw("2018", scans)


def mixed_window_share(train_ts: np.ndarray, test_ts: np.ndarray, seconds: int) -> float:
    """Share of test flows whose trailing window [t - seconds, t] also holds at least one train flow (any class)."""
    train_ts = np.sort(train_ts)
    lo = np.searchsorted(train_ts, test_ts - np.timedelta64(seconds, "s"), side="left")
    return float((np.searchsorted(train_ts, test_ts, side="right") > lo).mean())


def splits() -> None:
    from src.data_loader import _assign_split, load_cic_improved
    from src.utils.config_loader import load_config

    data = load_config("configs/config.yaml")["data"]
    d17 = load_cic_improved(ROOT / "data/raw/cic2017_improved", label_map=data["label_map"], attempted=data["attempted"], split_protocol=data["split_protocol"], seed=42, include_meta=True)
    d17 = d17.rename(columns={"meta_timestamp": "timestamp"})[["attack_cat", "split", "timestamp"]]
    d18 = pd.read_parquet(SAMPLE, columns=["attack_cat", "timestamp"]).sort_values("timestamp", kind="stable").reset_index(drop=True)
    d18["split"] = _assign_split(d18["attack_cat"], d18["timestamp"], "temporal", 42)
    boundaries, mixed = [], []
    for year, df in (("2017", d17), ("2018", d18[d18["split"] != "gap"])):
        ts = pd.to_datetime(df["timestamp"]).to_numpy()
        train, test = (df["split"] == "train").to_numpy(), (df["split"] == "test").to_numpy()
        for family, g in df.groupby("attack_cat"):
            a, b = g.loc[g["split"] == "train", "timestamp"], g.loc[g["split"] == "test", "timestamp"]
            m = (df["attack_cat"] == family).to_numpy()
            boundaries.append({"year": year, "family": family, "train_flows": len(a), "test_flows": len(b), "train_ends": a.max(), "test_starts": b.min(),
                               "gap_seconds": (b.min() - a.max()).total_seconds() if len(a) and len(b) else np.nan,
                               "test_minutes_with_flows": int(pd.to_datetime(b).dt.floor("min").nunique())})
            for w in WINDOWS:
                if (test & m).any():
                    mixed.append({"year": year, "family": family, "window_s": w, "test_windows_holding_train_flows": mixed_window_share(ts[train], ts[test & m], w)})
    boundaries, mixed = pd.DataFrame(boundaries), pd.DataFrame(mixed)
    boundaries.to_csv(OUT / "split_boundaries.csv", index=False)
    mixed.round(4).to_csv(OUT / "split_window_mixing.csv", index=False)
    print(boundaries.to_string(index=False))
    print(mixed.pivot_table(index=["year", "family"], columns="window_s", values="test_windows_holding_train_flows").round(3).to_string())


def scores() -> None:
    from sklearn.ensemble import IsolationForest
    from sklearn.metrics import roc_auc_score
    from sklearn.neural_network import MLPRegressor
    from sklearn.svm import OneClassSVM
    from src.data_loader import _assign_split
    from src.evaluation.cross_dataset_protocol import split_positions
    from src.utils.config_loader import load_feature_sets

    # 1. direction: far-away points must score higher than the bulk, with the exact expressions the scrapped script used
    rng = np.random.default_rng(0)
    bulk, far = rng.normal(0, 1, (3000, 8)).astype("float32"), rng.normal(6, 1, (300, 8)).astype("float32")
    x, truth = np.vstack([bulk[2000:], far]), np.r_[np.zeros(1000), np.ones(300)]
    forest = IsolationForest(n_estimators=200, random_state=42).fit(bulk[:2000])
    svm = OneClassSVM(kernel="rbf", gamma="scale", nu=0.05).fit(bulk[:2000])
    ae = MLPRegressor(hidden_layer_sizes=(48, 16, 48), batch_size=256, max_iter=60, random_state=42, n_iter_no_change=60).fit(bulk[:2000], bulk[:2000])
    for name, s in (("isolation_forest -score_samples", -forest.score_samples(x)), ("one_class_svm -decision_function", -svm.decision_function(x)),
                    ("autoencoder mse", ((ae.predict(x) - x) ** 2).mean(axis=1))):
        print(f"direction check {name}: ROC-AUC {roc_auc_score(truth, s):.3f} (1.0 = higher means more unusual)")

    # 2. the 0.23: refit experiment B's One-Class SVM (seed 42) and break the ranking down by family
    features = list(load_feature_sets()["feature_pool"])
    df = pd.read_parquet(SAMPLE).sort_values("timestamp", kind="stable").reset_index(drop=True)
    df["split"] = _assign_split(df["attack_cat"], df["timestamp"], "temporal", 42)
    df = df[df["split"] != "gap"].reset_index(drop=True)
    normal_train = np.flatnonzero(((df["split"] == "train") & (df["attack_cat"] == "Normal")).to_numpy())
    _, fit = split_positions(normal_train, 0.15, 42)
    rng = np.random.default_rng(42)
    fit = rng.choice(fit, min(100_000, len(fit)), replace=False)
    log = lambda a: np.sign(a) * np.log1p(np.abs(a))
    clean = lambda rows: log(np.where(np.isfinite(a := df.iloc[rows][features].to_numpy(dtype=float)), a, np.nan))
    x_fit = clean(fit)
    median = np.nan_to_num(np.nanmedian(x_fit, axis=0))
    filled = np.where(np.isnan(x_fit), median, x_fit)
    mean, std = filled.mean(axis=0), np.where(filled.std(axis=0) > 1e-12, filled.std(axis=0), 1.0)
    scale = lambda a: np.clip((np.where(np.isnan(a), median, a) - mean) / std, -10, 10).astype("float32")
    x_fit = scale(x_fit)
    model = OneClassSVM(kernel="rbf", gamma="scale", nu=0.05, cache_size=1000).fit(x_fit[np.random.default_rng(42).choice(len(x_fit), 10_000, replace=False)])
    test = np.flatnonzero((df["split"] == "test").to_numpy())
    test = np.sort(np.random.default_rng(0).choice(test, min(200_000, len(test)), replace=False))  # a subset of the test flows is enough for a ranking
    family = df["attack_cat"].to_numpy()[test]
    s = np.concatenate([-model.decision_function(scale(clean(part))) for part in np.array_split(test, 20)])
    normal = family == "Normal"
    rows = [{"family": f, "n": int((family == f).sum()), "roc_auc_vs_normal": roc_auc_score(family[normal | (family == f)] == f, s[normal | (family == f)]),
             "median_score": float(np.median(s[family == f]))} for f in sorted(set(family) - {"Normal"})]
    rows.append({"family": "Normal", "n": int(normal.sum()), "roc_auc_vs_normal": np.nan, "median_score": float(np.median(s[normal]))})
    out = pd.DataFrame(rows)
    out.round(4).to_csv(OUT / "ocsvm_2018_by_family.csv", index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--step", choices=["raw2017", "raw2018", "splits", "scores"], required=True)
    step = parser.parse_args().step
    OUT.mkdir(parents=True, exist_ok=True)
    {"raw2017": raw2017, "raw2018": raw2018, "splits": splits, "scores": scores}[step]()
