# Explanation study Steps 1-2: SHAP additivity and faithfulness (XGBoost, temporal split, 5 seeds)

Sample: 300 flows per predicted class + 200 flagged-Unknown flows per model and source (official test = known + zero-day flows; validation = block-grouped validation flows).

## Step 1: SHAP additivity (sum of SHAP values + expected value against the raw margin of the predicted class)

| pool | tier | flows checked | maximum error | flows over 1e-3 |
|---|---|---|---|---|
| 58f | 58 | 21290 | 1.75e-05 | 0 |
| 58f | 30 | 21709 | 1.35e-05 | 0 |
| 58f | 15 | 22693 | 1.60e-05 | 0 |

## Primary metric: probability drop at k = 5, top-SHAP removal minus random removal (median baseline), official-test flows

| pool | tier | features | difference (mean +/- std over seeds) | seeds with interval above 0 and difference >= 0.05 | faithful (declared reading) |
|---|---|---|---|---|---|
| 58f | 58 | 58 | 0.753 +/- 0.020 | 5 of 5 | yes |
| 58f | 30 | 30 | 0.735 +/- 0.003 | 5 of 5 | yes |
| 58f | 15 | 15 | 0.460 +/- 0.016 | 5 of 5 | yes |

## Deletion curve, whole pools, official-test flows, baseline = training median (probability drop; flip rate)

| pool | k | top SHAP | random | least important | top: class flips | random: class flips | least: class flips |
|---|---|---|---|---|---|---|---|
| 58f | 1 | 0.161 +/- 0.041 | 0.015 +/- 0.015 | 0.000 +/- 0.000 | 0.078 +/- 0.065 | 0.010 +/- 0.011 | 0.000 +/- 0.000 |
| 58f | 3 | 0.605 +/- 0.090 | 0.072 +/- 0.073 | 0.001 +/- 0.001 | 0.571 +/- 0.128 | 0.066 +/- 0.072 | 0.001 +/- 0.001 |
| 58f | 5 | 0.800 +/- 0.022 | 0.151 +/- 0.151 | 0.004 +/- 0.005 | 0.819 +/- 0.025 | 0.140 +/- 0.150 | 0.002 +/- 0.003 |
| 58f | 10 | 0.834 +/- 0.010 | 0.339 +/- 0.279 | 0.072 +/- 0.095 | 0.838 +/- 0.016 | 0.325 +/- 0.288 | 0.055 +/- 0.080 |

## Deletion curve, whole pools, official-test flows, baseline = a random training row (probability drop; flip rate)

| pool | k | top SHAP | random | least important | top: class flips | random: class flips | least: class flips |
|---|---|---|---|---|---|---|---|
| 58f | 1 | 0.173 +/- 0.040 | 0.016 +/- 0.014 | 0.001 +/- 0.001 | 0.110 +/- 0.048 | 0.012 +/- 0.012 | 0.000 +/- 0.001 |
| 58f | 3 | 0.562 +/- 0.106 | 0.076 +/- 0.070 | 0.003 +/- 0.004 | 0.537 +/- 0.119 | 0.069 +/- 0.068 | 0.002 +/- 0.002 |
| 58f | 5 | 0.749 +/- 0.052 | 0.162 +/- 0.146 | 0.014 +/- 0.020 | 0.754 +/- 0.055 | 0.152 +/- 0.145 | 0.009 +/- 0.014 |
| 58f | 10 | 0.835 +/- 0.019 | 0.381 +/- 0.278 | 0.121 +/- 0.165 | 0.842 +/- 0.017 | 0.372 +/- 0.287 | 0.112 +/- 0.161 |

## Insertion and sufficiency at k = 5, whole pools, official-test flows, median baseline

Comprehensiveness = the deletion drop; sufficiency = the original probability minus the probability with ONLY the chosen features on the baseline vector (lower = the chosen features alone nearly reproduce the prediction).

| pool | comprehensiveness: top / random | sufficiency: top / random |
|---|---|---|
| 58f | 0.800 +/- 0.022 / 0.151 +/- 0.151 | 0.171 +/- 0.046 / 0.740 +/- 0.030 |

## Primary metric per predicted class (whole pools, official-test flows; mean +/- std over seeds)

| pool | stratum | flows per seed | difference | interval above 0 in |
|---|---|---|---|---|
| 58f | DDoS | 300 | 0.867 +/- 0.099 | 15 of 15 |
| 58f | DoS GoldenEye | 300 | 0.741 +/- 0.212 | 15 of 15 |
| 58f | DoS Hulk | 300 | 0.819 +/- 0.154 | 15 of 15 |
| 58f | DoS Slowhttptest | 45 | 0.463 +/- 0.150 | 5 of 5 |
| 58f | DoS Slowloris | 234 | 0.697 +/- 0.202 | 15 of 15 |
| 58f | FTP-Patator | 300 | 0.796 +/- 0.085 | 15 of 15 |
| 58f | Normal | 300 | 0.047 +/- 0.018 | 15 of 15 |
| 58f | Portscan | 300 | 0.820 +/- 0.164 | 15 of 15 |
| 58f | SSH-Patator | 292 | 0.674 +/- 0.257 | 14 of 14 |
| 58f | Unknown | 200 | 0.275 +/- 0.131 | 15 of 15 |

## Shift check: the primary metric on official-test flows against block-grouped validation flows (flows pooled over the 5 seeds; two-sample bootstrap)

| pool | tier | official test | validation | test minus validation (95% interval) | faithfulness lost under the shift (declared reading) |
|---|---|---|---|---|---|
| 58f | 58 | 0.754 | 0.746 | +0.008 (-0.001, +0.017) | no |
| 58f | 30 | 0.735 | 0.725 | +0.010 (-0.001, +0.020) | no |
| 58f | 15 | 0.460 | 0.477 | -0.017 (-0.028, -0.004) | no |
