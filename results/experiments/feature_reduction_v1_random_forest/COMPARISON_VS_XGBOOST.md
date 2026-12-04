# Random Forest vs. XGBoost: Paired Comparison Report (5 seeds)

- **Protocol:** `configs/current.yaml` (9 known classes, `all_known` 5% validation-only open-set threshold, arm `A_decorr` ranked).
- **Seeds:** 42, 43, 44, 45, 46 (paired per seed; `RF - XGBoost`).
- **Split identity verified:** `test_hash = c9ccfaf422426e57`, `unknown_hash = 2463d478d1f3130b` (identical to `results/experiments/feature_reduction_v1/fits.csv`).
- **Statistics:** Mean ± std (`ddof=1`), paired difference with 95% t-interval, Cohen's $d_z$, share of seeds where RF > XGBoost, and two-sided Wilcoxon p (with n = 5, smallest attainable p = 0.0625; read intervals and effect sizes). Closed-set and open-set metrics are separated.

## 1. Closed-Set Performance (Known Classes, Test Split = 440,580 Flows)

| Tier | Metric | RF (mean ± std) | XGBoost (mean ± std) | Diff (RF - XGB, 95% CI) | Cohen's d_z | Seeds RF > XGB | CI excludes 0 |
|---|---|---|---|---|---|---|---|
| 58 | Accuracy | 0.9925 ± 0.0006 | 0.9943 ± 0.0016 | -0.0018 [-0.0034, -0.0001] | -1.34 | 0/5 | Yes |
| 58 | Macro F1 | 0.9156 ± 0.0039 | 0.9208 ± 0.0105 | -0.0052 [-0.0194, +0.0091] | -0.45 | 1/5 | No |
| 58 | Normal false-positive rate | 0.0078 ± 0.0009 | 0.0056 ± 0.0020 | +0.0022 [+0.0002, +0.0042] | +1.40 | 5/5 | Yes |
| 58 | ECE (calibration error) | 0.0100 ± 0.0010 | 0.0049 ± 0.0016 | +0.0051 [+0.0032, +0.0070] | +3.29 | 5/5 | Yes |
| 58 | Attack detection rate | 0.9964 ± 0.0002 | 0.9979 ± 0.0005 | -0.0014 [-0.0022, -0.0007] | -2.34 | 0/5 | Yes |
| 58 | Macro PR-AUC | 0.9467 ± 0.0049 | 0.9427 ± 0.0147 | +0.0040 [-0.0096, +0.0176] | +0.37 | 4/5 | No |
| 40 | Accuracy | 0.9927 ± 0.0007 | 0.9946 ± 0.0017 | -0.0019 [-0.0033, -0.0005] | -1.72 | 0/5 | Yes |
| 40 | Macro F1 | 0.9118 ± 0.0013 | 0.9196 ± 0.0108 | -0.0078 [-0.0222, +0.0066] | -0.67 | 2/5 | No |
| 40 | Normal false-positive rate | 0.0075 ± 0.0008 | 0.0052 ± 0.0021 | +0.0023 [+0.0006, +0.0041] | +1.67 | 5/5 | Yes |
| 40 | ECE (calibration error) | 0.0086 ± 0.0008 | 0.0048 ± 0.0016 | +0.0038 [+0.0017, +0.0059] | +2.27 | 5/5 | Yes |
| 40 | Attack detection rate | 0.9963 ± 0.0002 | 0.9977 ± 0.0006 | -0.0014 [-0.0019, -0.0009] | -3.25 | 0/5 | Yes |
| 40 | Macro PR-AUC | 0.9442 ± 0.0058 | 0.9441 ± 0.0123 | +0.0001 [-0.0100, +0.0102] | +0.01 | 2/5 | No |
| 30 | Accuracy | 0.9943 ± 0.0022 | 0.9954 ± 0.0018 | -0.0011 [-0.0030, +0.0009] | -0.69 | 0/5 | No |
| 30 | Macro F1 | 0.9141 ± 0.0012 | 0.9274 ± 0.0084 | -0.0133 [-0.0230, -0.0036] | -1.70 | 0/5 | Yes |
| 30 | Normal false-positive rate | 0.0054 ± 0.0028 | 0.0045 ± 0.0023 | +0.0009 [-0.0016, +0.0034] | +0.45 | 2/5 | No |
| 30 | ECE (calibration error) | 0.0098 ± 0.0007 | 0.0046 ± 0.0015 | +0.0052 [+0.0031, +0.0073] | +3.03 | 5/5 | Yes |
| 30 | Attack detection rate | 0.9959 ± 0.0003 | 0.9987 ± 0.0004 | -0.0027 [-0.0031, -0.0024] | -10.14 | 0/5 | Yes |
| 30 | Macro PR-AUC | 0.9463 ± 0.0054 | 0.9434 ± 0.0151 | +0.0029 [-0.0119, +0.0176] | +0.24 | 3/5 | No |
| 25 | Accuracy | 0.9919 ± 0.0000 | 0.9926 ± 0.0004 | -0.0007 [-0.0012, -0.0001] | -1.57 | 0/5 | Yes |
| 25 | Macro F1 | 0.9201 ± 0.0047 | 0.9179 ± 0.0076 | +0.0023 [-0.0082, +0.0128] | +0.27 | 3/5 | No |
| 25 | Normal false-positive rate | 0.0085 ± 0.0000 | 0.0079 ± 0.0006 | +0.0006 [-0.0001, +0.0014] | +1.12 | 4/5 | No |
| 25 | ECE (calibration error) | 0.0062 ± 0.0008 | 0.0068 ± 0.0006 | -0.0006 [-0.0021, +0.0009] | -0.48 | 2/5 | No |
| 25 | Attack detection rate | 0.9952 ± 0.0007 | 0.9969 ± 0.0013 | -0.0016 [-0.0034, +0.0001] | -1.16 | 1/5 | No |
| 25 | Macro PR-AUC | 0.9408 ± 0.0046 | 0.9512 ± 0.0121 | -0.0105 [-0.0286, +0.0076] | -0.72 | 1/5 | No |
| 20 | Accuracy | 0.9919 ± 0.0001 | 0.9926 ± 0.0006 | -0.0007 [-0.0014, -0.0000] | -1.32 | 0/5 | Yes |
| 20 | Macro F1 | 0.9247 ± 0.0015 | 0.9097 ± 0.0139 | +0.0150 [-0.0032, +0.0332] | +1.02 | 4/5 | No |
| 20 | Normal false-positive rate | 0.0085 ± 0.0000 | 0.0075 ± 0.0007 | +0.0010 [+0.0001, +0.0018] | +1.40 | 4/5 | Yes |
| 20 | ECE (calibration error) | 0.0077 ± 0.0014 | 0.0067 ± 0.0006 | +0.0010 [-0.0012, +0.0031] | +0.57 | 4/5 | No |
| 20 | Attack detection rate | 0.9941 ± 0.0005 | 0.9956 ± 0.0009 | -0.0015 [-0.0026, -0.0005] | -1.80 | 0/5 | Yes |
| 20 | Macro PR-AUC | 0.9379 ± 0.0026 | 0.9457 ± 0.0097 | -0.0078 [-0.0202, +0.0045] | -0.79 | 1/5 | No |
| 15 | Accuracy | 0.9917 ± 0.0000 | 0.9926 ± 0.0006 | -0.0009 [-0.0016, -0.0003] | -1.72 | 0/5 | Yes |
| 15 | Macro F1 | 0.9240 ± 0.0027 | 0.9102 ± 0.0133 | +0.0138 [-0.0013, +0.0289] | +1.13 | 5/5 | No |
| 15 | Normal false-positive rate | 0.0086 ± 0.0000 | 0.0076 ± 0.0007 | +0.0010 [+0.0001, +0.0019] | +1.41 | 4/5 | Yes |
| 15 | ECE (calibration error) | 0.0108 ± 0.0007 | 0.0066 ± 0.0006 | +0.0041 [+0.0029, +0.0053] | +4.31 | 5/5 | Yes |
| 15 | Attack detection rate | 0.9943 ± 0.0007 | 0.9964 ± 0.0008 | -0.0021 [-0.0028, -0.0014] | -3.65 | 0/5 | Yes |
| 15 | Macro PR-AUC | 0.9430 ± 0.0048 | 0.9473 ± 0.0175 | -0.0043 [-0.0225, +0.0139] | -0.29 | 1/5 | No |

