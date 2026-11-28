"""Verify the corrected CIC-IDS2017 files against handoff/data/checksums.sha256 (works on any OS).

    python handoff/verify_data.py [--dir data/raw/cic2017_improved]

Exit code 0 = every listed file that is present matches; 1 = a mismatch or a missing CSV. The zip is optional (it can be deleted after extraction).
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="data/raw/cic2017_improved")
    args = ap.parse_args()
    folder = (ROOT / args.dir) if not Path(args.dir).is_absolute() else Path(args.dir)
    ok = True
    for line in (ROOT / "handoff/data/checksums.sha256").read_text().splitlines():
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        path = folder / name.strip()
        if not path.exists():
            optional = name.strip().endswith(".zip")
            print(f"{'skip (optional)' if optional else 'MISSING'}: {name.strip()}")
            ok &= optional
            continue
        good = sha256(path) == expected
        print(f"{'OK     ' if good else 'MISMATCH'}: {name.strip()}")
        ok &= good
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
