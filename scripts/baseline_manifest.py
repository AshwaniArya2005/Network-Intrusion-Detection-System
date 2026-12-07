"""SHA-256 manifest of the baseline results, to prove later experiments did not modify them.

    python scripts/baseline_manifest.py write  [--manifest PATH]   # hash every baseline file now
    python scripts/baseline_manifest.py verify [--manifest PATH]   # recompute and compare; exit 1 on any changed, missing or new file

Baseline = everything under results/ except results/experiments/ (the new experiments), results/confusion_matrices/ (the deployed-model figures), results/plots/<model.type>/ and results/metrics/<model.type>/ of every model except xgboost, logs, and the gitignored scratch folders.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
DEFAULT = RESULTS / "experiments" / "feature_reduction_v1" / "baseline_manifest.sha256"
SKIP_DIRS = {"experiments", "_local_scratch", "diagnostics", "confusion_matrices"}


def baseline_files() -> list[Path]:
    def is_baseline(p: Path) -> bool:
        parts = p.relative_to(RESULTS).parts
        other_model_plots = len(parts) > 2 and parts[0] in ("plots", "metrics") and parts[1] != "xgboost"     # results/plots/<model.type>/ and results/metrics/<model.type>/ of the other models are not baseline
        return p.is_file() and not (set(parts[:-1]) & SKIP_DIRS) and not other_model_plots and p.suffix != ".log"
    return sorted(p for p in RESULTS.rglob("*") if is_baseline(p))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def current() -> dict[str, str]:
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in baseline_files()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["write", "verify"])
    ap.add_argument("--manifest", type=Path, default=DEFAULT)
    a = ap.parse_args()
    now = current()
    if a.mode == "write":
        a.manifest.parent.mkdir(parents=True, exist_ok=True)
        a.manifest.write_text("".join(f"{h}  {name}\n" for name, h in now.items()))
        print(f"wrote {len(now)} hashes to {a.manifest}")
        return 0
    recorded = dict(reversed(line.split("  ", 1)) for line in a.manifest.read_text().splitlines() if line)
    changed = sorted(n for n in recorded if n in now and recorded[n] != now[n])
    missing = sorted(set(recorded) - set(now))
    new = sorted(set(now) - set(recorded))
    print(f"{len(recorded)} recorded files: {len(changed)} changed, {len(missing)} missing, {len(new)} new")
    for label, names in (("CHANGED", changed), ("MISSING", missing), ("NEW", new)):
        for n in names:
            print(f"  {label}: {n}")
    return 1 if (changed or missing or new) else 0


if __name__ == "__main__":
    sys.exit(main())
