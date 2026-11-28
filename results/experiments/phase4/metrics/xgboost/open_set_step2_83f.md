# Open-set study Step 2: leave-one-attack-class-out (XGBoost, temporal split, threshold at 5% false-Unknown on block-grouped known validation, mean +/- std over 5 seeds)

Each known attack class is held out in turn (never trained on; the other zero-day families are excluded from the run); `best` = the pool's pseudo-unknown-selected score, compared with `msp`. 'Slow-DoS family (all three)' holds out the whole family as a unit. `exact twin share` = share of the class's flows with an identical feature vector among the known flows.

## 83f  (best score: margin)

| held-out class | flows | exact twin share | score | AUROC | detection @5% | flagged or called attack | false-Unknown test |
|---|---|---|---|---|---|---|---|
| DoS Hulk | 138033 | 0.00 | msp | 0.997 +/- 0.002 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.071 +/- 0.013 |
| DoS Hulk | 138033 | 0.00 | margin | 0.997 +/- 0.002 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.075 +/- 0.017 |
| DoS GoldenEye | 7492 | 0.00 | msp | 0.994 +/- 0.002 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.072 +/- 0.023 |
| DoS GoldenEye | 7492 | 0.00 | margin | 0.994 +/- 0.002 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.074 +/- 0.022 |
| DoS Slowloris | 3821 | 0.00 | msp | 0.997 +/- 0.001 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.067 +/- 0.015 |
| DoS Slowloris | 3821 | 0.00 | margin | 0.996 +/- 0.001 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.068 +/- 0.015 |
| DoS Slowhttptest | 1723 | 0.00 | msp | 0.993 +/- 0.001 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.078 +/- 0.013 |
| DoS Slowhttptest | 1723 | 0.00 | margin | 0.993 +/- 0.001 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.081 +/- 0.013 |
| DDoS | 94193 | 0.00 | msp | 0.994 +/- 0.009 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.072 +/- 0.014 |
| DDoS | 94193 | 0.00 | margin | 0.994 +/- 0.009 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.073 +/- 0.013 |
| Portscan | 126157 | 0.00 | msp | 0.928 +/- 0.021 | 0.509 +/- 0.272 | 0.509 +/- 0.272 | 0.060 +/- 0.025 |
| Portscan | 126157 | 0.00 | margin | 0.930 +/- 0.019 | 0.512 +/- 0.272 | 0.512 +/- 0.272 | 0.062 +/- 0.026 |
| FTP-Patator | 3933 | 0.00 | msp | 0.992 +/- 0.002 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.065 +/- 0.015 |
| FTP-Patator | 3933 | 0.00 | margin | 0.992 +/- 0.002 | 1.000 +/- 0.000 | 1.000 +/- 0.000 | 0.066 +/- 0.014 |
| SSH-Patator | 2931 | 0.00 | msp | 0.957 +/- 0.017 | 0.838 +/- 0.361 | 0.838 +/- 0.361 | 0.075 +/- 0.019 |
| SSH-Patator | 2931 | 0.00 | margin | 0.952 +/- 0.021 | 0.805 +/- 0.351 | 0.805 +/- 0.351 | 0.077 +/- 0.020 |
| Slow-DoS family (all three) | 13036 | 0.00 | msp | 0.986 +/- 0.001 | 0.998 +/- 0.002 | 0.999 +/- 0.002 | 0.086 +/- 0.015 |
| Slow-DoS family (all three) | 13036 | 0.00 | margin | 0.986 +/- 0.001 | 0.999 +/- 0.001 | 1.000 +/- 0.001 | 0.088 +/- 0.015 |
| **mean over the single classes** | | | margin | 0.981 | 0.915 | 0.915 | 0.072 |
| **worst class by AUROC (Portscan)** | | | margin | 0.930 | 0.512 | 0.512 | 0.062 |
| **mean over the single classes** | | | msp | 0.982 | 0.918 | 0.918 | 0.070 |
| **worst class by AUROC (Portscan)** | | | msp | 0.928 | 0.509 | 0.509 | 0.060 |

