# Deployed (open-set) confusion matrix of the reference model

## 1. Closed-set performance and deployed performance are two different things (read first)
- **Closed-set** (`figures/confusion_closed_set.png`, accuracy 0.992, macro F1 0.909): every known test flow is forced into one of the 9 known classes. There is no Unknown and no zero-day flow.
- **Deployed / open-set** (this folder): a flow whose max probability is below the frozen threshold (0.999951, the 5% quantile of the validation max probability) is called **Unknown** instead. A known flow called Unknown is not a missed attack (the alert is raised), but it is not correctly classified either; a Normal flow called Unknown is a false alarm.
- The rows are the true labels, so the 9 known rows can be read against the closed-set matrix (rejected flows are the only difference, section 4), and the 4 zero-day rows are a separate evaluation view: for them **Unknown is the good cell** and any known class is a miss.

Limits: one model (seed 42, the committed reference checkpoint). Rejection rates of the small classes vary a lot between seeds (last column of section 2, 5-seed mean of the same rule); zero-day families are from the same lab and capture as the training data; **Unknown means 'unlike the known classes', not 'confirmed malicious'** (40,752 of the 41,631 Unknown calls here, 97.9%, are known test flows).

## 2. Known test flows: where each class goes (counts in `confusion_open_known_counts.csv`, row shares in `..._rownorm.csv`, figure `figures/open_set_confusion.png`)

| class | support | assigned_correct | assigned_other_known_class | rejected_as_Unknown | rejection_rate | closed_set_recall | open_set_recall | rejection_rate_5_seed_mean |
|---|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 22042 | 0 | 793 | 0.0347 | 0.9982 | 0.9653 | 0.0276 |
| DoS GoldenEye | 1817 | 1090 | 0 | 727 | 0.4001 | 0.9967 | 0.5999 | 0.3574 |
| DoS Hulk | 38033 | 36976 | 0 | 1057 | 0.0278 | 0.9999 | 0.9722 | 0.0191 |
| DoS Slowhttptest | 418 | 0 | 0 | 418 | 1 | 0.5 | 0 | 1 |
| DoS Slowloris | 927 | 125 | 0 | 802 | 0.8652 | 0.6947 | 0.1348 | 0.7558 |
| FTP-Patator | 954 | 761 | 0 | 193 | 0.2023 | 1 | 0.7977 | 0.1398 |
| Normal | 344301 | 308732 | 1 | 35568 | 0.1033 | 0.9918 | 0.8967 | 0.0859 |
| Portscan | 30584 | 30101 | 0 | 483 | 0.0158 | 0.9977 | 0.9842 | 0.0251 |
| SSH-Patator | 711 | 0 | 0 | 711 | 1 | 0.9648 | 0 | 0.5958 |

`assigned_other_known_class` = called a different known class; `rejection_rate` = share called Unknown; `closed_set_recall` = recall without rejection; `open_set_recall` = recall with rejection (a rejected flow counts as wrong).

## 3. Zero-day families (separate view: `confusion_open_zero_day_counts.csv`)

| family | n | rejected_as_Unknown (detected) | assigned_a_known_class (missed) | detection_rate | most_common_known_class_when_missed |
|---|---|---|---|---|---|
| Botnet | 729 | 729 | 0 | 1 | - |
| Heartbleed | 11 | 11 | 0 | 1 | - |
| Infiltration | 36 | 36 | 0 | 1 | - |
| Web Attack | 103 | 103 | 0 | 1 | - |

Where the zero-day flows go, by predicted column (counts):

| true | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Normal | Portscan | SSH-Patator | Unknown |
|---|---|---|---|---|---|---|---|---|---|---|
| Botnet | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 729 |
| Heartbleed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| Infiltration | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 36 |
| Web Attack | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 103 |

## 4. Reconciliation (`checks.csv`)

| check | result | detail |
|---|---|---|
| known test flows: counts sum to the evaluated flows | PASS | 440580 = 440580 test flows |
| zero-day flows: counts sum to the zero-day set | PASS | 879 = 879 zero-day flows; families ['Botnet', 'Heartbleed', 'Infiltration', 'Web Attack'] |
| axes: rows = known classes, columns = known classes + Unknown last, same sorted order as the encoder | PASS | ['DDoS', 'DoS GoldenEye', 'DoS Hulk', 'DoS Slowhttptest', 'DoS Slowloris', 'FTP-Patator', 'Normal', 'Portscan', 'SSH-Patator', 'Unknown'] |
| row sums = class support in the test frame | PASS | [22835, 1817, 38033, 418, 927, 954, 344301, 30584, 711] |
| column sums = number of flows called each class / Unknown (recomputed separately) | PASS | [22042, 1090, 36976, 0, 125, 761, 308732, 30102, 0, 40752] |
| closed-set matrix = open-set matrix + the rejected flows put back in their argmax class | PASS | 0 differing cells of 81 |
| closed-set matrix of the checkpoint = the pilot's stored seed-42 matrix (feature_reduction_v1/confusion_long.csv) | PASS | 0 differing cells of 81 |
| stored per-flow predictions (pilot refit): same true labels | PASS | 440580 flows |
| stored per-flow predictions: same argmax class | PASS | 0 flows differ |
| stored per-flow predictions: same open-set decision (float32 probabilities near the threshold may flip a flow) | PASS | 0 of 440580 flows differ |
| threshold = frozen open_set_58.json = reference_model.json = open_set_thresholds_v1 (seed 42, 5%) | PASS | 0.9999508858 vs 0.999951 |
| per-class rejection rate = reference_model.json false_unknown_by_class | PASS | {'DDoS': 0.0347, 'DoS GoldenEye': 0.4001, 'DoS Hulk': 0.0278, 'DoS Slowhttptest': 1.0, 'DoS Slowloris': 0.8652, 'FTP-Patator': 0.2023, 'Normal': 0.103 |
| per-class rejection rate = open_set_thresholds_v1/per_class.csv (seed 42) | PASS | max difference < 1e-6 |
| overall false-Unknown on known test flows = overall.csv | PASS | 40752 of 440580 = 0.092496 |
| open-set accuracy (rejection counts as wrong) = overall.csv | PASS | 0.907501 |
| zero-day detection (overall and per family) = overall.csv and reference_model.json | PASS | 879 of 879; {'Botnet': 1.0, 'Heartbleed': 1.0, 'Infiltration': 1.0, 'Web Attack': 1.0} |
| precision of Unknown (zero-day rejected / all rejected) = overall.csv | PASS | 879 / (40752 + 879) = 0.021114 |
| per-class open recall = per_class.csv (seed 42) | PASS | max difference < 1e-4 |
| per-class open precision (known test flows only) = per_class.csv (seed 42) | PASS | max difference < 1e-4 |

No retraining, threshold tuning or model change: the model, preprocessor and threshold are the committed checkpoint files, verified by SHA-256 against `handoff/checkpoints/reference_model.json` before use.
