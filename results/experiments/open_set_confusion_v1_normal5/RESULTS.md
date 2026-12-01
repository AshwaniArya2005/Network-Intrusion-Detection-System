# Deployed (open-set) confusion matrix of the reference model

## 1. Closed-set performance and deployed performance are two different things (read first)
- **Closed-set** (`figures/confusion_closed_set.png`, accuracy 0.992, macro F1 0.909): every known test flow is forced into one of the 9 known classes. There is no Unknown and no zero-day flow.
- **Deployed / open-set** (this folder): a flow whose max probability is below the frozen threshold (0.999884, the 5% quantile of the validation max probability) is called **Unknown** instead. A known flow called Unknown is not a missed attack (the alert is raised), but it is not correctly classified either; a Normal flow called Unknown is a false alarm.
- The rows are the true labels, so the 9 known rows can be read against the closed-set matrix (rejected flows are the only difference, section 4), and the 4 zero-day rows are a separate evaluation view: for them **Unknown is the good cell** and any known class is a miss.

Limits: one model (seed 42, the committed reference checkpoint). Rejection rates of the small classes vary a lot between seeds (last column of section 2, 5-seed mean of the same rule); zero-day families are from the same lab and capture as the training data; **Unknown means 'unlike the known classes', not 'confirmed malicious'** (23,094 of the 23,971 Unknown calls here, 96.3%, are known test flows).

## 2. Known test flows: where each class goes (counts in `confusion_open_known_counts.csv`, row shares in `..._rownorm.csv`, figure `figures/open_set_confusion.png`)

| class | support | assigned_correct | assigned_other_known_class | rejected_as_Unknown | rejection_rate | closed_set_recall | open_set_recall |
|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 22702 | 0 | 133 | 0.0058 | 0.9982 | 0.9942 |
| DoS GoldenEye | 1817 | 1460 | 0 | 357 | 0.1965 | 0.9967 | 0.8035 |
| DoS Hulk | 38033 | 37849 | 0 | 184 | 0.0048 | 0.9999 | 0.9952 |
| DoS Slowhttptest | 418 | 66 | 0 | 352 | 0.8421 | 0.5 | 0.1579 |
| DoS Slowloris | 927 | 455 | 0 | 472 | 0.5092 | 0.6947 | 0.4908 |
| FTP-Patator | 954 | 942 | 0 | 12 | 0.0126 | 1 | 0.9874 |
| Normal | 344301 | 322893 | 134 | 21274 | 0.0618 | 0.9918 | 0.9378 |
| Portscan | 30584 | 30307 | 0 | 277 | 0.0091 | 0.9977 | 0.9909 |
| SSH-Patator | 711 | 678 | 0 | 33 | 0.0464 | 0.9648 | 0.9536 |

`assigned_other_known_class` = called a different known class; `rejection_rate` = share called Unknown; `closed_set_recall` = recall without rejection; `open_set_recall` = recall with rejection (a rejected flow counts as wrong).

## 3. Zero-day families (separate view: `confusion_open_zero_day_counts.csv`)

| family | n | rejected_as_Unknown (detected) | assigned_a_known_class (missed) | detection_rate | most_common_known_class_when_missed |
|---|---|---|---|---|---|
| Botnet | 729 | 727 | 2 | 0.9973 | Normal |
| Heartbleed | 11 | 11 | 0 | 1 | - |
| Infiltration | 36 | 36 | 0 | 1 | - |
| Web Attack | 103 | 103 | 0 | 1 | - |

Where the zero-day flows go, by predicted column (counts):

| true | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Normal | Portscan | SSH-Patator | Unknown |
|---|---|---|---|---|---|---|---|---|---|---|
| Botnet | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 727 |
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
| column sums = number of flows called each class / Unknown (recomputed separately) | PASS | [22702, 1460, 37849, 66, 455, 942, 322893, 30441, 678, 23094] |
| closed-set matrix = open-set matrix + the rejected flows put back in their argmax class | PASS | 0 differing cells of 81 |
| threshold = the record's frozen open-set threshold | PASS | 0.9998843670 |
| per-class rejection rate = the record's false_unknown_by_class | PASS | {'DDoS': 0.0058, 'DoS GoldenEye': 0.1965, 'DoS Hulk': 0.0048, 'DoS Slowhttptest': 0.8421, 'DoS Slowloris': 0.5092, 'FTP-Patator': 0.0126, 'Normal': 0. |
| overall false-Unknown on known test flows = the record's | PASS | 23094 of 440580 |
| zero-day detection = the record's unknown_detection_rate | PASS | 877 of 879 |

No retraining, threshold tuning or model change: the model, preprocessor and threshold are the committed checkpoint files, verified by SHA-256 against `handoff/checkpoints/reference_model.json` before use.
