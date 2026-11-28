"""Pickle security review of the reference checkpoint's preprocessor (see handoff/PICKLE_REVIEW.md). Changes NOTHING in the committed checkpoint.

    python scripts/pickle_review.py            # disassemble the pickle (no unpickling), check the SHA-256, compare pickle vs JSON on the sample flows
    python scripts/pickle_review.py --full     # also on the whole temporal test split and the zero-day flows (needs the dataset; ~2 min)

Writes results/experiments/reference_checkpoint/pickle_review.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickletools
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import joblib
import numpy as np
import pandas as pd

from src.preprocessing import Preprocessor
from src.utils.config_loader import resolve_path

ALLOWED_ROOTS = {"numpy", "sklearn", "joblib", "src", "builtins", "collections", "dtype", "ndarray"}
PKL = Path("handoff/checkpoints/reference/preprocessor_58.pkl")
RECORD = Path("handoff/checkpoints/reference_model.json")


def referenced_globals(data: bytes) -> list[str]:
    """module.name of every global the pickle imports, read from its opcodes WITHOUT executing anything. Strings that were memoised earlier and fetched again (BINGET) are followed."""
    names, strings, memo, last, n_memo = set(), [], {}, None, 0
    for op, arg, _ in pickletools.genops(data):
        if op.name in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE"):
            strings.append(arg)
            last = arg
        elif op.name == "MEMOIZE":
            memo[n_memo] = last
            n_memo += 1
        elif op.name in ("BINPUT", "LONG_BINPUT"):
            memo[arg] = last
        elif op.name in ("BINGET", "LONG_BINGET"):
            last = memo.get(arg)
            if isinstance(last, str):
                strings.append(last)
        elif op.name in ("GLOBAL", "INST"):
            names.add(str(arg).replace(" ", "."))
        elif op.name == "STACK_GLOBAL":
            names.add(".".join(strings[-2:]))
        else:
            last = None
    return sorted(names)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    data = PKL.read_bytes()
    recorded = json.loads(RECORD.read_text())["artifacts"]["preprocessor"]["sha256"]
    actual = hashlib.sha256(data).hexdigest()
    dotted = sorted({m.decode() for m in re.findall(rb"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+", data)})
    dotted = [n for n in dotted if all(len(part) >= 3 for part in n.split("."))]         # drops binary noise such as "h.h"
    report = {"file": str(PKL), "bytes": len(data), "sha256_matches_record": actual == recorded, "pickle_protocol": data[1],
              "globals_referenced_first_segment": referenced_globals(data),        # joblib stores raw array bytes between pickle segments, so an opcode walk only sees the first segment
              "dotted_names_anywhere_in_the_file": dotted,                         # byte-level scan of the whole file (heuristic)
              "dotted_names_outside_allowlist": [n for n in dotted if n.split(".")[0] not in ALLOWED_ROOTS]}
    if actual != recorded:
        print(json.dumps(report, indent=1))
        print("SHA-256 differs from the record: NOT unpickling.")
        return 2
    pre = joblib.load(PKL)                                  # the committed file, its SHA-256 matches the record
    record = json.loads(RECORD.read_text())["artifacts"]
    json_path = PKL.with_suffix(".json")
    report["committed_json_sha256_matches_record"] = ("preprocessor_json" in record and json_path.exists() and hashlib.sha256(json_path.read_bytes()).hexdigest() == record["preprocessor_json"]["sha256"])
    if not report["committed_json_sha256_matches_record"]:
        print(json.dumps(report, indent=1))
        print("the committed preprocessor_58.json is missing or does not match the record: run scripts/make_reference_checkpoint.py --add-json")
        return 2
    text = json_path.read_text(encoding="utf-8")
    back = Preprocessor.load_json(json_path)                # compared against the COMMITTED JSON, not a fresh conversion
    report["json_bytes"] = json_path.stat().st_size
    report["json_contains_only"] = sorted(json.loads(text))
    frames = {"sample_flows": pd.read_csv("data/samples/sample_flows.csv")}
    if args.full:
        from pipelines.run_feature_reduction_study import seed_data
        from src.utils.config_loader import load_config, load_feature_sets
        _, _, splits = seed_data(load_config(), load_feature_sets(), 42)
        frames.update(test_split=splits.test, zero_day=splits.unknown, train_split=splits.train)
    checks = {}
    for name, frame in frames.items():
        a, b = pre.transform_features(frame), back.transform_features(frame)
        checks[name] = {"rows": int(len(frame)), "identical": bool(np.array_equal(a, b, equal_nan=True)), "max_abs_difference": float(np.nanmax(np.abs(a - b))) if len(a) else 0.0}
    report["transform_pickle_vs_json"] = checks
    report["target_classes_identical"] = bool(np.array_equal(pre.target_encoder.classes_, back.target_encoder.classes_))
    out = resolve_path("results/experiments/reference_checkpoint/pickle_review.json")
    out.write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return 0 if all(c["identical"] for c in checks.values()) and report["target_classes_identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
