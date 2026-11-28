# Open-set study Step 1: open-set scoring functions (XGBoost, temporal split, block-grouped validation, threshold at 5% false-Unknown, mean +/- std over 5 seeds)

Zero-day = Botnet, Heartbleed, Infiltration, Web Attack together (`data.unknown_attack_categories`; they are never trained on). Threshold fixed on the known THRESHOLD half of the validation flows; `false-Unknown cal half` is the held-out validation half, `false-Unknown test` the known test flows (the gap to 5% is the cost of the shift). `chosen` = candidates after the rule choice; `*` = best on pseudo-unknown validation (used downstream), `+` = best on the real zero-day AUROC (reported only). Pseudo-unknown AUROC = validation flows of Portscan / DDoS held out of an inner model.

## 83f  (rules chosen on validation: {'msp': 'max', 'entropy': 'max', 'margin': 'max', 'conformal': 'max'}; best: **margin**)

| score | chosen | unknown AUROC | detection @5% | flagged or called attack | det. Botnet | det. Heartbleed | det. Infiltration | det. Web Attack | false-Unknown thr half | cal half | test | pseudo-unknown AUROC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| msp | yes | 0.991 +/- 0.001 | 1.000 +/- 0.001 | 1.000 +/- 0.001 | 1.000 | 1.000 | 0.989 | 1.000 | 0.050 +/- 0.000 | 0.066 +/- 0.020 | 0.088 +/- 0.017 | 0.953 |
| entropy+ | yes | 0.991 +/- 0.001 | 1.000 +/- 0.001 | 1.000 +/- 0.001 | 1.000 | 1.000 | 0.989 | 1.000 | 0.050 +/- 0.000 | 0.065 +/- 0.019 | 0.087 +/- 0.017 | 0.951 |
| margin* | yes | 0.991 +/- 0.001 | 1.000 +/- 0.001 | 1.000 +/- 0.001 | 1.000 | 1.000 | 0.989 | 1.000 | 0.050 +/- 0.000 | 0.067 +/- 0.020 | 0.092 +/- 0.017 | 0.957 |
| conformal | yes | 0.985 +/- 0.002 | 0.794 +/- 0.444 | 0.794 +/- 0.444 | 0.798 | 0.800 | 0.711 | 0.794 | 0.040 +/- 0.022 | 0.034 +/- 0.021 | 0.044 +/- 0.026 | 0.935 |
| iforest | yes | 0.534 +/- 0.010 | 0.201 +/- 0.000 | 0.202 +/- 0.001 | 0.060 | 1.000 | 0.917 | 0.864 | 0.050 +/- 0.000 | 0.068 +/- 0.026 | 0.057 +/- 0.006 | 0.539 |
| iforest+msp:mean | no | 0.803 +/- 0.029 | 0.202 +/- 0.001 | 0.203 +/- 0.001 | 0.060 | 1.000 | 0.933 | 0.866 | 0.050 +/- 0.000 | 0.073 +/- 0.025 | 0.043 +/- 0.006 | 0.804 |
| iforest+msp:max | yes | 0.989 +/- 0.002 | 0.999 +/- 0.001 | 0.999 +/- 0.001 | 0.999 | 1.000 | 0.983 | 1.000 | 0.050 +/- 0.000 | 0.068 +/- 0.029 | 0.094 +/- 0.015 | 0.925 |
| iforest+entropy:mean | no | 0.803 +/- 0.029 | 0.202 +/- 0.001 | 0.203 +/- 0.001 | 0.060 | 1.000 | 0.933 | 0.866 | 0.050 +/- 0.000 | 0.074 +/- 0.025 | 0.043 +/- 0.006 | 0.802 |
| iforest+entropy:max | yes | 0.989 +/- 0.002 | 0.999 +/- 0.001 | 0.999 +/- 0.001 | 0.999 | 1.000 | 0.983 | 1.000 | 0.050 +/- 0.000 | 0.068 +/- 0.029 | 0.093 +/- 0.015 | 0.922 |
| iforest+margin:mean | no | 0.807 +/- 0.031 | 0.202 +/- 0.001 | 0.203 +/- 0.001 | 0.060 | 1.000 | 0.933 | 0.866 | 0.050 +/- 0.000 | 0.072 +/- 0.025 | 0.047 +/- 0.007 | 0.812 |
| iforest+margin:max | yes | 0.989 +/- 0.002 | 0.999 +/- 0.001 | 0.999 +/- 0.001 | 1.000 | 1.000 | 0.983 | 1.000 | 0.050 +/- 0.000 | 0.069 +/- 0.029 | 0.095 +/- 0.015 | 0.931 |
| iforest+conformal:mean | no | 0.811 +/- 0.026 | 0.202 +/- 0.001 | 0.203 +/- 0.001 | 0.060 | 1.000 | 0.933 | 0.866 | 0.050 +/- 0.000 | 0.052 +/- 0.018 | 0.048 +/- 0.008 | 0.809 |
| iforest+conformal:max | yes | 0.984 +/- 0.002 | 0.786 +/- 0.440 | 0.786 +/- 0.440 | 0.787 | 0.800 | 0.744 | 0.792 | 0.040 +/- 0.022 | 0.046 +/- 0.027 | 0.059 +/- 0.035 | 0.911 |

