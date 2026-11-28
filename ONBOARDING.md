# Onboarding: working on another model (LR, RF, MLP, ...)

For teammates who own a model family and want results that are comparable with the XGBoost reference. Read [handoff/README.md](handoff/README.md) first (setup, data, ground rules); this page is only about adding and comparing a model.

**Status, honestly:** the controlled feature-reduction study and the error analysis are written for XGBoost. The one-command "run your own model" workflow of the UNSW era (`pipelines/run_model.py`) is **UNSW-coupled and does not work on the new data**; its replacement, and a `--model` option for the feature-reduction study, are Phase 2 of the handoff plan ([handoff/HANDOFF.md](handoff/HANDOFF.md)). Until then you can do steps 1-4 below; step 5 (the comparable study) waits for Phase 2. The old guide is in [handoff/legacy/ONBOARDING_unsw_era.md](handoff/legacy/ONBOARDING_unsw_era.md) for reference only.

## 1. Environment and data
Follow [handoff/README.md](handoff/README.md) sections 3 and 4: virtual environment from `handoff/environment/requirements.lock.txt`, data from [handoff/data/DATASETS.md](handoff/data/DATASETS.md), `python handoff/verify_data.py` must print OK for every file, `python scripts/baseline_manifest.py verify` must report nothing changed.

## 2. Work on your own branch
```
git checkout dataset/corrected-cicids2017
git checkout -b model/<your-model>
```
Open pull requests into `dataset/corrected-cicids2017`, never into `main`.

## 3. Register your model
`random_forest` and `logistic_regression` already exist in `src/models/model_factory.py` (`src/models/sklearn_model.py`); `lightgbm` needs `pip install lightgbm` and is untested; **MLP is not implemented**. To add one: implement `BaseModel` (`src/models/base_model.py`: `fit`, `predict`, `predict_proba` with columns in alphabetical class order, `get_feature_importance`, `save`, `load`, `underlying_model`), add one `elif` branch in `create_model`, see [handoff/ARCHITECTURE.md](handoff/ARCHITECTURE.md) section 7. Your probabilities must be usable as probabilities: the open-set rule and the error analysis use them directly.

## 4. Configure without touching the shared file
Copy `configs/config.yaml` to your own file, change only `model.type`, `model.params` and `project.run_name`, and point the process at it:
```
set XAI_IDS_CONFIG=configs\my_model.yaml          # PowerShell: $env:XAI_IDS_CONFIG = "configs\my_model.yaml"
python pipelines/train_pipeline.py                # one headline run; outputs land in results/.../<model>__<run_name>/
```
Do not change the data section, seeds, tiers or the split: they are the protocol (temporal split, seeds 42-46, 58-feature decorrelated pool). Caution: running `train_pipeline.py` with the default config overwrites tracked baseline files; use a different `model.type` or `project.run_name` so your outputs go to their own folder, and run `python scripts/baseline_manifest.py verify` afterwards. **This path has not been run with RF/LR/MLP on the new dataset yet**, so expect small fixes; report them in your pull request.

## 5. Comparable study (after Phase 2)
The feature-reduction study (`pipelines/run_feature_reduction_study.py`) will take a `--model` option and write to its own folder; compare with the XGBoost pilot by pairing seeds 42-46 and reporting effect sizes with intervals, not only p-values ([handoff/EXPERIMENTS.md](handoff/EXPERIMENTS.md) section 1).

## 6. Rules that keep results comparable
1. Same temporal split, same test set (every study records its hash and stops on a mismatch).
2. Thresholds, feature selection and tuning use training and validation data only, never the test split or the zero-day flows.
3. Seeds 42-46, paired; report mean +- std and per-class precision and recall (macro F1 and accuracy hide the rare classes).
4. Closed-set and open-set results are reported separately.
5. One heavy job at a time; do not run a script with `--help` unless it uses argparse.
6. Never commit data, model weights or per-flow prediction files.

## 7. Troubleshooting
| Symptom | Likely cause |
|---|---|
| "Unknown model.type" | the `elif` branch in `model_factory.py` is missing or misspelt |
| The test-set hash differs between runs | something changed the split (data section of the config, a different data file): restore the config and run `python handoff/verify_data.py` |
| `ValueError: Target labels not seen during fit` | a held-out class has no training rows; check `data.unknown_attack_categories` and `data.excluded_attack_categories` |
| Tracked results files show as modified | a default-config run overwrote them: `git checkout -- results` |
| Everything slow / laptop strained | two heavy jobs at once; XGBoost already uses all cores |
