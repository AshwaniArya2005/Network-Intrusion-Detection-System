# Deployed (open-set) confusion matrix of the reference model

## 1. Closed-set performance and deployed performance are two different things (read first)
- **Closed-set** (`figures/confusion_closed_set.png`, accuracy 0.993, macro F1 0.980): every known test flow is forced into one of the 8 known classes. There is no Unknown and no zero-day flow.
- **Deployed / open-set** (this folder): a flow whose max probability is below the frozen threshold (0.999955, the 5% quantile of the validation max probability) is called **Unknown** instead. A known flow called Unknown is not a missed attack (the alert is raised), but it is not correctly classified either; a Normal flow called Unknown is a false alarm.
- The rows are the true labels, so the 8 known rows can be read against the closed-set matrix (rejected flows are the only difference, section 4), and the 4 zero-day rows are a separate evaluation view: for them **Unknown is the good cell** and any known class is a miss.

Limits: one model (seed 42, the committed reference checkpoint). Rejection rates of the small classes vary a lot between seeds (last column of section 2, 5-seed mean of the same rule); zero-day families are from the same lab and capture as the training data; **Unknown means 'unlike the known classes', not 'confirmed malicious'** (39,646 of the 40,525 Unknown calls here, 97.8%, are known test flows).

## 2. Known test flows: where each class goes (counts in `confusion_open_known_counts.csv`, row shares in `..._rownorm.csv`, figure `figures/open_set_confusion.png`)

| class | support | assigned_correct | assigned_other_known_class | rejected_as_Unknown | rejection_rate | closed_set_recall | open_set_recall |
|---|---|---|---|---|---|---|---|
| DDoS | 22835 | 22248 | 0 | 587 | 0.0257 | 0.9982 | 0.9743 |
| DoS GoldenEye | 1817 | 1114 | 0 | 703 | 0.3869 | 0.9967 | 0.6131 |
| DoS Hulk | 38033 | 36439 | 0 | 1594 | 0.0419 | 0.9999 | 0.9581 |
| FTP-Patator | 954 | 798 | 0 | 156 | 0.1635 | 1 | 0.8365 |
| Normal | 344301 | 309853 | 103 | 34345 | 0.0998 | 0.9915 | 0.8999 |
| Portscan | 30584 | 29986 | 0 | 598 | 0.0196 | 0.9977 | 0.9804 |
| SSH-Patator | 711 | 0 | 0 | 711 | 1 | 0.9536 | 0 |
| Slow DoS | 1345 | 393 | 0 | 952 | 0.7078 | 0.8669 | 0.2922 |

`assigned_other_known_class` = called a different known class; `rejection_rate` = share called Unknown; `closed_set_recall` = recall without rejection; `open_set_recall` = recall with rejection (a rejected flow counts as wrong).

## 3. Zero-day families (separate view: `confusion_open_zero_day_counts.csv`)

| family | n | rejected_as_Unknown (detected) | assigned_a_known_class (missed) | detection_rate | most_common_known_class_when_missed |
|---|---|---|---|---|---|
| Botnet | 729 | 729 | 0 | 1 | - |
| Heartbleed | 11 | 11 | 0 | 1 | - |
| Infiltration | 36 | 36 | 0 | 1 | - |
| Web Attack | 103 | 103 | 0 | 1 | - |

Where the zero-day flows go, by predicted column (counts):

| true | DDoS | DoS GoldenEye | DoS Hulk | FTP-Patator | Normal | Portscan | SSH-Patator | Slow DoS | Unknown |
|---|---|---|---|---|---|---|---|---|---|
| Botnet | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 729 |
| Heartbleed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| Infiltration | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 36 |
| Web Attack | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 103 |

## 4. Reconciliation (`checks.csv`)

| check | result | detail |
|---|---|---|
| known test flows: counts sum to the evaluated flows | PASS | 440580 = 440580 test flows |
| zero-day flows: counts sum to the zero-day set | PASS | 879 = 879 zero-day flows; families ['Botnet', 'Heartbleed', 'Infiltration', 'Web Attack'] |
| axes: rows = known classes, columns = known classes + Unknown last, same sorted order as the encoder | PASS | ['DDoS', 'DoS GoldenEye', 'DoS Hulk', 'FTP-Patator', 'Normal', 'Portscan', 'SSH-Patator', 'Slow DoS', 'Unknown'] |
| row sums = class support in the test frame | PASS | [22835, 1817, 38033, 954, 344301, 30584, 711, 1345] |
| column sums = number of flows called each class / Unknown (recomputed separately) | PASS | [22248, 1114, 36439, 798, 309853, 30089, 0, 393, 39646] |
| closed-set matrix = open-set matrix + the rejected flows put back in their argmax class | PASS | 0 differing cells of 81 |
| threshold = the record's frozen open-set threshold | PASS | 0.9999545813 |
| per-class rejection rate = the record's false_unknown_by_class | PASS | {'DDoS': 0.0257, 'DoS GoldenEye': 0.3869, 'DoS Hulk': 0.0419, 'FTP-Patator': 0.1635, 'Normal': 0.0998, 'Portscan': 0.0196, 'SSH-Patator': 1.0, 'Slow D |
| overall false-Unknown on known test flows = the record's | PASS | 39646 of 440580 |
| zero-day detection = the record's unknown_detection_rate | PASS | 879 of 879 |

No retraining, threshold tuning or model change: the model, preprocessor and threshold are the committed checkpoint files, verified by SHA-256 against `handoff/checkpoints/reference_model.json` before use.
