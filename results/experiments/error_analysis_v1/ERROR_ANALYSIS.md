# Error analysis: Normal -> Portscan, Slowhttptest -> Normal, Slowloris <-> Slowhttptest

Scope: the three classification problems of the baseline (frozen pilot, arm A with 58 features; tag `baseline-tiers-83f` + commit `63e908f`), investigated on the corrected CIC-IDS2017 with the temporal test split.
Nothing of the baseline or of any test label was modified. Everything here is under `results/experiments/error_analysis_v1/`. Mean ± std over seeds 42-46, paired by seed.

## 1. Summary (read this first)
1. **The ROC/AUC figures are correct** (29 of 29 independent checks pass, `roc_auc_verification/`). A class like Slowhttptest has ROC-AUC 0.9996 and recall 0.50 at the same time because it has 418 flows against 440,162 negatives: its AUC against Normal alone is 1.0000 and against Slowloris alone 0.847 (the real difficulty). Use precision-recall curves and per-class precision/recall for these classes.
2. **Normal -> Portscan (0.56% of Normal flows) is partly a label-policy artifact.** 43% of the pilot's false positives are flows the dataset authors flag as "Attempted" attacks (Botnet failed connections to a closed port; the pipeline relabels them Normal, as the authors advise when in doubt). On the remaining clean Normal flows the rate is 0.32%, and it varies strongly with the seed (0.01% to 0.54%).
3. **Slowhttptest -> Normal is low-confidence and data-limited; Slowloris -> Slowhttptest is structural** (207 flows are wrong in all 5 seeds, 1.6 expected by chance). Both come from the last minutes of each attack, a phase that does not exist in the training period (median distance to the nearest training flow 3.7-5.3 standardised units, against 0.3-0.4 for correctly classified flows).
4. **No fix is validated end to end.** Of 12 candidates, the pre-registered rule selected one per track on validation (drift-stable features, a Portscan probability threshold) and their combination. Gains inside the validation protocol were large, but compared like for like with the frozen pilot only one is clearly significant: **Slowloris precision 0.901 -> 0.967** (5 of 5 seeds), with small costs elsewhere (section 5). The Portscan threshold rule did not transfer. The baseline is kept.
5. **The temporal validation part cannot show these errors** (Slowhttptest -> Normal and Slowloris -> Slowhttptest are exactly 0 there, against 24% on test): validation-based tuning of fixes is limited by the data, not by the method.

## 2. Reproduce
```
python pipelines/run_error_analysis.py --step fit           # refit the baseline models (10 fits, ~10 min); must reproduce the pilot exactly
python scripts/verify_roc_auc.py                            # AUC / ROC verification
python scripts/error_analysis_report.py                     # diagnosis tables and figures
python pipelines/run_error_fix_experiments.py --step check  # the training path used for the candidates must reproduce the baseline probabilities (max gap 0.0)
python pipelines/run_error_fix_experiments.py --step run    # 12 candidates x 5 seeds (~40 min)
python pipelines/run_error_fix_experiments.py --step run --candidates stable_plus_rule_portscan
python pipelines/run_error_fix_experiments.py --step final       # like-for-like: drift-stable features trained exactly like the pilot
python pipelines/run_error_fix_experiments.py --step final-rule  # same, plus the transferred Portscan threshold
python scripts/error_fix_report.py                          # fixes/RESULTS_FIXES.md and figures
```

## 3. Diagnosis (`diagnosis/`, A58 unless stated)
| error | flows_wrong_per_seed | class_flows | rate | rate_std |
|---|---|---|---|---|
| E1 Normal->Portscan | 1930 | 344301 | 0.005604 | 0.00198 |
| E2 Slowhttptest->Normal | 64.8 | 418 | 0.155 | 0.1613 |
| E3a Slowloris->Slowhttptest | 260.4 | 927 | 0.2809 | 0.03161 |
| E3b Slowhttptest->Slowloris | 64 | 418 | 0.1531 | 0.08834 |
| slow-DoS merged: called neither slow class | 104.6 | 1345 | 0.07777 | 0.04509 |

Persistence across the 5 seeds (the same flows wrong every time?):

