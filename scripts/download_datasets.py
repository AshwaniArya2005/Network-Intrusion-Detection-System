"""Fetch the corrected CIC-IDS2017 (Liu et al., CNS 2022) and verify it against handoff/data/checksums.sha256.

    python scripts/download_datasets.py            # download (328 MB), extract to data/raw/cic2017_improved/, verify
    python scripts/download_datasets.py --verify   # only verify what is already there
    python scripts/download_datasets.py --keep-zip # do not delete the zip after extraction

Source and licence terms: handoff/data/DATASETS.md. The data is never committed (data/raw is git-ignored). The CSE-CIC-IDS2018 data of the cross-dataset
study is NOT downloaded here: it is streamed by its own pipeline (handoff/HANDOFF.md, Phase 5).
"""
import argparse
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CICIDS2017_improved.zip"
TARGET = ROOT / "data" / "raw" / "cic2017_improved"
ZIP_NAME = "CICIDS2017_improved.zip"


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url) as resp, open(dest, "wb") as out:
        total, done = int(resp.headers.get("Content-Length", 0)), 0
        while block := resp.read(1 << 20):
            out.write(block)
            done += len(block)
            if total:
                print(f"\r{done / 1e6:7.1f} / {total / 1e6:.1f} MB", end="", flush=True)
    print()


def verify() -> int:
    return subprocess.run([sys.executable, str(ROOT / "handoff" / "verify_data.py"), "--dir", str(TARGET)]).returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verify", action="store_true", help="only check the files that are already present")
    ap.add_argument("--keep-zip", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return verify()
    needed = [TARGET / f"{d}.csv" for d in ("monday", "tuesday", "wednesday", "thursday", "friday")]
    if all(p.exists() for p in needed):
        print("All five day files are already present; verifying.")
        return verify()
    zip_path = TARGET / ZIP_NAME
    if not zip_path.exists():
        print(f"Downloading {URL}")
        download(URL, zip_path)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(TARGET)
    code = verify()
    if code == 0 and not args.keep_zip:
        zip_path.unlink()
    return code


if __name__ == "__main__":
    sys.exit(main())
