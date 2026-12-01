"""Check that every relative markdown link and every inline `path` in the handoff documents points to something that exists.

Run from anywhere: python handoff/check_docs.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", ROOT / "ONBOARDING.md", ROOT / "PROJECT_PLAN.md", *sorted((ROOT / "handoff").glob("*.md")),
        *sorted((ROOT / "handoff" / "data").glob("*.md")), ROOT / "handoff" / "checkpoints" / "README.md"]
LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
CODE = re.compile(r"`([^`\n]+)`")
PATH_HINT = re.compile(r"^[\w./\-]+\.(py|md|yaml|yml|json|csv|txt|sha256|png|parquet)$|^[\w.-]+(/[\w.<>{}*-]+)+/?$")
# paths produced by running a command, git-ignored data, or deliberately generic
# files removed in Phase 2 (git tag pre-cic-switch) or planned: the docs name them on purpose
REMOVED = ("cross_dataset.py", "run_cross_dataset_study.py", "run_adaptation.py", "run_fpr_study.py", "run_leakage_checks.py", "run_label_scheme_comparison.py",
           "run_methods.py", "run_operating_point.py", "tune_logistic_regression.py",
           "preprocessor_58.json", "xai-ids-preprocessor/1", "vite/", "node_modules/", "phase4/_models")      # proposed in PICKLE_REVIEW.md, not committed until the owner decides
SKIP = (*REMOVED, "dataset/", "model/", "data/raw", "<", "{", "*", "results/experiments/repro", "repro/", "models_saved", "_predictions", "configs/my_model", ".venv",
        "results/.../", "results/0", "results/NUMBERS", "results/REFERENCE", "results/PROTOCOL", "results/TEMPLATE", "results/rating",
        "results/metrics/cross_model", "src/models/your_model", "results/_local_scratch")


INDEX = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
         if not {".git", ".venv", "node_modules", "__pycache__"} & set(p.relative_to(ROOT).parts)]


def exists(base: Path, rel: str) -> bool:
    """Relative to the document, relative to the repo root, or (for a bare file name or a partial path) the tail of a repo path."""
    rel = rel.rstrip("/").replace("\\", "/")
    if any((b / rel).exists() for b in (base.parent, ROOT)):
        return True
    return any(i == rel or i.endswith("/" + rel) for i in INDEX)


bad = []
for doc in DOCS:
    if not doc.exists():
        bad.append((doc.relative_to(ROOT), "document itself is missing", ""))
        continue
    if doc.name == "DISK_CLEANUP_INVENTORY.md":      # a snapshot of local-only files taken before the cleanup: paths in it may no longer exist
        continue
    text = doc.read_text(encoding="utf-8")
    for m in LINK.finditer(text):
        t = m.group(1)
        if t.startswith(("http://", "https://", "mailto:")):
            continue
        if not exists(doc, t):
            bad.append((doc.relative_to(ROOT), "link", t))
    for m in CODE.finditer(text):
        t = m.group(1).strip()
        if " " in t or not PATH_HINT.match(t) or any(s in t for s in SKIP) or t.startswith(("http", "-", ".")):
            continue
        if "/" not in t and not t.endswith((".py", ".md", ".yaml", ".json", ".sha256")):
            continue
        if not exists(doc, t):
            bad.append((doc.relative_to(ROOT), "path", t))
for d, kind, t in bad:
    print(f"MISSING {kind}: {t}   (in {d})")
print(f"{len(DOCS)} documents checked, {len(bad)} problems")
sys.exit(1 if bad else 0)
