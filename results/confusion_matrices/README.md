# Confusion matrices: closed set and deployed (open set)

Layout: `<variant>/<model>/closed_set.png` and `<variant>/<model>/open_set.png`. `<model>` is `model.type` of the config that was used (today only `xgboost`; a `random_forest` or `logistic_regression` folder appears next to it when that model is run with `scripts/open_set_confusion.py`).

Test split of the corrected CIC-IDS2017 (440,580 known flows, 879 zero-day flows), reference model of seed 42. Rows = true class, counts and row %, class sizes on the row labels. Closed set = every flow is forced into a known class. Open set = deployed rule: low confidence = Unknown, zero-day rows shown separately. The figures are checked against the stored reports (`checks.csv` in `results/experiments/open_set_confusion_v1*/`); full tables are there too.

| variant | what differs | folder |
|---|---|---|
| `default` | 9 classes, original threshold (5% of all validation flows); the frozen reference | `default/xgboost/` |
| `normal5` | same model, threshold calibrated on Normal validation flows, 5% budget | `normal5/xgboost/` |
| `slow_dos` | Slowhttptest + Slowloris merged into "Slow DoS", original threshold | `slow_dos/xgboost/` |
| `slow_dos_normal5` | merged class and Normal-5% threshold | `slow_dos_normal5/xgboost/` |

The closed-set matrix of a threshold variant equals the default's (same model, only the threshold differs); it is kept in each folder so a pair can be read side by side. The frozen baseline plots stay in `results/plots/`.
Regenerate: `XAI_IDS_CONFIG=configs/<name>.yaml python scripts/open_set_confusion.py` (no config = default); it writes the pair into the right folder.
