# Narrative study Step 1: classic against class-relative narratives (test flows, 5 seeds, mean +/- std)

## 58f

| metric | classic | class-relative |
|---|---|---|
| narratives | 252 +/- 19 | 252 +/- 19 |
| cited numeric features read "typical" | 0.344 +/- 0.032 | 0.000 +/- 0.000 |
| features cited per narrative | 4.736 +/- 0.018 | 3.109 +/- 0.155 |
| numeric features cited per narrative | 4.736 +/- 0.018 | 3.109 +/- 0.155 |
| narratives citing no numeric feature | 0.000 +/- 0.000 | 0.002 +/- 0.004 |
| (a) cited features are positive top-5 SHAP features | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| (b) cue exact vs training z-score | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| (c) categorical named | n/a | n/a |
| (d) action matches the label | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| (e) no false statement about the label | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| (f) cue direction agrees with the SHAP trend | 0.827 +/- 0.036 | 0.827 +/- 0.036 |
| (g) clauses equal an independent computation | n/a | 1.000 +/- 0.000 |
| calibrated number = temperature-scaled probability | n/a | 1.000 +/- 0.000 |

### 58f per predicted class

| predicted class (stratum) | flows per seed | "typical" share: classic -> class-relative | features cited: classic -> class-relative | (f): classic -> class-relative |
|---|---|---|---|---|
| DDoS | 25 | 0.201 +/- 0.001 -> 0.000 +/- 0.000 | 4.984 +/- 0.036 -> 3.984 +/- 0.036 | 0.749 +/- 0.002 -> 0.749 +/- 0.002 |
| DoS GoldenEye | 25 | 0.511 +/- 0.091 -> 0.000 +/- 0.000 | 4.944 +/- 0.046 -> 2.416 +/- 0.450 | 0.484 +/- 0.122 -> 0.484 +/- 0.122 |
| DoS Hulk | 25 | 0.466 +/- 0.015 -> 0.000 +/- 0.000 | 4.904 +/- 0.061 -> 2.616 +/- 0.061 | 1.000 +/- 0.000 -> 1.000 +/- 0.000 |
| DoS Slowloris | 25 | 0.200 +/- 0.000 -> 0.000 +/- 0.000 | 5.000 +/- 0.000 -> 4.000 +/- 0.000 | 0.912 +/- 0.122 -> 0.912 +/- 0.122 |
| FP-Normal | 8 | 0.349 +/- 0.099 -> 0.000 +/- 0.000 | 4.992 +/- 0.017 -> 3.250 +/- 0.500 | 1.000 +/- 0.000 -> 1.000 +/- 0.000 |
| FTP-Patator | 25 | 0.200 +/- 0.130 -> 0.000 +/- 0.000 | 5.000 +/- 0.000 -> 4.000 +/- 0.652 | 0.425 +/- 0.116 -> 0.425 +/- 0.116 |
| Normal | 25 | 0.387 +/- 0.042 -> 0.000 +/- 0.000 | 4.712 +/- 0.072 -> 2.888 +/- 0.173 | 0.978 +/- 0.016 -> 0.978 +/- 0.016 |
| Portscan | 25 | 0.497 +/- 0.036 -> 0.000 +/- 0.000 | 4.968 +/- 0.033 -> 2.496 +/- 0.161 | 1.000 +/- 0.000 -> 1.000 +/- 0.000 |
| SSH-Patator | 25 | 0.150 +/- 0.100 -> 0.000 +/- 0.000 | 5.000 +/- 0.000 -> 4.250 +/- 0.500 | 1.000 +/- 0.000 -> 1.000 +/- 0.000 |
| Unknown | 50 | 0.399 +/- 0.029 -> 0.000 +/- 0.000 | 3.920 +/- 0.111 -> 2.356 +/- 0.130 | 0.895 +/- 0.047 -> 0.895 +/- 0.047 |

## Calibration (temperature fitted on block-grouped validation; ECE of the known official-test flows, 15 bins)

| pool | temperature | ECE raw | ECE calibrated |
|---|---|---|---|
| 58f | 1.09 +/- 0.33 | 0.005 +/- 0.002 | 0.004 +/- 0.002 |

## Failures

| style | f_direction |
|---|---|
| class_relative | 662 |
| classic | 662 |

Failures other than the cue-direction check (f): 0.
