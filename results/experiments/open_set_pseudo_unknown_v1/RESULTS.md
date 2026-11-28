# Choosing the open-set threshold with pseudo-unknown validation: results

Protocol: `PREREGISTRATION.md` (committed before any run, with one clarification before the run). Reference model, seeds [42, 43, 44, 45, 46]. The frozen reference threshold (A at 5%, about 0.99995) is in every table. **Nothing is adopted automatically; this report presents the trade-offs.**

## 1. Limits of the method (read first)
Pseudo-unknown classes are known attack classes withheld from an inner model. They come from the same lab, capture period and attack families as the training data, the inner model differs from the reference model, only four classes are used, and validation flows are from the training period. **The method cannot guarantee performance on genuinely unseen attacks**, and it cannot see the drift of known classes (the late-phase Slowhttptest, Slowloris and SSH-Patator flows). The shared loader holds the test and zero-day frames in memory during selection, but they are never used there.

Pseudo classes skipped because a seed's validation split held fewer than 20 of their flows: 2 (FTP-Patator in seed 42, FTP-Patator in seed 43).

## 2. Selection on validation data only

`J = detection of the pseudo-unknown class - macro false-Unknown of the known classes`, mean over seeds and pseudo classes. **q\*_A = 2.0%** (J 0.699), **q\*_B = 20.0%** (J 0.767); B better than A in 5 of 5 seeds with a mean gain of 0.069: **B supported by validation evidence: yes** (rule: gain >= 0.02 and better in >= 4 of 5 seeds).

| q | J, A global | J, B class-aware |
|---|---|---|
| 0.001 | 0.578 | 0.578 |
| 0.005 | 0.693 | 0.699 |
| 0.01 | 0.695 | 0.706 |
| 0.02 | 0.703 | 0.699 |
| 0.05 | 0.674 | 0.691 |
| 0.1 | 0.601 | 0.706 |
| 0.2 | 0.643 | 0.771 |

Which pseudo class drives the choice (validation, at the selected q):

A at q\*_A

| pseudo_class | detection | macro_false_unknown |
|---|---|---|
| DDoS | 1 | 0.023 |
| DoS Hulk | 1 | 0.024 |
| FTP-Patator | 1 | 0.026 |
| Portscan | 0.014 | 0.019 |

B at q\*_B

| pseudo_class | detection | macro_false_unknown |
|---|---|---|
| DDoS | 1 | 0.2 |
| DoS Hulk | 1 | 0.212 |
| FTP-Patator | 1 | 0.194 |
| Portscan | 0.906 | 0.203 |

Sensitivity of the selection to the weight of the false-Unknown term (reported, not used): weight 0.5: q\*_A 20.0%, q\*_B 20.0%; weight 1.0: q\*_A 2.0%, q\*_B 20.0%; weight 2.0: q\*_A 0.5%, q\*_B 1.0%.

## 3. Final evaluation on the test split and the zero-day flows (once, thresholds fixed from validation data)

| metric | A frozen (global, q = 5%) | A pseudo-unknown (global, q = 2%) | B pseudo-unknown (class-aware, q = 20%) | A_pseudo - frozen | B_pseudo - frozen |
|---|---|---|---|---|---|
| false-Unknown on validation | 0.050 ± 0.000 | 0.020 ± 0.000 | 0.197 ± 0.001 | -0.030 [-0.030, -0.030] | +0.147 [+0.145, +0.149] |
| false-Unknown on known test flows | 0.077 ± 0.009 | 0.042 ± 0.002 | 0.209 ± 0.007 | -0.035 [-0.045, -0.026] | +0.132 [+0.119, +0.145] |
| zero-day detection | 0.996 ± 0.010 | 0.983 ± 0.012 | 1.000 ± 0.000 | -0.013 [-0.022, -0.003] | +0.004 [-0.008, +0.016] |
| detection Botnet | 1.000 ± 0.000 | 0.998 ± 0.001 | 1.000 ± 0.000 | -0.002 [-0.003, -0.002] | +0.000 [+0.000, +0.000] |
| detection Heartbleed | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| detection Infiltration | 0.894 ± 0.236 | 0.633 ± 0.286 | 1.000 ± 0.000 | -0.261 [-0.497, -0.025] | +0.106 [-0.188, +0.399] |
| detection Web Attack | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| zero-day ROC-AUC | 0.991 ± 0.002 | 0.991 ± 0.002 | 0.990 ± 0.002 | +0.000 [+0.000, +0.000] | -0.001 [-0.002, -0.000] |
| zero-day PR-AUC | 0.116 ± 0.039 | 0.116 ± 0.039 | 0.132 ± 0.034 | +0.000 [+0.000, +0.000] | +0.016 [+0.002, +0.031] |
| precision of Unknown | 0.025 ± 0.003 | 0.045 ± 0.002 | 0.009 ± 0.000 | +0.019 [+0.017, +0.022] | -0.016 [-0.019, -0.013] |
| open-set macro F1 (rejection = miss) | 0.726 ± 0.055 | 0.878 ± 0.019 | 0.609 ± 0.117 | +0.152 [+0.084, +0.219] | -0.117 [-0.197, -0.037] |
| closed-set macro F1 | 0.921 ± 0.010 | 0.921 ± 0.010 | 0.921 ± 0.010 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |

