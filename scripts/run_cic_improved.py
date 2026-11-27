"""Headline experiment on the corrected CIC-IDS2017 (Liu et al. 2022, CNS2022 'improved' release).

Mirrors the UNSW-NB15 headline: closed-set accuracy / macro F1 / attack-vs-normal FPR, plus a
max-softmax open-set check, under two protocols so the train/test shift can be measured:
  random    stratified random split (optimistic: neighbouring flows leak across the split)
  temporal  per class, flows sorted by time: first 60% train | next 15% val | 1% gap | last 24% test

Usage (repo root): python scripts/run_cic_improved.py [--seeds 42 43 44] [--n-jobs 6]
Data: data/raw/cic2017_improved/{monday..friday}.csv  (see scripts/download_datasets.py notes)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/cic2017_improved"
OUT = ROOT / "results/cic_improved"
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
DROP = ["id", "Flow ID", "Src IP", "Dst IP", "Src Port", "Timestamp", "Label", "Attempted Category", "ts", "y"]  # identifiers / bookkeeping / the target, never features
MERGE = {"Infiltration - Portscan": "Portscan"}  # same behaviour (a scan) launched from the compromised host
UNKNOWN = ["Botnet", "Web Attack", "Infiltration", "Heartbleed"]  # rare / structurally different families held out for the open-set check


def load() -> pd.DataFrame:
    df = pd.concat([pd.read_csv(RAW / f"{d}.csv", low_memory=False) for d in DAYS], ignore_index=True)
    df["ts"] = pd.to_datetime(df["Timestamp"])
    lab = df["Label"].str.strip()
    # authors' advice: 'Attempted' flows (no malicious behaviour) are never a class of their own; Benign is the safe choice
    lab = lab.where(df["Attempted Category"] == -1, "BENIGN").replace(MERGE)
    lab = lab.where(~lab.str.startswith("Web Attack"), "Web Attack")
    df["y"] = lab.replace({"BENIGN": "Normal"})
    n0 = len(df)
    X = df.drop(columns=DROP).replace([np.inf, -np.inf], np.nan)
    keep = ~pd.concat([X, df["y"]], axis=1).duplicated()  # exact duplicate (features + label) rows carry no information and inflate random-split scores
    print(f"rows {n0} -> {keep.sum()} after dropping {n0 - keep.sum()} exact duplicates ({1 - keep.mean():.1%})")
    assert "y" not in X.columns and "ts" not in X.columns, "target/time leaked into features"
    X, y, ts = X[keep].astype("float32").reset_index(drop=True), df.loc[keep, "y"].reset_index(drop=True), df.loc[keep, "ts"].reset_index(drop=True)
    return X, y, ts


def split(y: pd.Series, ts: pd.Series, protocol: str, seed: int):
    n = len(y)
    part = np.full(n, "gap", dtype=object)
    rng = np.random.default_rng(seed)
    for _, idx in y.groupby(y).groups.items():
        idx = np.asarray(idx)
        if protocol == "daynormal" and y.values[idx[0]] == "Normal":
            # Normal traffic: Mon-Wed -> train/val (first 80% / last 20% by time), Thu-Fri -> test. Tests Normal drift across days (UNSW's failure mode).
            idx = idx[np.argsort(ts.values[idx], kind="stable")]
            early = idx[ts.dt.dayofweek.values[idx] <= 2]
            a = int(len(early) * 0.8)
            part[early[:a]], part[early[a:]], part[idx[ts.dt.dayofweek.values[idx] >= 3]] = "train", "val", "test"
            continue
        if protocol == "random":
            idx = rng.permutation(idx)
            cuts = [0.6, 0.75, 0.75]  # no gap for random
        else:
            idx = idx[np.argsort(ts.values[idx], kind="stable")]
            cuts = [0.6, 0.75, 0.76]
        a, b, c = (int(len(idx) * f) for f in cuts)
        part[idx[:a]], part[idx[a:b]], part[idx[c:]] = "train", "val", "test"
    return part


def run(X, y, ts, protocol, seed, n_jobs):
    part = split(y, ts, protocol, seed)
    known = sorted(set(y) - set(UNKNOWN))
    cid = {c: i for i, c in enumerate(known)}
    is_known = y.isin(known).values
    tr, va, te = (part == p for p in ("train", "val", "test"))
    # unknown families are purged from train/val so the model never sees them (they only appear in test)
    ktr, kva = tr & is_known, va & is_known
    model = xgb.XGBClassifier(n_estimators=150, max_depth=8, learning_rate=0.1, tree_method="hist", n_jobs=n_jobs,
                              random_state=seed, objective="multi:softprob", eval_metric="mlogloss")
    model.fit(X[ktr], y[ktr].map(cid))
    tk = te & is_known
    p = model.predict_proba(X[tk])
    pred = p.argmax(1)
    yt = y[tk].map(cid).values
    normal = cid["Normal"]
    att, npred = yt != normal, pred != normal
    r = dict(protocol=protocol, seed=seed, n_train=int(ktr.sum()), n_test_known=int(tk.sum()),
             accuracy=accuracy_score(yt, pred), macro_f1=f1_score(yt, pred, average="macro"),
             weighted_f1=f1_score(yt, pred, average="weighted"),
             detection_rate=float(npred[att].mean()), fpr=float(npred[~att].mean()),
             val_accuracy=accuracy_score(y[kva].map(cid), model.predict(X[kva])))
    conf = p.max(1)  # ECE (15 equal-width bins on max-prob) and multiclass Brier, same definitions as the UNSW tables
    bins = np.minimum((conf * 15).astype(int), 14)
    r["ece"] = float(sum((bins == b).mean() * abs((pred[bins == b] == yt[bins == b]).mean() - conf[bins == b].mean()) for b in range(15) if (bins == b).any()))
    r["brier"] = float(((p - np.eye(len(known))[yt]) ** 2).sum(1).mean())
    for c in known:
        m = yt == cid[c]
        r[f"recall_{c}"] = float((pred[m] == cid[c]).mean()) if m.any() else np.nan
    # open-set: max-softmax, threshold = 5th percentile of val-known confidence on Normal (target ~5% Normal false alarms)
    conf_va = model.predict_proba(X[kva]).max(1)
    thr = np.quantile(conf_va[(y[kva] == "Normal").values], 0.05)
    tu = te & ~is_known
    conf_k, conf_u = p.max(1), model.predict_proba(X[tu]).max(1)
    r.update(open_auroc=float(roc_auc_score(np.r_[np.zeros(len(conf_k)), np.ones(len(conf_u))], -np.r_[conf_k, conf_u])),
             open_unknown_detect=float((conf_u < thr).mean()), open_normal_false_alarm=float((conf_k[yt == normal] < thr).mean()),
             n_unknown_test=int(tu.sum()))
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44])
    ap.add_argument("--n-jobs", type=int, default=6)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    X, y, ts = load()
    print(y.value_counts().to_string())
    # best-possible accuracy on known classes: identical feature vectors can only get one label (same definition as the UNSW 'ceiling')
    kn = ~y.isin(UNKNOWN).values
    h = pd.util.hash_pandas_object(X[kn], index=False)
    ceil = float(pd.DataFrame({"h": h.values, "y": y[kn].values}).groupby(["h", "y"]).size().groupby("h").max().sum() / kn.sum())
    print(f"ceiling (best possible accuracy, known classes, duplicates removed): {ceil:.4f}")
    (OUT / "ceiling.json").write_text(json.dumps({"ceiling_known_classes": ceil}))
    rows = []
    for protocol in ("temporal", "daynormal", "random"):
        for s in (a.seeds if protocol == "random" else a.seeds[:1]):  # temporal splits are deterministic, extra seeds would repeat the same run
            rows.append(run(X, y, ts, protocol, s, a.n_jobs))
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items() if not k.startswith("recall_")}, flush=True)
            pd.DataFrame(rows).to_csv(OUT / "headline_seeds.csv", index=False)
    df = pd.DataFrame(rows)
    num = df.drop(columns=["seed"]).groupby("protocol").agg(["mean", "std"])
    num.to_csv(OUT / "headline_summary.csv")
    print(num.T.to_string())