| error | flows_wrong_in_at_least_1_seed | flows_wrong_in_all_seeds | expected_wrong_in_all_seeds_if_independent | mean_pairwise_jaccard_between_seeds |
|---|---|---|---|---|
| E1 Normal->Portscan | 2955 | 520 | 1.46e-06 | 0.54 |
| E2 Slowhttptest->Normal | 153 | 8 | 0.00228 | 0.299 |
| E3a Slowloris->Slowhttptest | 276 | 207 | 1.58 | 0.898 |
| E3b Slowhttptest->Slowloris | 131 | 46 | 0.0216 | 0.721 |

- **E1 Normal -> Portscan.** The error flows are tiny-packet probes that look like Portscan on every size feature (AUC 0.50 against correct Portscan); only `dst_port` separates them from real scans (AUC 0.87). They are far from every training flow (median nearest-neighbour distance 2.6, against 0.02 for correct Normal), and 80% of their nearest training neighbours are Portscan flows. 1,027 of the 2,955 flows that are wrong in at least one seed are Botnet-Attempted and 24 Infiltration-Attempted; 95% of the 520 flows wrong in all seeds are Attempted. The rest (clean Normal) are boundary cases that flip with the seed. A third of the error flows go to destination port 8080.
- **E2 Slowhttptest -> Normal.** The model gives these flows only 0.55-0.85 probability of Normal (median 0.69; correct Normal flows have 1.00) and the true class 0.13-0.44. They come from one source IP, all on port 80, and cluster in the last ~75 s of the class's test window. The features that separate them from correct Slowhttptest are `down_up_ratio` (rank 23 in the feature ranking), `bwd_iat_min` (27) and `subflow_fwd_bytes` (21): outside the 20-feature tier, which explains why 20 features lose much more Slowhttptest recall (37% missed against 15%). Only 8 of 153 error flows repeat in all seeds.
- **E3a Slowloris -> Slowhttptest.** Confident (median probability 0.988), not separable by probability (AUC 0.60 against correct Slowhttptest), and persistent. The flows come from the last minutes of the Slowloris window; their nearest training flows are mostly Normal (54%), not Slowhttptest. The best discriminating feature (`packet_length_std`) separates the two classes perfectly in the training data but drifts between the early and late part of each class (KS 0.31 and 0.35).
- **E3b Slowhttptest -> Slowloris** is smaller (15%), separable by probability (AUC 0.96), and its nearest training flows are mostly Slowhttptest (66% majority): a model error, unlike E3a.
- **Imbalance.** Slowhttptest has 635 training flows (0.2%), 1.9% of the total training weight at class_weight_power 0.5 (Normal, Hulk, Portscan and DDoS carry 20-21% each). Merging the two slow classes, 92% of their flows are called one of the two.
- **Metadata.** The error flows of E2/E3 come from a single attacker IP; E1's 16 source IPs are the same kind of hosts as the correctly classified Normal flows (8.5% vs 8.1% are IPs that also launched the Portscan attack).