ROC-AUC / PR-AUC separate the 879 zero-day flows from the known test flows with each rule's score (the global rule's score does not depend on q). The closed-set rows are identical for every rule.

## 4. False-Unknown rate per class (known test flows rejected)

| class | n_test | false-Unknown, A_frozen | false-Unknown, A_pseudo | false-Unknown, B_pseudo | A_pseudo - frozen | B_pseudo - frozen |
|---|---|---|---|---|---|---|
| DDoS | 22835 | 0.028 ± 0.007 | 0.004 ± 0.001 | 0.195 ± 0.006 | -0.023 [-0.032, -0.015] | +0.168 [+0.154, +0.181] |
| DoS GoldenEye | 1817 | 0.357 ± 0.035 | 0.132 ± 0.022 | 0.331 ± 0.371 | -0.226 [-0.257, -0.194] | -0.026 [-0.464, +0.412] |
| DoS Hulk | 38033 | 0.019 ± 0.006 | 0.003 ± 0.001 | 0.235 ± 0.018 | -0.016 [-0.022, -0.009] | +0.216 [+0.199, +0.233] |
| DoS Slowhttptest | 418 | 1.000 ± 0.000 | 0.824 ± 0.108 | 0.931 ± 0.099 | -0.176 [-0.310, -0.042] | -0.069 [-0.191, +0.054] |
| DoS Slowloris | 927 | 0.756 ± 0.091 | 0.400 ± 0.019 | 0.674 ± 0.303 | -0.356 [-0.455, -0.257] | -0.082 [-0.379, +0.215] |
| FTP-Patator | 954 | 0.140 ± 0.065 | 0.011 ± 0.001 | 0.528 ± 0.431 | -0.129 [-0.209, -0.048] | +0.388 [-0.153, +0.929] |
| Normal | 344301 | 0.086 ± 0.011 | 0.049 ± 0.003 | 0.208 ± 0.010 | -0.037 [-0.048, -0.026] | +0.122 [+0.105, +0.139] |
| Portscan | 30584 | 0.025 ± 0.013 | 0.014 ± 0.005 | 0.142 ± 0.047 | -0.011 [-0.021, -0.000] | +0.117 [+0.072, +0.161] |
| SSH-Patator | 711 | 0.596 ± 0.281 | 0.046 ± 0.000 | 0.854 ± 0.327 | -0.549 [-0.898, -0.201] | +0.258 [-0.079, +0.595] |

## 5. Per-class precision, recall and F1: with rejection (open-set) and without (closed-set)

| class | open P / R / F1, A_frozen | open P / R / F1, A_pseudo | open P / R / F1, B_pseudo | closed P / R / F1 |
|---|---|---|---|---|
| DDoS | 1.000 / 0.972 / 0.986 | 1.000 / 0.996 / 0.998 | 1.000 / 0.805 / 0.892 | 1.000 / 0.999 / 0.999 |
| DoS GoldenEye | 1.000 / 0.643 / 0.782 | 1.000 / 0.868 / 0.929 | 1.000 / 0.669 / 0.732 | 0.998 / 0.997 / 0.997 |
| DoS Hulk | 1.000 / 0.981 / 0.990 | 1.000 / 0.997 / 0.998 | 1.000 / 0.765 / 0.867 | 0.999 / 1.000 / 1.000 |
| DoS Slowhttptest | 0.000 / 0.000 / 0.000 | 0.800 / 0.176 / 0.287 | 0.200 / 0.043 / 0.070 | 0.500 / 0.652 / 0.564 |
| DoS Slowloris | 1.000 / 0.244 / 0.386 | 1.000 / 0.600 / 0.750 | 0.582 / 0.326 / 0.416 | 0.901 / 0.694 / 0.784 |
| FTP-Patator | 1.000 / 0.860 / 0.924 | 1.000 / 0.989 / 0.994 | 0.600 / 0.472 / 0.529 | 0.999 / 0.999 / 0.999 |
| Normal | 1.000 / 0.914 / 0.955 | 1.000 / 0.951 / 0.975 | 1.000 / 0.792 / 0.884 | 0.999 / 0.994 / 0.997 |
| Portscan | 0.999 / 0.975 / 0.987 | 0.995 / 0.986 / 0.990 | 1.000 / 0.858 / 0.923 | 0.941 / 0.998 / 0.968 |
| SSH-Patator | 0.800 / 0.404 / 0.524 | 1.000 / 0.954 / 0.976 | 0.200 / 0.146 / 0.169 | 1.000 / 0.959 / 0.979 |

## 6. Reading under the pre-registered criteria

| candidate | zero-day detection lost vs frozen | change of overall false-Unknown vs frozen | candidate for the owner's decision (loss <= 0.03 and no rise) |
|---|---|---|---|
| A pseudo-unknown (global, q = 2%) | +0.013 | -0.035 | yes |
| B pseudo-unknown (class-aware, q = 20%) | -0.004 | +0.132 | no |

Even a candidate is not adopted: that is the owner's decision, with section 1 in view.

