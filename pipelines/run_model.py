"""Run ONE model through the shared, comparable study with one command (the teammate workflow for Random Forest, Logistic Regression, an MLP ...).

    python pipelines/run_model.py --model random_forest [--seeds 42 43 44 45 46] [--parts ranked baselines] [--out-dir DIR] [--smoke] [--no-plots]

First it writes the model's own plot folder, results/plots/<model.type>/ (tier confusion matrices and ROC curves, `pipelines/make_model_plots.py`), unless --no-plots or --smoke. It checks that the data, the shared feature rankings and the model are in place, then runs `pipelines/run_feature_reduction_study.py --step run --model <type>`:
the same temporal split, seeds, feature tiers, open-set threshold rule and per-fit integrity checks as the XGBoost reference, so the results are comparable
(pair seeds; handoff/EXPERIMENTS.md section 1). Output: <feature_reduction.out_dir>_<model>, i.e. results/experiments/feature_reduction_v1_<model>/ (fits.csv, shap_importance.csv, ...), never the
XGBoost pilot's folder (a --smoke run writes into its _smoke subfolder, which is git-ignored). Hyperparameters come from `tier_study.model_params.<type>` in configs/config.yaml (or a config copy via $XAI_IDS_CONFIG), declared, not tuned.

Default parts: `ranked` (the proposed feature selection at every tier: 6 fits per seed). Add `baselines` for the random / worst-N references and `dstport`, `original`
for the other arms. Then build tables with `python scripts/feature_reduction_report.py --out-dir <out>` (written for the full pilot design; with fewer parts
some tables are empty).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.models.model_factory import create_model
from src.utils.config_loader import PROJECT_ROOT, load_config, resolve_path


def preflight(config: dict, model_type: str) -> list[str]:
    """Stop with a clear message when the run cannot work; returns the notes to print."""
    declared = (config["tier_study"].get("model_params") or {})
    if model_type == "xgboost":
        params = dict(config["model"]["params"])
    elif model_type in declared:
        params = dict(declared[model_type])
    else:
        raise SystemExit(f"No parameters declared for {model_type!r}: add tier_study.model_params.{model_type} to configs/config.yaml (or a copy via XAI_IDS_CONFIG).")
    try:
        create_model(model_type, params)
    except Exception as exc:                                                    # unknown type, or parameters the model does not accept
        raise SystemExit(f"model {model_type!r} with {params} cannot be built: {exc}\nRegister it in src/models/model_factory.py (see handoff/ARCHITECTURE.md section 7).") from exc
    raw = resolve_path(config["paths"]["cic_improved_dir"])
    missing = [f"{d}.csv" for d in ("monday", "tuesday", "wednesday", "thursday", "friday") if not (raw / f"{d}.csv").exists()]
    if missing:
        raise SystemExit(f"Missing data files {missing} in {raw}. Run `python scripts/download_datasets.py` (see handoff/data/DATASETS.md).")
    rankings = resolve_path(config["feature_reduction"]["out_dir"]) / "rankings" / "A_decorr_balanced.csv"
    if not rankings.exists():
        raise SystemExit(f"Shared feature ranking {rankings} not found: it is committed with the repository (git checkout -- results/experiments) "
                         "or can be regenerated with `python pipelines/run_feature_reduction_study.py --step rank`.")
    return [f"model {model_type}: {params}", f"data: {raw}", f"ranking: {rankings}"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="a model.type registered in src/models/model_factory.py")
    parser.add_argument("--seeds", nargs="*", type=int, help="default: feature_reduction.pilot_seeds (42-46)")
    parser.add_argument("--parts", nargs="*", default=["ranked"], help="default: ranked (see pipelines/run_feature_reduction_study.py --help)")
    parser.add_argument("--out-dir", help="default: results/experiments/feature_reduction_v1_<model>")
    parser.add_argument("--smoke", action="store_true", help="a few fits (seed 42, tier 15 only) into <out-dir>/_smoke to check the machinery")
    parser.add_argument("--no-plots", action="store_true", help="skip the model's main plots (results/plots/<model.type>/); a --smoke run skips them too")
    args = parser.parse_args()

    config = load_config()
    for note in preflight(config, args.model):
        print(note)
    if not (args.no_plots or args.smoke):                                           # the model's own plot folder, automatically (pipelines/make_model_plots.py)
        print(f"plots: results/plots/{args.model}/")
        plots = subprocess.run([sys.executable, "pipelines/make_model_plots.py", "--model", args.model], cwd=PROJECT_ROOT)
        if plots.returncode:
            raise SystemExit(f"the plots failed (exit {plots.returncode})")
    cmd = [sys.executable, "pipelines/run_feature_reduction_study.py", "--step", "run", "--model", args.model, "--parts", *args.parts]
    if args.seeds:
        cmd += ["--seeds", *map(str, args.seeds)]
    if args.out_dir:
        cmd += ["--out-dir", args.out_dir]
    if args.smoke:
        cmd.append("--smoke")
    print("run:", " ".join(cmd[1:]))
    done = subprocess.run(cmd, cwd=PROJECT_ROOT)
    if done.returncode:
        raise SystemExit(f"the study failed (exit {done.returncode})")
    out = args.out_dir or f"{config['feature_reduction']['out_dir'].rstrip('/')}_{args.model}"
    out = f"{out}/_smoke" if args.smoke else out
    print(f"\nDone. Results: {out}/fits.csv. Compare with the XGBoost pilot by pairing seeds (handoff/EXPERIMENTS.md section 1).")


if __name__ == "__main__":
    main()
