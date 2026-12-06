"""Write one model's main plots into its own folder, results/plots/<model.type>/, like the ones of results/plots/xgboost.

    python pipelines/make_model_plots.py --model logistic_regression [--tiers 83 58 40 30 20] [--results-dir DIR]

Trains the model on every feature tier (default 83 / 58 / 40 / 30 / 20 features; closed set and open set; default config: 8 classes, Normal-5% threshold), then writes the confusion matrix
and ROC curve of each tier (`confusion_matrix_<T>f_slow_dos.png`, `roc_curve_<T>f_slow_dos.png`) and the tier summary figures. The tiers are the first N features of the study's shared
ranking (results/experiments/feature_reduction_v1/rankings/A_decorr_balanced.csv, 58 decorrelated features; 83 = the whole pool), so nothing is written into the frozen results/rankings.
Metrics go to results/metrics/<model.type>/, models to models_saved/<model.type>/. Hyperparameters come from `tier_study.model_params.<type>` (declared, not tuned).
`pipelines/run_model.py` runs this first, so the folder appears without a manual step.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from pipelines.run_all_experiments import choose_pool
from pipelines.train_pipeline import load_split_data, train_and_evaluate
from src.evaluation.plots import generate_all_plots, write_tier_plots
from src.utils.config_loader import get_label_scheme, get_plots_dir, load_config, load_feature_sets, model_folder, resolve_path

RANKING = "results/experiments/feature_reduction_v1/rankings/A_decorr_balanced.csv"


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
            predictions = {} if not open_set else None
            rows.append(train_and_evaluate(config, feature_sets, tier, open_set, splits, save_artifacts=True, predictions_out=predictions, features=features, write_confusion=not open_set))
            if predictions:
                write_tier_plots(predictions, plots_dir, len(pool), tier, scheme, merge_groups, config["data"]["normal_category"], config["model"]["type"])
    out = generate_all_plots(model_folder(config), resolve_path(config["paths"]["results_dir"]), scheme=scheme, experiment_df=pd.DataFrame(rows))
    print(f"Plots of {args.model}: {plots_dir} (summary figures: {out})")


if __name__ == "__main__":
    main()