## 2. Open-Set Performance (879 Zero-Day Flows & False-Unknown Rate on Known Flows)

| Tier | Metric | RF (mean ± std) | XGBoost (mean ± std) | Diff (RF - XGB, 95% CI) | Cohen's d_z | Seeds RF > XGB | CI excludes 0 |
|---|---|---|---|---|---|---|---|
| 58 | Zero-day detection rate | 0.9945 ± 0.0122 | 0.9957 ± 0.0097 | -0.0011 [-0.0043, +0.0020] | -0.45 | 0/5 | No |
| 58 | Zero-day AUROC | 0.9875 ± 0.0028 | 0.9907 ± 0.0025 | -0.0032 [-0.0064, +0.0000] | -1.24 | 1/5 | No |
| 58 | False-Unknown alarm rate (known test flows) | 0.1048 ± 0.0242 | 0.0772 ± 0.0094 | +0.0276 [+0.0019, +0.0533] | +1.33 | 4/5 | Yes |
| 40 | Zero-day detection rate | 0.9984 ± 0.0013 | 0.9954 ± 0.0102 | +0.0030 [-0.0085, +0.0144] | +0.32 | 1/5 | No |
| 40 | Zero-day AUROC | 0.9886 ± 0.0012 | 0.9885 ± 0.0032 | +0.0001 [-0.0042, +0.0043] | +0.02 | 4/5 | No |
| 40 | False-Unknown alarm rate (known test flows) | 0.1082 ± 0.0278 | 0.0792 ± 0.0108 | +0.0290 [+0.0010, +0.0570] | +1.28 | 4/5 | Yes |
| 30 | Zero-day detection rate | 0.9959 ± 0.0021 | 0.9966 ± 0.0070 | -0.0007 [-0.0079, +0.0065] | -0.12 | 1/5 | No |
| 30 | Zero-day AUROC | 0.9913 ± 0.0021 | 0.9947 ± 0.0010 | -0.0034 [-0.0048, -0.0020] | -3.03 | 0/5 | Yes |
| 30 | False-Unknown alarm rate (known test flows) | 0.1055 ± 0.0254 | 0.0881 ± 0.0084 | +0.0173 [-0.0154, +0.0501] | +0.66 | 4/5 | No |
| 25 | Zero-day detection rate | 0.9952 ± 0.0019 | 0.9991 ± 0.0021 | -0.0039 [-0.0047, -0.0031] | -5.90 | 0/5 | Yes |
| 25 | Zero-day AUROC | 0.9912 ± 0.0029 | 0.9939 ± 0.0016 | -0.0027 [-0.0051, -0.0003] | -1.40 | 0/5 | Yes |
| 25 | False-Unknown alarm rate (known test flows) | 0.1117 ± 0.0202 | 0.0872 ± 0.0074 | +0.0244 [-0.0001, +0.0490] | +1.24 | 4/5 | No |
| 20 | Zero-day detection rate | 0.9547 ± 0.0322 | 0.7693 ± 0.2394 | +0.1854 [-0.1323, +0.5031] | +0.72 | 4/5 | No |
| 20 | Zero-day AUROC | 0.9591 ± 0.0041 | 0.9348 ± 0.0228 | +0.0243 [+0.0007, +0.0479] | +1.28 | 5/5 | Yes |
| 20 | False-Unknown alarm rate (known test flows) | 0.1055 ± 0.0248 | 0.0977 ± 0.0087 | +0.0078 [-0.0212, +0.0369] | +0.34 | 4/5 | No |
| 15 | Zero-day detection rate | 0.7074 ± 0.3150 | 0.8683 ± 0.1081 | -0.1609 [-0.5499, +0.2281] | -0.51 | 1/5 | No |
| 15 | Zero-day AUROC | 0.9130 ± 0.0209 | 0.9474 ± 0.0154 | -0.0343 [-0.0506, -0.0181] | -2.62 | 0/5 | Yes |
| 15 | False-Unknown alarm rate (known test flows) | 0.1031 ± 0.0258 | 0.0948 ± 0.0074 | +0.0083 [-0.0263, +0.0428] | +0.30 | 4/5 | No |

