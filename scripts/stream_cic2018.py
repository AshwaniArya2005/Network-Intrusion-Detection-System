"""Small STREAMING TEST of the corrected CSE-CIC-IDS2018 (no full download, nothing stored except a small sample).

    python scripts/stream_cic2018.py --test [--rows 50000] [--deep-rows 400000] [--fetch-limit-mb 500]

Checks (each is reported in results/experiments/streaming_test_2018/report.json and STREAMING_TEST.md):
  server and archive   size, ETag, Last-Modified, range support; the 10 CSV entries with sizes and CRC-32 from the central directory
  streaming            the first rows of every day file are read through HTTP range requests (the archive is never stored); the total bytes fetched are capped
  parsing              columns, the 83 project features, dtypes, +-inf / NaN, timestamps (format, order, span)
  labels / Attempted   label vocabulary seen, `attempted_category` against the "- Attempted" suffix, harmonisation through src/label_harmonisation.py
  memory and disk      peak working set, free disk before and after, bytes per row of the compact output and the extrapolation to the whole archive
  integrity            ETag / sizes / CRC-32 of every entry recorded; a complete pass over an entry (the full run) verifies its CRC-32 through zipfile; SHA-256 of every output part
  resumability         (1) injected connection failures are retried at the same offset and give identical data; (2) an interrupted entry is restarted, the parts already written are verified
                       identical, and the final output equals an uninterrupted run (a deflate stream cannot be resumed mid-entry, so the unit of resumption is the entry)
The full run (all entries, every row) is deliberately NOT implemented here: it starts only after the owner has reviewed this test.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import psutil

from src.data_loader import CIC_IMPROVED_NON_FEATURES, _snake
from src.data_streaming import RangeFile
from src.label_harmonisation import attempted_label_consistent, harmonise_2018, taxonomy
from src.utils.config_loader import load_feature_sets, resolve_path

URL = "https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CSECICIDS2018_improved.zip"
OUT = "results/experiments/streaming_test_2018"
PART_ROWS = 25_000


def rss_gb() -> float:
    return psutil.Process().memory_info().peak_wset / 2**30 if hasattr(psutil.Process().memory_info(), "peak_wset") else psutil.Process().memory_info().rss / 2**30


def compact(df: pd.DataFrame, day: str) -> pd.DataFrame:
    """The compact record of a chunk: the 83 features as float32, the raw and the harmonised label, the timestamp, the Attempted category, the day."""
    df = df.copy()
    df.columns = [_snake(c) for c in df.columns]
    features = [c for c in df.columns if c not in CIC_IMPROVED_NON_FEATURES]
    x = df[features].apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan).astype("float32")
    cat = df["attempted_category"].astype("int8")
    x["label_raw"] = df["label"].astype(str).str.strip().astype("category")
    x["label"] = pd.Series([harmonise_2018(l, c) for l, c in zip(df["label"], cat)], index=df.index).astype("category")
    x["timestamp"] = pd.to_datetime(df["timestamp"])
    x["attempted_category"] = cat
    x["day"] = day
    return x


def stream_entry_parts(zf: zipfile.ZipFile, name: str, out_dir: Path, max_rows: int, crash_after_parts: int | None = None) -> list[dict]:
    """Write the first `max_rows` rows of one entry as complete parquet parts (PART_ROWS each) with a manifest. If parts already exist (a restarted run), the entry is re-read from its start and
    every existing part is VERIFIED identical to what the stream now yields before the run continues; `crash_after_parts` simulates a process crash for the resumability test."""
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    day = name.rsplit(".", 1)[0]
    written = 0
    with zf.open(name) as fh:
        for i, chunk in enumerate(pd.read_csv(fh, chunksize=PART_ROWS, nrows=max_rows, low_memory=False)):
            part = compact(chunk, day)
            digest = hashlib.sha256(pd.util.hash_pandas_object(part.drop(columns=["day"]), index=False).to_numpy().tobytes()).hexdigest()
            if i < len(manifest):
                if manifest[i]["content_hash"] != digest:
                    raise RuntimeError(f"{name} part {i} differs from the part written by the interrupted run: the output is not trustworthy")
                continue
            path = out_dir / f"part-{i:05d}.parquet"
            part.to_parquet(path, compression="zstd", index=False)
            manifest.append({"part": path.name, "rows": len(part), "content_hash": digest, "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size})
            manifest_path.write_text(json.dumps(manifest, indent=1))
            written += 1
            if crash_after_parts is not None and written >= crash_after_parts:
                raise KeyboardInterrupt("simulated crash")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--test", action="store_true", required=True, help="the only mode: the small streaming test")
    ap.add_argument("--rows", type=int, default=50_000, help="rows read from the start of every day file")
    ap.add_argument("--deep-rows", type=int, default=400_000, help="rows read from the first day file, to see attack labels")
    ap.add_argument("--fetch-limit-mb", type=int, default=500)
    ap.add_argument("--block-mb", type=float, default=4.0, help="range request size; a smaller block over-fetches less when only the start of an entry is read")
    args = ap.parse_args()
    out = resolve_path(OUT)
    out.mkdir(parents=True, exist_ok=True)
    scratch = out / "_sample"
    if scratch.exists():
        shutil.rmtree(scratch)
    free_before = shutil.disk_usage(out).free
    report: dict = {"url": URL, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "free_disk_before_gb": round(free_before / 2**30, 2)}
    features_expected = set(load_feature_sets()["feature_pool"])

    block = int(args.block_mb * 2**20)
    f = RangeFile(URL, block=block, fetch_limit=args.fetch_limit_mb * 2**20)
    report["server"] = {"content_length": f.size, "etag": f.etag, "last_modified": f.last_modified}
    t_speed = time.time()
    f.seek(0)
    f.read(min(block, 1 << 20))                                                      # one block, to measure the throughput the full run would see
    report["server"]["measured_throughput_kb_s"] = round(min(block, 1 << 20) / 1024 / max(time.time() - t_speed, 1e-6), 1)
    f.seek(0)
    zf = zipfile.ZipFile(f)
    entries = [i for i in zf.infolist() if i.filename.lower().endswith(".csv")]
    report["archive"] = {"entries": [{"name": i.filename, "compressed": i.compress_size, "uncompressed": i.file_size, "crc32": f"{i.CRC:08x}", "method": i.compress_type} for i in entries],
                         "n_csv": len(entries), "sum_compressed": sum(i.compress_size for i in entries), "sum_uncompressed": sum(i.file_size for i in entries)}
    report["bytes_fetched_after_central_directory"] = f.stats.bytes_fetched

    per_entry, labels_seen, t0 = [], {}, time.time()
    for k, info in enumerate(entries):
        nrows = args.deep_rows if k == 0 else args.rows
        before = f.stats.bytes_fetched
        with zf.open(info.filename) as fh:
            df = pd.read_csv(fh, nrows=nrows, low_memory=False)
        snake = [_snake(c) for c in df.columns]
        feats = [c for c in snake if c not in CIC_IMPROVED_NON_FEATURES]
        extras = [c for c in snake if c in CIC_IMPROVED_NON_FEATURES]
        df.columns = snake
        ts = pd.to_datetime(df["timestamp"])
        lab = df["label"].astype(str).str.strip()
        cat = df["attempted_category"].astype(int)
        for lbl, n in lab.value_counts().items():
            labels_seen[lbl] = labels_seen.get(lbl, 0) + int(n)
        harmonised = pd.Series([harmonise_2018(l, c) for l, c in zip(lab, cat)])
        numeric = df[feats].apply(pd.to_numeric, errors="coerce")
        per_entry.append({"entry": info.filename, "rows_read": len(df), "columns": len(snake), "features_found": len(feats), "all_83_features_present": set(feats) == features_expected,
                          "missing_features": sorted(features_expected - set(feats)), "extra_columns": sorted(extras), "non_numeric_cells": int(numeric.isna().sum().sum() - df[feats].isna().sum().sum()),
                          "inf_cells": int(np.isinf(numeric.to_numpy(dtype=float)).sum()), "nan_cells": int(numeric.isna().sum().sum()),
                          "timestamp_example": str(df["timestamp"].iloc[0]), "timestamp_first": str(ts.min()), "timestamp_last": str(ts.max()), "timestamps_non_decreasing": bool(ts.is_monotonic_increasing),
                          "timestamps_tz_aware": bool(ts.dt.tz is not None), "labels_seen": {k2: int(v) for k2, v in lab.value_counts().items()}, "attempted_categories_seen": {int(k2): int(v) for k2, v in cat.value_counts().items()},
                          "attempted_label_suffix_consistent": bool(all(attempted_label_consistent(l, c) for l, c in zip(lab, cat))), "harmonised_labels": {k2: int(v) for k2, v in harmonised.value_counts().items()},
                          "compressed_bytes_fetched": f.stats.bytes_fetched - before, "peak_working_set_gb": round(rss_gb(), 2)})
    report["entries_checked"] = per_entry
    report["stream_seconds"] = round(time.time() - t0, 1)
    report["labels_seen_total"] = labels_seen
    report["attack_labels_seen"] = sorted(l for l in labels_seen if l.strip().lower() != "benign")

    # compact output + extrapolation
    parts = []
    for info in entries[:1]:
        manifest = stream_entry_parts(zf, info.filename, scratch / "uninterrupted", max_rows=4 * PART_ROWS)
        parts += manifest
    rows = sum(p["rows"] for p in parts)
    bytes_out = sum(p["bytes"] for p in parts)
    with zf.open(entries[0].filename) as fh:
        head = fh.read(8 * 2**20)
    csv_row_bytes = len(head) / max(1, head.count(b"\n"))
    est_rows = report["archive"]["sum_uncompressed"] / csv_row_bytes
    report["compact_output"] = {"format": "parquet (zstd), 83 float32 features + raw label + harmonised label + timestamp + attempted_category + day", "rows_in_sample": rows, "bytes_in_sample": bytes_out,
                                "bytes_per_row": round(bytes_out / rows, 1), "csv_bytes_per_row_measured": round(csv_row_bytes, 1), "estimated_total_rows": int(est_rows),
                                "estimated_total_compact_gb": round(est_rows * bytes_out / rows / 2**30, 2), "estimated_total_download_gb": round(report["archive"]["sum_compressed"] / 2**30, 2)}

    # resumability (1): injected connection failures are retried at the same offset
    real_urlopen = __import__("urllib.request", fromlist=["urlopen"]).urlopen
    calls = {"n": 0}

    def flaky(req, *a, **kw):
        if getattr(req, "get_method", lambda: "GET")() == "GET" and req.headers.get("Range"):
            calls["n"] += 1
            if calls["n"] % 3 == 0:
                raise ConnectionResetError("injected connection reset")
        return real_urlopen(req, *a, **kw)
    f2 = RangeFile(URL, block=block, fetch_limit=args.fetch_limit_mb * 2**20, backoff=0.05)
    with mock.patch("src.data_streaming.urllib.request.urlopen", flaky), zipfile.ZipFile(f2) as zf2, zf2.open(entries[1].filename) as fh:
        flaky_df = pd.read_csv(fh, nrows=5000, low_memory=False)
    with zf.open(entries[1].filename) as fh:
        clean_df = pd.read_csv(fh, nrows=5000, low_memory=False)
    report["resume_connection"] = {"injected_failures_retried": f2.stats.retries, "identical_data": bool(flaky_df.equals(clean_df)), "rows": len(clean_df)}

    # resumability (2): an interrupted entry is restarted; existing parts are verified; the final output equals the uninterrupted one
    crashed = scratch / "interrupted"
    try:
        stream_entry_parts(zf, entries[0].filename, crashed, max_rows=4 * PART_ROWS, crash_after_parts=2)
    except KeyboardInterrupt:
        pass
    parts_before = len(json.loads((crashed / "manifest.json").read_text()))
    resumed = stream_entry_parts(zf, entries[0].filename, crashed, max_rows=4 * PART_ROWS)
    report["resume_entry"] = {"parts_written_before_the_crash": parts_before, "parts_after_resume": len(resumed),
                              "output_equals_uninterrupted_run": [p["content_hash"] for p in resumed] == [p["content_hash"] for p in parts]}

    report["taxonomy_2017_to_2018"] = taxonomy()
    report["bytes_fetched_total"] = f.stats.bytes_fetched + f2.stats.bytes_fetched
    report["peak_working_set_gb"] = round(rss_gb(), 2)
    report["free_disk_after_gb"] = round(shutil.disk_usage(out).free / 2**30, 2)
    report["sample_output_files"] = [{"part": p["part"], "rows": p["rows"], "bytes": p["bytes"], "file_sha256": p["file_sha256"]} for p in parts]
    (out / "report.json").write_text(json.dumps(report, indent=1, default=str))
    print(json.dumps({k: v for k, v in report.items() if k not in ("entries_checked", "archive", "sample_output_files")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
