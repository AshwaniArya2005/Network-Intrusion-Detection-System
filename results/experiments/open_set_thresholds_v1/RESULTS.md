# Global vs class-aware open-set thresholds: results

Protocol: `PREREGISTRATION.md` (committed before the run). Reference model, seeds [42, 43, 44, 45, 46], temporal test split (440,580 known flows), 879 zero-day flows. **A** = the pilot's global rule, **B** = class-aware rule (per predicted class, 5% validation quantile, global fallback below 50 validation flows). Mean ± std over seeds; differences are B − A, paired by seed, with a 95% t-interval (n = 5). Thresholds were computed from validation data only.

## 1. Integrity

Every seed's refit equals the pilot's fit (accuracy / macro F1 within 1.5e-4, same global threshold, same test and zero-day set hashes): **yes** (seeds [42, 43, 44, 45, 46]).

| seed | accuracy | pilot_accuracy | f1 | pilot_f1 | global_threshold_q05 | pilot_threshold |
|---|---|---|---|---|---|---|
| 42 | 0.9921 | 0.9921 | 0.9089 | 0.9089 | 1 | 1 |
| 43 | 0.9933 | 0.9933 | 0.9183 | 0.9183 | 0.9999 | 0.9999 |
| 44 | 0.9946 | 0.9946 | 0.9308 | 0.9308 | 0.9999 | 0.9999 |
| 45 | 0.9954 | 0.9954 | 0.9325 | 0.9325 | 0.9999 | 0.9999 |
| 46 | 0.9961 | 0.9961 | 0.9135 | 0.9135 | 0.9999 | 0.9999 |

## 2. Headline, pre-registered setting (q = 5%)

| metric | A global | B class-aware | B − A (95% CI) |
|---|---|---|---|
| false-Unknown (validation) | 0.050 ± 0.000 | 0.050 ± 0.001 | -0.000 [-0.001, +0.000] |
| false-Unknown on known test flows | 0.077 ± 0.009 | 0.060 ± 0.005 | -0.018 [-0.026, -0.010] |
| zero-day detection | 0.996 ± 0.010 | 0.988 ± 0.010 | -0.007 [-0.013, -0.002] |
| detection Botnet | 1.000 ± 0.000 | 0.998 ± 0.001 | -0.002 [-0.003, -0.000] |
| detection Heartbleed | 1.000 ± 0.000 | 1.000 ± 0.000 | +0.000 [+0.000, +0.000] |
| detection Infiltration | 0.894 ± 0.236 | 0.756 ± 0.258 | -0.139 [-0.306, +0.028] |
| detection Web Attack | 1.000 ± 0.000 | 1.000 ± 0.000 | +0.000 [+0.000, +0.000] |
| zero-day AUROC | 0.991 ± 0.002 | 0.990 ± 0.002 | -0.001 [-0.002, -0.000] |
| zero-day PR-AUC | 0.116 ± 0.039 | 0.132 ± 0.034 | +0.016 [+0.002, +0.031] |
| precision of Unknown | 0.025 ± 0.003 | 0.032 ± 0.002 | +0.007 [+0.004, +0.009] |
| closed-set macro F1 (no rejection) | 0.921 ± 0.010 | 0.921 ± 0.010 | +0.000 [+0.000, +0.000] |
| open-set macro F1 (with rejection) | 0.726 ± 0.055 | 0.774 ± 0.058 | +0.048 [+0.034, +0.061] |
| open-set accuracy | 0.923 ± 0.009 | 0.940 ± 0.005 | +0.018 [+0.010, +0.026] |
| closed-set macro AUROC (OvR) | 1.000 ± 0.000 | 1.000 ± 0.000 | +0.000 [+0.000, +0.000] |
| closed-set macro PR-AUC | 0.943 ± 0.015 | 0.943 ± 0.015 | +0.000 [+0.000, +0.000] |

The closed-set rows do not depend on the rule (argmax); the open-set rows count a rejected known flow as a miss and an accepted zero-day flow against the class it is accepted as.

## 3. Per class (q = 5%)

| class | n_test | false-Unknown A | false-Unknown B | B − A (95% CI) | closed P / R / F1 | open P / R / F1, A | open P / R / F1, B |
|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 0.028 ± 0.007 | 0.052 ± 0.007 | +0.025 [+0.009, +0.040] | 1.000 / 0.999 / 0.999 | 1.000 / 0.972 / 0.986 | 1.000 / 0.948 / 0.973 |
| DoS GoldenEye | 1817 | 0.357 ± 0.035 | 0.122 ± 0.166 | -0.235 [-0.427, -0.043] | 0.998 / 0.997 / 0.997 | 1.000 / 0.643 / 0.782 | 1.000 / 0.878 / 0.928 |
| DoS Hulk | 38033 | 0.019 ± 0.006 | 0.053 ± 0.014 | +0.034 [+0.022, +0.045] | 0.999 / 1.000 / 1.000 | 1.000 / 0.981 / 0.990 | 1.000 / 0.947 / 0.973 |
| DoS Slowhttptest | 418 | 1.000 ± 0.000 | 0.906 ± 0.135 | -0.094 [-0.262, +0.074] | 0.500 / 0.652 / 0.564 | 0.000 / 0.000 / 0.000 | 0.200 / 0.059 / 0.091 |
| DoS Slowloris | 927 | 0.756 ± 0.091 | 0.577 ± 0.237 | -0.179 [-0.394, +0.036] | 0.901 / 0.694 / 0.784 | 1.000 / 0.244 / 0.386 | 0.977 / 0.423 / 0.553 |
| FTP-Patator | 954 | 0.140 ± 0.065 | 0.091 ± 0.064 | -0.049 [-0.138, +0.040] | 0.999 / 0.999 / 0.999 | 1.000 / 0.860 / 0.924 | 1.000 / 0.909 / 0.951 |
| Normal | 344301 | 0.086 ± 0.011 | 0.058 ± 0.004 | -0.028 [-0.040, -0.016] | 0.999 / 0.994 / 0.997 | 1.000 / 0.914 / 0.955 | 1.000 / 0.942 / 0.970 |
| Portscan | 30584 | 0.025 ± 0.013 | 0.047 ± 0.003 | +0.022 [+0.004, +0.039] | 0.941 / 0.998 / 0.968 | 0.999 / 0.975 / 0.987 | 0.999 / 0.953 / 0.976 |
| SSH-Patator | 711 | 0.596 ± 0.281 | 0.556 ± 0.342 | -0.039 [-0.149, +0.070] | 1.000 / 0.959 / 0.979 | 0.800 / 0.404 / 0.524 | 0.800 / 0.444 / 0.548 |

