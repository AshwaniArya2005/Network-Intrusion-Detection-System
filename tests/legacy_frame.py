"""A small hand-built frame in the column format of the retired UNSW-NB15 loader (categorical proto / service / state, sbytes, dbytes, rate ...).

The CIC pipeline has no categorical or engineered features, but `src.preprocessing` (categorical encoding, engineered ratios) and `src.feature_selection` still
support them and are used by src/adaptation.py and src/evaluation/overlap.py; the tests of that support build their data here instead of loading a dataset."""
from __future__ import annotations

import numpy as np
import pandas as pd

CLASSES = ["Normal", "Generic", "Exploits", "Fuzzers", "DoS", "Reconnaissance", "Worms", "Shellcode"]


def legacy_frame(n_rows: int = 200, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cat = np.array([CLASSES[i % len(CLASSES)] for i in range(n_rows)])
    k = np.array([CLASSES.index(c) for c in cat])
    df = pd.DataFrame({
        "dur": rng.random(n_rows) * 5 + k, "proto": rng.choice(["tcp", "udp", "icmp"], n_rows), "service": rng.choice(["-", "http", "dns"], n_rows),
        "state": rng.choice(["FIN", "CON", "INT"], n_rows), "spkts": rng.integers(1, 50, n_rows).astype(float) + k, "dpkts": rng.integers(0, 50, n_rows).astype(float),
        "sbytes": rng.integers(40, 5000, n_rows).astype(float) + 300 * k, "dbytes": rng.integers(0, 5000, n_rows).astype(float),
        "rate": rng.random(n_rows) * 1000 + 100 * k, "sttl": rng.choice([31, 62, 254], n_rows).astype(float), "dttl": rng.choice([0, 29, 252], n_rows).astype(float),
        "attack_cat": cat})
    df["label"] = (df["attack_cat"] != "Normal").astype(int)
    return df
