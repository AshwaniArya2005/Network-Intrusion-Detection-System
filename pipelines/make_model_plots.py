"""Write one model's main plots into its own folder, results/plots/<model.type>/, like the ones of results/plots/xgboost.

    python pipelines/make_model_plots.py --model logistic_regression [--tiers 83 58 40 30 20] [--results-dir DIR]

Trains the model on every feature tier (default 83 / 58 / 40 / 30 / 20 features; closed set and open set; default config: 8 classes, Normal-5% threshold), then writes the confusion matrix
and ROC curve of each tier (`confusion_matrix_<T>f_slow_dos.png`, `roc_curve_<T>f_slow_dos.png`) and the tier summary figures. For the 58-feature tier (the deployed model) it also writes the closed-set and
open-set (deployed, with the Unknown column and the zero-day families) confusion matrices to results/confusion_matrices/<variant>/<model.type>/{closed_set,open_set}.png. The tiers are the first N features of the study's shared
ranking (results/experiments/feature_reduction_v1/rankings/A_decorr_balanced.csv, 58 decorrelated features; 83 = the whole pool), so nothing is written into the frozen results/rankings.
Metrics go to results/metrics/<model.type>/, models to models_saved/<model.type>/. Hyperparameters come from `tier_study.model_params.<type>` (declared, not tuned).
`pipelines/run_model.py` runs this first, so the folder appears without a manual step.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from pipelines.run_all_experiments import choose_pool
from pipelines.train_pipeline import load_split_data, train_and_evaluate
from src.evaluation.metrics import open_set_confusion_tables
from src.evaluation.plots import generate_all_plots, plot_confusion_matrix, plot_open_set_confusion, write_tier_plots
from src.utils.config_loader import get_label_scheme, get_plots_dir, load_config, load_feature_sets, model_folder, resolve_path, scheme_tag

RANKING = "results/experiments/feature_reduction_v1/rankings/A_decorr_balanced.csv"
DEPLOYED_TIER = "58"                                                                    # the deployed model: 58 decorrelated features


def write_confusion_pair(pred: dict, splits, config: dict) -> Path:
    """results/confusion_matrices/<variant>/<model.type>/{closed_set,open_set}.png of one trained model (the open-set run: its own frozen Normal-validation threshold, known test flows on top, zero-day families below)."""
    classes, threshold = [str(c) for c in pred["preprocessor"].target_encoder.classes_], float(pred["open_set_threshold"])
    proba, family = pred["y_proba"], config["data"]["fine_grained_target_column"]
    zero_proba = pred["model"].predict_proba(pred["preprocessor"].transform_features(splits.unknown))
    zero_family = splits.unknown[family].to_numpy()
    known, _ = open_set_confusion_tables(np.array(classes)[pred["y_test"]], proba, classes, threshold)
    zero, _ = open_set_confusion_tables(zero_family, zero_proba, classes, threshold, row_names=sorted(set(zero_family)))
    dest = resolve_path(config["paths"]["results_dir"]) / "confusion_matrices" / (scheme_tag(config).lstrip("_") or "current") / config["model"]["type"]
    dest.mkdir(parents=True, exist_ok=True)
    who = f"{config['model']['type']}, {DEPLOYED_TIER} features"
    plot_open_set_confusion(known, zero, dest / "open_set.png", f"Deployed (open-set) confusion matrix, {who}, threshold {threshold:.6f}. Known: {int(known.to_numpy().sum()):,} test flows. Zero-day: {int(zero.to_numpy().sum())} flows")
    plot_confusion_matrix(pred["y_test"], proba.argmax(1), classes, dest / "closed_set.png", f"Closed-set confusion matrix (no Unknown), {who}. Known: {len(pred['y_test']):,} test flows")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="a model.type registered in src/models/model_factory.py")
    parser.add_argument("--tiers", nargs="*", default=["83", "58", "40", "30", "20"], help="feature tiers; 83 = the whole pool, others = first N of the shared ranking")
    parser.add_argument("--results-dir", help="default: the config's results dir (use a scratch folder to test)")
    args = parser.parse_args()

    config, feature_sets = load_config(), load_feature_sets()
    if args.model != config["model"]["type"]:
        declared = (config["tier_study"].get("model_params") or {})
        if args.model not in declared:
            raise SystemExit(f"No parameters declared for {args.model!r}: add tier_study.model_params.{args.model} to the config.")
        config["model"] = {**config["model"], "type": args.model, "params": dict(declared[args.model])}
    if args.results_dir:
        config["paths"]["results_dir"] = args.results_dir

    splits = load_split_data(config)
    config, feature_sets = choose_pool(config, feature_sets, splits.train.columns)
    pool, ranked = list(feature_sets["feature_pool"]), pd.read_csv(resolve_path(RANKING))["feature"].tolist()
    scheme, merge_groups, _ = get_label_scheme(config)
    plots_dir, rows = get_plots_dir(config), []
    for tier in args.tiers:
        features = pool if int(tier) >= len(pool) else ranked[:int(tier)]
        for open_set in (False, True):                                                  # the closed-set run also provides the predictions of the plots
            predictions = {}
            rows.append(train_and_evaluate(config, feature_sets, tier, open_set, splits, save_artifacts=True, predictions_out=predictions, features=features, write_confusion=not open_set))
            if not open_set:
                write_tier_plots(predictions, plots_dir, len(pool), tier, scheme, merge_groups, config["data"]["normal_category"], config["model"]["type"])
            elif tier == DEPLOYED_TIER:
                print(f"Confusion pair (closed / open set): {write_confusion_pair(predictions, splits, config)}")
    out = generate_all_plots(model_folder(config), resolve_path(config["paths"]["results_dir"]), scheme=scheme, experiment_df=pd.DataFrame(rows))
    print(f"Plots of {args.model}: {plots_dir} (summary figures: {out})")


if __name__ == "__main__":
    main()