False-Unknown = share of the class's known test flows that are rejected. Open-set P / R / F1 are with rejection; closed-set P / R / F1 (argmax, no rejection) are identical for A and B.

## 4. The thresholds (q = 5%)

| predicted class | validation flows predicted (mean) | B threshold (mean ± std) | from the class's own validation flows | A global threshold |
|---|---|---|---|---|
| DDoS | 7000 | 0.99996 ± 0.00001 | 5 of 5 seeds | 0.99994 |
| DoS GoldenEye | 584 | 0.99947 ± 0.00042 | 4 of 5 seeds | 0.99994 |
| DoS Hulk | 9602 | 0.99997 ± 0.00000 | 5 of 5 seeds | 0.99994 |
| DoS Slowhttptest | 47 | 0.99986 ± 0.00018 | 1 of 5 seeds | 0.99994 |
| DoS Slowloris | 100 | 0.99975 ± 0.00033 | 3 of 5 seeds | 0.99994 |
| FTP-Patator | 254 | 0.99993 ± 0.00001 | 3 of 5 seeds | 0.99994 |
| Normal | 9614 | 0.99988 ± 0.00001 | 5 of 5 seeds | 0.99994 |
| Portscan | 9720 | 0.99997 ± 0.00002 | 5 of 5 seeds | 0.99994 |
| SSH-Patator | 120 | 0.99994 ± 0.00002 | 1 of 5 seeds | 0.99994 |

## 5. Pre-registered criteria (mean over seeds, B vs A)

| criterion | observed (positive = better for B on (1), worse for B on (2)-(4)) | met |
|---|---|---|
| (1) false-Unknown drops by >= 0.20 for at least two of DoS Slowhttptest, SSH-Patator, DoS Slowloris | DoS Slowhttptest: +0.094; SSH-Patator: +0.039; DoS Slowloris: +0.179 | no |
| (2) zero-day detection falls by at most 0.05 | +0.007 | yes |
| (3) overall false-Unknown on known flows rises by at most 0.02 | -0.018 | yes |
| (4) zero-day AUROC falls by at most 0.02 | +0.001 | yes |

**All four met: no.** Per PREREGISTRATION.md the class-aware rule is reported as a trade-off, not recommended as the default; the global rule stays the default either way, and neither outcome is a reason to change the frozen baseline.

## 6. Sensitivity (reported, never used for selection)

### 6a. Target rate q, mean over seeds

| rule | target q | false-Unknown (all known) | false-Unknown (mean of the 3 rare classes) | false-Unknown (Normal, Hulk, DDoS, Portscan) | zero-day detection | zero-day AUROC |
|---|---|---|---|---|---|---|
| A_global | 0.001 | 0.007 | 0.271 | 0.003 | 0.758 | 0.991 |
| A_global | 0.005 | 0.016 | 0.341 | 0.007 | 0.875 | 0.991 |
| A_global | 0.01 | 0.024 | 0.371 | 0.01 | 0.95 | 0.991 |
| A_global | 0.02 | 0.042 | 0.423 | 0.018 | 0.983 | 0.991 |
| A_global | 0.05 | 0.077 | 0.784 | 0.039 | 0.996 | 0.991 |
| A_global | 0.1 | 0.122 | 0.992 | 0.081 | 0.999 | 0.991 |
| A_global | 0.2 | 0.199 | 1 | 0.201 | 1 | 0.991 |
| B_class | 0.001 | 0.007 | 0.278 | 0.004 | 0.389 | 0.99 |
| B_class | 0.005 | 0.012 | 0.335 | 0.008 | 0.805 | 0.99 |
| B_class | 0.01 | 0.018 | 0.357 | 0.013 | 0.871 | 0.99 |
| B_class | 0.02 | 0.029 | 0.406 | 0.022 | 0.95 | 0.99 |
| B_class | 0.05 | 0.06 | 0.68 | 0.052 | 0.988 | 0.99 |
| B_class | 0.1 | 0.111 | 0.798 | 0.104 | 0.999 | 0.99 |
| B_class | 0.2 | 0.209 | 0.82 | 0.195 | 1 | 0.99 |

### 6b. Absolute global thresholds (rule A with a fixed number), mean over seeds

| threshold | false-Unknown (all known) | false-Unknown (3 rare classes) | zero-day detection |
|---|---|---|---|
| 0.50000 | 0 | 0.011 | 0 |
| 0.70000 | 0.002 | 0.07 | 0.001 |
| 0.90000 | 0.004 | 0.186 | 0.008 |
| 0.99000 | 0.007 | 0.277 | 0.749 |
| 0.99900 | 0.018 | 0.344 | 0.91 |
| 0.99990 | 0.055 | 0.495 | 0.992 |
| 0.99995 | 0.085 | 0.954 | 0.996 |
| 0.99999 | 0.401 | 1 | 1 |