## 3. Per-Class Closed-Set Precision, Recall, F1 & False-Unknown Rate (58 Features)

| Class | RF P / R / F1 | XGBoost P / R / F1 | Diff F1 (95% CI) | RF False-Unknown | XGB False-Unknown | Diff False-Unknown (95% CI) |
|---|---|---|---|---|---|---|
| DDoS | 1.000 / 0.999 / 1.000 | 1.000 / 0.999 / 0.999 | +0.0002 [-0.0000, +0.0004] | 0.006 ± 0.001 | 0.028 ± 0.007 | -0.0213 [-0.0287, -0.0140] |
| DoS GoldenEye | 1.000 / 0.997 / 0.998 | 0.998 / 0.997 / 0.997 | +0.0011 [+0.0006, +0.0016] | 0.302 ± 0.052 | 0.357 ± 0.035 | -0.0557 [-0.1140, +0.0026] |
| DoS Hulk | 1.000 / 1.000 / 1.000 | 0.999 / 1.000 / 1.000 | +0.0002 [+0.0001, +0.0004] | 0.013 ± 0.004 | 0.019 ± 0.006 | -0.0061 [-0.0103, -0.0019] |
| DoS Slowhttptest | 0.478 / 0.547 / 0.510 | 0.500 / 0.652 / 0.564 | -0.0534 [-0.1764, +0.0695] | 0.845 ± 0.087 | 1.000 ± 0.000 | -0.1550 [-0.2626, -0.0474] |
| DoS Slowloris | 0.956 / 0.693 / 0.804 | 0.901 / 0.694 / 0.784 | +0.0198 [-0.0032, +0.0427] | 0.389 ± 0.001 | 0.756 ± 0.091 | -0.3670 [-0.4810, -0.2529] |
| FTP-Patator | 1.000 / 0.999 / 1.000 | 0.999 / 0.999 / 0.999 | +0.0004 [+0.0001, +0.0007] | 0.019 ± 0.002 | 0.140 ± 0.065 | -0.1208 [-0.2005, -0.0410] |
| Normal | 0.999 / 0.992 / 0.996 | 0.999 / 0.994 / 0.997 | -0.0013 [-0.0023, -0.0002] | 0.128 ± 0.030 | 0.086 ± 0.011 | +0.0419 [+0.0079, +0.0760] |
| Portscan | 0.919 / 0.997 / 0.957 | 0.941 / 0.998 / 0.968 | -0.0115 [-0.0219, -0.0010] | 0.007 ± 0.000 | 0.025 ± 0.013 | -0.0183 [-0.0341, -0.0026] |
| SSH-Patator | 1.000 / 0.955 / 0.977 | 1.000 / 0.959 / 0.979 | -0.0019 [-0.0043, +0.0005] | 0.056 ± 0.005 | 0.596 ± 0.281 | -0.5401 [-0.8889, -0.1912] |

