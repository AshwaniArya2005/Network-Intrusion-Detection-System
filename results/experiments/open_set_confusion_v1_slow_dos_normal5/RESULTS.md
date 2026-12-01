# Deployed (open-set) confusion matrix of the reference model

## 1. Closed-set performance and deployed performance are two different things (read first)
- **Closed-set** (`figures/confusion_closed_set.png`, accuracy 0.993, macro F1 0.980): every known test flow is forced into one of the 8 known classes. There is no Unknown and no zero-day flow.
- **Deployed / open-set** (this folder): a flow whose max probability is below the frozen threshold (0.999895, the 5% quantile of the validation max probability) is called **Unknown** instead. A known flow called Unknown is not a missed attack (the alert is raised), but it is not correctly classified either; a Normal flow called Unknown is a false alarm.
- The rows are the true labels, so the 8 known rows can be read against the closed-set matrix (rejected flows are the only difference, section 4), and the 4 zero-day rows are a separate evaluation view: for them **Unknown is the good cell** and any known class is a miss.

Limits: one model (seed 42, the committed reference checkpoint). Rejection rates of the small classes vary a lot between seeds (last column of section 2, 5-seed mean of the same rule); zero-day families are from the same lab and capture as the training data; **Unknown means 'unlike the known classes', not 'confirmed malicious'** (22,310 of the 23,188 Unknown calls here, 96.2%, are known test flows).

## 2. Known test flows: where each class goes (counts in `confusion_open_known_counts.csv`, row shares in `..._rownorm.csv`, figure `figures/open_set_confusion.png`)

| class | support | assigned_correct | assigned_other_known_class | rejected_as_Unknown | rejection_rate | closed_set_recall | open_set_recall |
|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 22718 | 0 | 117 | 0.0051 | 0.9982 | 0.9949 |
| DoS GoldenEye | 1817 | 1446 | 0 | 371 | 0.2042 | 0.9967 | 0.7958 |
| DoS Hulk | 38033 | 37731 | 0 | 302 | 0.0079 | 0.9999 | 0.9921 |
| FTP-Patator | 954 | 942 | 0 | 12 | 0.0126 | 1 | 0.9874 |
| Normal | 344301 | 323000 | 893 | 20408 | 0.0593 | 0.9915 | 0.9381 |
| Portscan | 30584 | 30291 | 0 | 293 | 0.0096 | 0.9977 | 0.9904 |
| SSH-Patator | 711 | 678 | 0 | 33 | 0.0464 | 0.9536 | 0.9536 |
| Slow DoS | 1345 | 571 | 0 | 774 | 0.5755 | 0.8669 | 0.4245 |

`assigned_other_known_class` = called a different known class; `rejection_rate` = share called Unknown; `closed_set_recall` = recall without rejection; `open_set_recall` = recall with rejection (a rejected flow counts as wrong).

## 3. Zero-day families (separate view: `confusion_open_zero_day_counts.csv`)

| family | n | rejected_as_Unknown (detected) | assigned_a_known_class (missed) | detection_rate | most_common_known_class_when_missed |
|---|---|---|---|---|---|
| Botnet | 729 | 729 | 0 | 1 | - |
| Heartbleed | 11 | 11 | 0 | 1 | - |
| Infiltration | 36 | 35 | 1 | 0.9722 | Normal |
| Web Attack | 103 | 103 | 0 | 1 | - |

Where the zero-day flows go, by predicted column (counts):

| true | DDoS | DoS GoldenEye | DoS Hulk | FTP-Patator | Normal | Portscan | SSH-Patator | Slow DoS | Unknown |
|---|---|---|---|---|---|---|---|---|---|
| Botnet | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 729 |
| Heartbleed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| Infiltration | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 35 |
| Web Attack | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 103 |

## 4. Reconciliation (`checks.csv`)

| check | result | detail |
|---|---|---|
| known test flows: counts sum to the evaluated flows | PASS | 440580 = 440580 test flows |
| zero-day flows: counts sum to the zero-day set | PASS | 879 = 879 zero-day flows; families ['Botnet', 'Heartbleed', 'Infiltration', 'Web Attack'] |
| axes: rows = known classes, columns = known classes + Unknown last, same sorted order as the encoder | PASS | ['DDoS', 'DoS GoldenEye', 'DoS Hulk', 'FTP-Patator', 'Normal', 'Portscan', 'SSH-Patator', 'Slow DoS', 'Unknown'] |
| row sums = class support in the test frame | PASS | [22835, 1817, 38033, 954, 344301, 30584, 711, 1345] |
| column sums = number of flows called each class / Unknown (recomputed separately) | PASS | [22718, 1446, 37731, 942, 323000, 31184, 678, 571, 22310] |
| closed-set matrix = open-set matrix + the rejected flows put back in their argmax class | PASS | 0 differing cells of 81 |
| threshold = the record's frozen open-set threshold | PASS | 0.9998953938 |
| per-class rejection rate = the record's false_unknown_by_class | PASS | {'DDoS': 0.0051, 'DoS GoldenEye': 0.2042, 'DoS Hulk': 0.0079, 'FTP-Patator': 0.0126, 'Normal': 0.0593, 'Portscan': 0.0096, 'SSH-Patator': 0.0464, 'Slo |
| overall false-Unknown on known test flows = the record's | PASS | 22310 of 440580 |
| zero-day detection = the record's unknown_detection_rate | PASS | 878 of 879 |

No retraining, threshold tuning or model change: the model, preprocessor and threshold are the committed checkpoint files, verified by SHA-256 against `handoff/checkpoints/reference_model.json` before use.
