# Confusion matrices: closed set and deployed (open set)

Layout: `<variant>/<model>/closed_set.png` and `<variant>/<model>/open_set.png`. `<model>` is `model.type` of the config that was used (today only `xgboost`; a `random_forest`, `logistic_regression` or `lightgbm` folder appears next to it automatically when that model is run with `pipelines/run_model.py` / `pipelines/make_model_plots.py`; the XGBoost pair comes from its committed checkpoint with `scripts/open_set_confusion.py`, which also reconciles it against the stored reports).

Test split of the corrected CIC-IDS2017 (440,580 known flows, 879 zero-day flows), reference model of seed 42. Rows = true class, counts and row %, class sizes on the row labels. Closed set = every flow is forced into a known class. Open set = deployed rule: low confidence = Unknown, zero-day rows shown separately. The figures are checked against the stored reports (`checks.csv` in `results/experiments/open_set_confusion_v1*/`); full tables are there too.

| variant | what differs | folder |
|---|---|---|
| `current` | 9 classes, original threshold (5% of all validation flows); the frozen reference (`configs/current.yaml`) | `current/xgboost/` |
| `normal5` | 9 classes, threshold calibrated on Normal validation flows, 5% budget | `normal5/xgboost/` |
| `slow_dos` | Slowhttptest + Slowloris merged into "Slow DoS", original threshold | `slow_dos/xgboost/` |
| **`slow_dos_normal5`** | **the default model** (`configs/config.yaml`): merged class and Normal-5% threshold | `slow_dos_normal5/xgboost/` |

The closed-set matrix of two variants with the same model (e.g. `current` and `normal5`) is identical, only the threshold differs; it is kept in each folder so a pair can be read side by side. `results/plots/xgboost/` holds the tier plots of the default model (the frozen 9-class originals are archived in `results/experiments/baseline_9class_plots/`).
Regenerate: `XAI_IDS_CONFIG=configs/<name>.yaml python scripts/open_set_confusion.py` (no config = the default model, `slow_dos_normal5`); it writes the pair into the right folder.
