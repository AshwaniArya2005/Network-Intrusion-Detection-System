# Reference model files

| File | Content |
|---|---|
| `feature_lists.json` | the 83-feature pool, the 58 ranked decorrelated features (arm A of the feature-reduction study), the tiers 58/40/30/25/20/15 (first N of the ranking), and the 25 features dropped by decorrelation with the kept twin and |r| |
| `class_mapping.json` | the nine known classes in probability-column order (alphabetical), the Normal class, and the four zero-day families |
| `config_snapshot.yaml`, `feature_sets_snapshot.yaml` | the configuration the stored results were produced with (copies of `configs/config.yaml` and `configs/feature_sets.yaml`; refreshed in Phase 2, which only removed unused UNSW-era keys: no setting of the stored results changed); diff against the live files before trusting a comparison |

| `reference_slow_dos_normal5/` + `reference_model_slow_dos_normal5.json` | **the default model** (merged slow_dos scheme, threshold calibrated on Normal flows, 5% budget; XGBoost, seed 42, 58 features), what `configs/config.yaml` selects. Same file kinds as below with the suffix `_slow_dos_normal5`; also marked `binary` |
| `reference/` | **the frozen 9-class reference model** (`XAI_IDS_CONFIG=configs/current.yaml`) (XGBoost, seed 42, 58 features): model, preprocessor (joblib pickle), open-set threshold, temperature calibration, class reference (4 MB). Marked `binary` in `.gitattributes` so the SHA-256 survives checkout on any OS |
| `reference_model.json` | SHA-256 of each file, versions, commit, and the numbers the checkpoint reproduces from the pilot (including per-class false-Unknown rates) |

Install into `models_saved/xgboost/` and verify with `python scripts/make_reference_checkpoint.py --check` for the default model, or with `XAI_IDS_CONFIG=configs/current.yaml` for the frozen 9-class one (details: MODEL_CARD.md section 5). The studies themselves store metrics, not weights; the script retrains the reference model in about 3 minutes.

Source of the feature lists: `results/experiments/feature_reduction_v1/rankings/` (ranking seed 42, 305,404 training rows, class-balanced sample of up to 2,000 flows per class). Regenerate and compare: `python pipelines/run_feature_reduction_study.py --step rank --out-dir results/experiments/repro`.