## 4. Fix experiments (`fixes/`)
Protocol (`PREREGISTRATION.md`, committed before any candidate ran): candidates are trained on the first 80% (by time) of each class of the TRAINING period and selected on the last 19% (temporal validation); test results are reported afterwards. The training path was first required to reproduce the baseline probabilities exactly (the first attempt failed because I changed the row order, which matters for XGBoost's row subsampling; fixed and re-checked, max gap 0.0).

Does the temporal validation part show the errors? Baseline on validation vs on test:

| metric | temporal_validation_mean | temporal_validation_std | test_mean | test_std |
|---|---|---|---|---|
| slow_f1_mean | 0.7900 | 0.2038 | 0.6293 | 0.0533 |
| recall_DoS Slowhttptest | 0.5747 | 0.4046 | 0.5086 | 0.1311 |
| precision_DoS Slowhttptest | 0.9744 | 0.0285 | 0.4671 | 0.0737 |
| recall_DoS Slowloris | 1.0000 | 0.0000 | 0.6947 | 0.0000 |
| precision_DoS Slowloris | 0.8609 | 0.1295 | 0.8733 | 0.0473 |
| normal_to_portscan | 0.0004 | 0.0002 | 0.0057 | 0.0009 |
| normal_fpr | 0.0004 | 0.0002 | 0.0058 | 0.0009 |
| sh_to_normal | 0.0000 | 0.0000 | 0.2440 | 0.1321 |
| sl_to_sh | 0.0000 | 0.0000 | 0.2462 | 0.0281 |

Pre-registered qualification (validation metrics; the zero-day guard looks at the held-out zero-day flows and is reject-only):

| candidate | val_slow_f1_change | val_slow_f1_seeds_higher | val_normal_fpr_change | val_normal_to_portscan_relative_reduction | val_normal_to_portscan_seeds_lower | val_portscan_recall_change | test_zero_day_detection_change | qualifies_track_S | qualifies_track_P |
|---|---|---|---|---|---|---|---|---|---|
| attempted_drop | 0.0416 | 2 | 0.0014 | -3.9871 | 1 | 0.0007 | 0.0014 | False | False |
| cw075 | -0.1090 | 1 | 0.0000 | 0.0641 | 1 | 0.0007 | 0.0009 | False | False |
| cw100 | 0.0542 | 1 | 0.0000 | 0.0314 | 1 | 0.0011 | 0.0009 | False | False |
| slow_x3 | -0.0295 | 1 | 0.0000 | 0.0006 | 1 | 0.0009 | 0.0007 | False | False |
| oversample_slow | -0.1090 | 0 | 0.0000 | -0.0007 | 1 | 0.0004 | 0.0009 | False | False |
| undersample_big | -0.1090 | 1 | 0.0000 | -0.0661 | 1 | 0.0011 | 0.0023 | False | False |
| feat_top30 | 0.0455 | 3 | -0.0000 | 0.1621 | 2 | 0.0012 | -0.0005 | False | False |
| feat_stable | 0.2078 | 4 | 0.0007 | -1.8320 | 1 | -0.0001 | -0.0036 | True | False |
| hierarchical | 0.0452 | 1 | 0.0001 | -0.0000 | 0 | 0.0004 | -0.0209 | False | False |
| rule_portscan | 0.0000 | 0 | -0.0002 | 0.5175 | 5 | -0.0004 | 0.0000 | False | True |
| rule_slow_bias | 0.0634 | 2 | 0.0000 | -0.0000 | 0 | 0.0000 | 0.0000 | False | False |
| rule_both | 0.0634 | 2 | -0.0002 | 0.5175 | 5 | -0.0004 | 0.0000 | False | True |
| stable_plus_rule_portscan | 0.2078 | 4 | -0.0002 | 0.7422 | 5 | -0.0002 | -0.0036 | True | True |

(A bug in my first report run counted the Track P seed condition with the wrong sign; it was corrected to match the pre-registered text, which only changed which candidate is flagged for Track P.)

Test split, every candidate trained on the fit part (reported, not used for selection; `base` = the baseline trained on the same fit part, which is weaker than the pilot):

| candidate | slow F1 (mean of the two) | DoS Slowhttptest recall | DoS Slowhttptest precision | DoS Slowloris recall | DoS Slowloris precision | Normal -> Portscan | Normal FPR | macro F1 | zero-day detection |
|---|---|---|---|---|---|---|---|---|---|
| base | 0.629±0.053 | 0.509±0.131 | 0.467±0.074 | 0.695±0.000 | 0.873±0.047 | 0.006±0.001 | 0.006±0.001 | 0.911±0.012 | 0.997±0.005 |
| attempted_drop | 0.657±0.060 | 0.584±0.173 | 0.494±0.070 | 0.703±0.012 | 0.882±0.051 | 0.007±0.001 | 0.007±0.001 | 0.916±0.014 | 0.999±0.002 |
| cw075 | 0.666±0.012 | 0.626±0.063 | 0.523±0.028 | 0.695±0.000 | 0.847±0.055 | 0.006±0.001 | 0.006±0.001 | 0.918±0.003 | 0.998±0.004 |
| cw100 | 0.700±0.045 | 0.704±0.137 | 0.570±0.047 | 0.695±0.000 | 0.868±0.055 | 0.007±0.001 | 0.007±0.001 | 0.926±0.009 | 0.998±0.002 |
| slow_x3 | 0.681±0.046 | 0.603±0.132 | 0.611±0.157 | 0.695±0.000 | 0.867±0.055 | 0.006±0.001 | 0.007±0.001 | 0.922±0.010 | 0.998±0.003 |
| oversample_slow | 0.646±0.044 | 0.555±0.127 | 0.507±0.064 | 0.695±0.000 | 0.848±0.045 | 0.006±0.001 | 0.006±0.001 | 0.914±0.010 | 0.998±0.002 |
| undersample_big | 0.644±0.037 | 0.552±0.108 | 0.504±0.049 | 0.695±0.000 | 0.847±0.043 | 0.007±0.001 | 0.007±0.001 | 0.913±0.009 | 1.000±0.001 |
| feat_top30 | 0.699±0.045 | 0.707±0.130 | 0.556±0.056 | 0.695±0.000 | 0.883±0.052 | 0.008±0.001 | 0.008±0.001 | 0.924±0.010 | 0.997±0.006 |
| feat_stable | 0.730±0.057 | 0.730±0.236 | 0.648±0.192 | 0.696±0.016 | 0.957±0.032 | 0.004±0.002 | 0.004±0.002 | 0.934±0.012 | 0.994±0.011 |
| hierarchical | 0.605±0.061 | 0.419±0.103 | 0.391±0.078 | 0.740±0.026 | 0.887±0.053 | 0.007±0.002 | 0.007±0.002 | 0.904±0.014 | 0.977±0.012 |
| rule_portscan | 0.629±0.053 | 0.509±0.131 | 0.467±0.074 | 0.695±0.000 | 0.873±0.047 | 0.004±0.002 | 0.004±0.002 | 0.912±0.011 | 0.997±0.005 |
| rule_slow_bias | 0.668±0.043 | 0.618±0.119 | 0.509±0.064 | 0.695±0.000 | 0.887±0.048 | 0.006±0.001 | 0.006±0.001 | 0.919±0.009 | 0.997±0.005 |
| rule_both | 0.667±0.042 | 0.618±0.119 | 0.506±0.064 | 0.695±0.000 | 0.887±0.048 | 0.004±0.002 | 0.004±0.002 | 0.920±0.010 | 0.997±0.005 |
| stable_plus_rule_portscan | 0.730±0.057 | 0.730±0.236 | 0.648±0.192 | 0.696±0.016 | 0.957±0.032 | 0.000±0.000 | 0.000±0.000 | 0.936±0.013 | 0.994±0.011 |

## 5. Like-for-like against the frozen pilot
The qualified features trained exactly like the pilot (same training part, same block-validation threshold for the open-set rule); the Portscan threshold of each seed (tuned in the fit-part protocol) applied unchanged:

| metric | pilot (arm A, 58 features) | drift-stable features | drift-stable + Portscan rule | change of the last column vs pilot [95% CI] | seeds up / down |
|---|---|---|---|---|---|
| Normal -> Portscan | 0.0056±0.0020 | 0.0045±0.0025 | 0.0041±0.0023 | -0.0015 [-0.0035, +0.0006] | 1/4 |
| Normal false-positive rate | 0.0056±0.0020 | 0.0045±0.0025 | 0.0042±0.0023 | -0.0014 [-0.0034, +0.0006] | 2/3 |
| macro F1 | 0.9208±0.0105 | 0.9243±0.0030 | 0.9244±0.0031 | +0.0036 [-0.0117, +0.0188] | 3/2 |
| recall DoS Slowhttptest | 0.6521±0.1494 | 0.6689±0.0983 | 0.6689±0.0983 | +0.0168 [-0.1375, +0.1710] | 4/1 |
| precision DoS Slowhttptest | 0.4996±0.0611 | 0.5385±0.0865 | 0.5385±0.0865 | +0.0390 [-0.1197, +0.1976] | 2/3 |
| recall DoS Slowloris | 0.6941±0.0009 | 0.6690±0.0323 | 0.6690±0.0323 | -0.0250 [-0.0643, +0.0143] | 2/3 |
| precision DoS Slowloris | 0.9012±0.0412 | 0.9665±0.0421 | 0.9665±0.0421 | +0.0653 [+0.0422, +0.0883] | 5/0 |
| recall Portscan | 0.9976±0.0002 | 0.9975±0.0002 | 0.9968±0.0003 | -0.0008 [-0.0012, -0.0003] | 0/5 |
| precision Portscan | 0.9408±0.0197 | 0.9522±0.0244 | 0.9557±0.0231 | +0.0149 [-0.0058, +0.0356] | 4/1 |
| recall SSH-Patator | 0.9589±0.0035 | 0.9544±0.0013 | 0.9544±0.0013 | -0.0045 [-0.0093, +0.0003] | 0/5 |
| precision DoS GoldenEye | 0.9977±0.0009 | 0.9877±0.0118 | 0.9864±0.0125 | -0.0113 [-0.0266, +0.0041] | 0/5 |
| zero-day detection | 0.9957±0.0097 | 0.9672±0.0421 | 0.9672±0.0421 | -0.0284 [-0.0706, +0.0137] | 0/4 |
| zero-day AUROC | 0.9907±0.0025 | 0.9844±0.0062 | 0.9844±0.0062 | -0.0063 [-0.0128, +0.0002] | 1/4 |
| false-Unknown on known test flows | 0.0772±0.0094 | 0.0678±0.0127 | 0.0678±0.0127 | -0.0094 [-0.0239, +0.0052] | 1/4 |

What this shows:
- Inside the fit-part protocol the gains were large (Slowhttptest recall 0.51 -> 0.73, Normal -> Portscan 0.57% -> 0.02% for features + rule). **Against the frozen pilot they largely disappear**: Slowhttptest recall +0.017 (interval -0.14 to +0.17), Normal -> Portscan -0.0015 (interval -0.0035 to +0.0006). The fit-part baseline is weaker than the pilot (less training data), and a threshold tuned for one model does not carry over to another.
- **Real, replicated gain:** Slowloris precision 0.901 -> 0.967 (+0.065, interval +0.042 to +0.088, 5 of 5 seeds).
- **Costs:** zero-day detection -0.028 (interval -0.071 to +0.014, 4 of 5 seeds lower), zero-day AUROC -0.006, SSH-Patator recall -0.0045 (5 of 5 lower), GoldenEye precision -0.011 (5 of 5 lower), Portscan recall -0.0008 with the rule. None is large; together they are not a free win.
- Class weighting, oversampling, undersampling, the hierarchical model, dropping Attempted flows and the top-30 features did not qualify on validation. On test some raise Slowhttptest recall (class weight 1.0: 0.70) but at a higher Normal false-positive rate, and the validation part cannot confirm either.

## 6. Conclusions and recommendations
1. Keep the baseline. None of the tested changes gives a robust improvement of the three problems on the held-out test period.
2. Report Normal false positives with and without the Attempted-marked flows (this changes no label; the `clean_normal_*` columns): 0.32% clean against 0.56% at 58 features. Decide the label policy for Attempted flows explicitly (relabel Normal, drop, or a separate "ignore" treatment).
3. For deployment, treat Slowhttptest and Slowloris as one "slow DoS" alert class (92% of their flows are called one of the two); Slowhttptest -> Normal (15%, low-confidence) remains the real missed-attack problem.
4. The root cause is data coverage of the late attack phase, not the model. The most promising next step is to add training sessions that contain it, for example the corrected CSE-CIC-IDS2018 slow-DoS sessions (on hold, awaiting your go), and to re-run this analysis.
5. A validation set that shows these errors needs sessions held out as whole units (not the end of the same session); the training period of this dataset has none.

## 7. Files
`diagnosis/DIAGNOSIS.md` (numbers), `diagnosis/*.csv`, `diagnosis/probabilities.png`, `diagnosis/feature_ecdf.png`, `diagnosis/misclassified_flows_A58.csv` (every flow wrong in at least one seed, with probabilities and raw identifiers); `roc_auc_verification/ROC_VERIFICATION.md`; `fixes/PREREGISTRATION.md`, `fixes/RESULTS_FIXES.md`, `fixes/figures/`, `fixes/fix_results.csv`, `final_results.csv`, `final_rule_results.csv`; per-flow predictions are in the git-ignored `_predictions/` (regenerate with `--step fit`).
