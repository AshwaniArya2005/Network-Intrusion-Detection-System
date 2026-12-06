# Logistic Regression results and plots

Source run: results/experiments/feature_reduction_v1_logistic_regression. It contains 30 ranked LR fits across 5 seeds (42, 43, 44, 45, 46) and feature tiers 58, 40, 30, 25, 20, 15. It uses the fixed temporal split; test hash c9ccfaf422426e57.

The run uses open-set calibration all_known: a 5% quantile of max-class confidence on the configured validation calibration population. The threshold is fixed before test and held-out zero-day scoring.

## Metric definitions

- Accuracy: correct known-class predictions divided by all known test flows.
- Macro F1: unweighted mean of per-class F1 across known classes.
- Normal false-positive rate: true Normal flows predicted as any attack divided by all true Normal test flows.
- Attack detection rate: true attacks predicted as any attack divided by all true attack test flows.
- Macro ROC AUC: unweighted average of one-vs-rest ROC AUCs on known test flows.
- Macro average precision: unweighted average of one-vs-rest average precision scores on known test flows.
- Zero-day detection rate: held-out zero-day flows flagged Unknown divided by all held-out zero-day flows.
- Zero-day AUROC: ability of max-class confidence to rank known flows above held-out zero-day flows.
- False-Unknown alarm rate: known test flows flagged Unknown divided by all known test flows. This is separate from the Normal false-positive rate.

Tier curves show mean ± sample SD over seeds. The seed-specific ROC/PR and count confusion charts use seed 42. Mean confusion charts show row-normalized class percentages as mean ± sample SD; their y labels include test support. Confusion matrices are closed-set predictions over known classes. Zero-day routing is reported separately.

The single-panel ROC files match the XGBoost curve definition: thin one-vs-rest class curves and a bold attack-vs-Normal curve using score 1 - P(Normal). The class curves are thinned for display; AUC values come from the full test probabilities.

## Files

- feature_set_metrics.png: closed-set accuracy, macro F1, and Normal false-positive rate by tier.
- open_set_detection.png: zero-day detection, zero-day AUROC, and known-flow false-Unknown alarms.
- roc_curve_<tier>f_slow_dos.png: XGBoost-style ROC comparison for each tier.
- roc_pr_seed42_A_decorr_<tier>f.png: one-vs-rest ROC/precision-recall with average precision, plus argmax decision markers.
- confusion_seed42_A_decorr_<tier>f.png: seed-specific counts and row percentages with class test support.
- confusion_mean5seeds_A_decorr_<tier>f.png: mean row percentages ± SD across seeds.
- fit_metrics.csv: all per-fit metrics and recorded split hashes.
- metrics_by_tier.csv: flat per-tier means and sample SDs for each metric.
- RESULTS.md: detailed experiment report.
