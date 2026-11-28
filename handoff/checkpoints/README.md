# Reference model files

| File | Content |
|---|---|
| `feature_lists.json` | the 83-feature pool, the 58 ranked decorrelated features (arm A of the feature-reduction study), the tiers 58/40/30/25/20/15 (first N of the ranking), and the 25 features dropped by decorrelation with the kept twin and |r| |
| `class_mapping.json` | the nine known classes in probability-column order (alphabetical), the Normal class, and the four zero-day families |
| `config_snapshot.yaml`, `feature_sets_snapshot.yaml` | the configuration the stored results were produced with (copies of `configs/config.yaml` and `configs/feature_sets.yaml`; refreshed in Phase 2, which only removed unused UNSW-era keys: no setting of the stored results changed); diff against the live files before trusting a comparison |

**No trained model is committed.** The studies store metrics, not weights. A reference checkpoint (model, preprocessor, validation threshold, class reference, SHA-256, reproduced metrics) is produced in Phase 3 of `../HANDOFF.md`.

Source of the feature lists: `results/experiments/feature_reduction_v1/rankings/` (ranking seed 42, 305,404 training rows, class-balanced sample of up to 2,000 flows per class). Regenerate and compare: `python pipelines/run_feature_reduction_study.py --step rank --out-dir results/experiments/repro`.