## 4. Zero-Day Detection by Family (58 Features & 20 Features)

| Tier | Family | RF Detection | XGBoost Detection | Diff (RF - XGB, 95% CI) |
|---|---|---|---|---|
| 58 | Botnet | 0.9940 ± 0.0135 | 1.0000 ± 0.0000 | -0.0060 [-0.0228, +0.0107] |
| 58 | Heartbleed | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | +0.0000 [+0.0000, +0.0000] |
| 58 | Infiltration | 0.9889 ± 0.0248 | 0.8944 ± 0.2360 | +0.0944 [-0.1678, +0.3567] |
| 58 | Web Attack | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | +0.0000 [+0.0000, +0.0000] |
| 20 | Botnet | 0.9495 ± 0.0358 | 0.7270 ± 0.2869 | +0.2225 [-0.1557, +0.6007] |
| 20 | Heartbleed | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | +0.0000 [+0.0000, +0.0000] |
| 20 | Infiltration | 0.9167 ± 0.0651 | 0.9056 ± 0.0317 | +0.0111 [-0.0912, +0.1134] |
| 20 | Web Attack | 1.0000 ± 0.0000 | 0.9961 ± 0.0053 | +0.0039 [-0.0027, +0.0105] |

## 5. Key Takeaways

1. **Closed-set accuracy & FPR:** XGBoost consistently outperforms Random Forest (`n_estimators=150, max_depth=10`) at 58/40/25/20/15 features by `+0.0007` to `+0.0019` accuracy (5/5 seeds at every tier) and achieves lower Normal FPR (e.g., at 58f: RF `0.0078` vs XGB `0.0056`, diff `+0.0022 [+0.0002, +0.0042]`) and better calibration (58f ECE: `0.0100` vs `0.0049`).
2. **Closed-set Macro F1:** Similar at 58f (`0.9156` vs `0.9208`, diff `-0.0052 [-0.0194, +0.0091]`), lower at 30f (`-0.0133 [-0.0230, -0.0036]`), and slightly higher for RF at 20f/15f (`+0.0150` / `+0.0138`, CI includes 0).
3. **Per-class closed-set trade-offs (58f):** `DoS Slowhttptest` recall is lower for RF (`0.547` vs `0.652`, F1 `0.510` vs `0.564`), while `DoS Slowloris` precision is higher (`0.956` vs `0.901`, F1 `0.804` vs `0.784`). `Portscan` precision is lower for RF (`0.919` vs `0.941`, F1 diff `-0.0115 [-0.0219, -0.0010]`).
4. **Open-set (58f) — overall vs. per-class rejection:** Zero-day detection is virtually identical (`0.9945` vs `0.9957`, diff `-0.0011 [-0.0043, +0.0020]`). Overall known-flow false-Unknown is higher for RF (`0.1048` vs `0.0772`, diff `+0.0276 [+0.0019, +0.0533]`, 4/5 seeds) because RF rejects more `Normal` flows (`0.128` vs `0.086`). However, RF preserves rare attack classes far better under open-set rejection: `SSH-Patator` false-Unknown drops from `0.596` to `0.056`, `DoS Slowloris` from `0.756` to `0.389`, `FTP-Patator` from `0.140` to `0.019`, and `DoS Slowhttptest` from `1.000` to `0.845`.
5. **Open-set collapse threshold:** RF retains strong zero-day detection down to **20 features** (`0.9547 ± 0.0322` vs XGB `0.7693 ± 0.2394`, AUROC `0.9591` vs `0.9348`, 5/5 seeds higher AUROC), before collapsing at 15 features (`0.7074 ± 0.3150`).

Raw CSV tables: `report/paired_vs_xgboost.csv`, `report/per_class_vs_xgboost.csv`, `report/zero_day_families_vs_xgboost.csv`.
