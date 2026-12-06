# Onboarding: working on another model (LR, RF, MLP, ...)

For teammates who own a model family and want results that are comparable with the XGBoost reference. Read [handoff/README.md](handoff/README.md) first (setup, data, ground rules); this page is only about adding and comparing a model.

**Known issue (2026-12-06):** on `main`, `pipelines/run_model.py` aborts at the first fit under the default config (`open-set threshold ... is not the validation quantile`): the study's threshold check still assumes the old all-validation-flows rule, while the default is Normal-5%. The fix is on the unmerged branch `model/logistic_regression` (`pipelines/run_feature_reduction_study.py`) and needs the owner's review; ask before running.

**Status:** the controlled feature-reduction study (same temporal split, seeds, feature tiers, open-set rule and integrity checks as the XGBoost reference) now takes any registered model. `pipelines/run_model.py` is the one-command wrapper for it. The old UNSW-era guide is in [handoff/legacy/ONBOARDING_unsw_era.md](handoff/legacy/ONBOARDING_unsw_era.md) for reference only.

## 1. Environment and data
Follow [handoff/README.md](handoff/README.md) sections 3 and 4: virtual environment from `handoff/environment/requirements.lock.txt`, data from [handoff/data/DATASETS.md](handoff/data/DATASETS.md), `python handoff/verify_data.py` must print OK for every file, `python scripts/baseline_manifest.py verify` must report nothing changed.

## 2. Work on your own branch
```
git checkout main
git checkout -b model/<your-model>
```
Open a pull request for the owner's review; do not push to `main` yourself.

## 3. Register your model
`random_forest` and `logistic_regression` already exist in `src/models/model_factory.py` (`src/models/sklearn_model.py`); `lightgbm` needs `pip install lightgbm` (a first LightGBM run exists on the branch `model/lightgbm`); **MLP is not implemented**. To add one: implement `BaseModel` (`src/models/base_model.py`: `fit`, `predict`, `predict_proba` with columns in alphabetical class order, `get_feature_importance`, `save`, `load`, `underlying_model`), add one `elif` branch in `create_model`, see [handoff/ARCHITECTURE.md](handoff/ARCHITECTURE.md) section 7. Your probabilities must be usable as probabilities: the open-set rule and the error analysis use them directly.

## 4. Use the default setup (the same for every model)
Run with the default `configs/config.yaml` and **do not switch to another scheme**: 8 classes (`data.label_scheme: slow_dos`, Slowhttptest and Slowloris merged) and the open-set threshold calibrated on Normal validation flows with a 5% budget (`open_set.calibration: normal`). The frozen 9-class reference (`configs/current.yaml`) is only for comparing with the old studies. Results from different schemes or threshold rules are not comparable (macro F1 over 8 and 9 classes differs by construction); the three first model branches used three different setups for this reason.

## 4b. Declare your hyperparameters
Put them under `tier_study.model_params.<type>` in a copy of the config (`XAI_IDS_CONFIG=configs\my_model.yaml`; PowerShell: `$env:XAI_IDS_CONFIG = "configs\my_model.yaml"`), next to the existing `random_forest` and `logistic_regression` entries. They are declared, not tuned on test data; do not change the data section, seeds, tiers or split (they are the protocol: temporal split, seeds 42-46, 58-feature decorrelated ranking).

## 5. Run the comparable study
```
python pipelines/run_model.py --model random_forest --smoke        # a few fits, checks the machinery (also the first thing to run after adding a model)
python pipelines/run_model.py --model random_forest                # seeds 42-46, the ranked feature tiers: 6 fits per seed
python pipelines/run_model.py --model random_forest --parts ranked baselines   # plus the random and worst-N references
```
Results go to `results/experiments/feature_reduction_v1_<model>/` (`fits.csv`, `shap_importance.csv`, `confusion_long.csv`, ...), never into the XGBoost pilot's folder, and the run is resumable. **Where plots go:** the study writes its figures inside `results/experiments/feature_reduction_v1_<model>/figures/`. For the deployed-model matrices run `scripts/open_set_confusion.py` with your model's config; it writes `results/confusion_matrices/slow_dos_normal5/<model.type>/closed_set.png` and `open_set.png` (the folder is named after `model.type`, for example `logistic_regression`, never an abbreviation). `run_model.py` first writes your model's own plot folder **automatically**, `results/plots/<model.type>/` (confusion matrix and ROC curve of the 83 / 58 / 40 / 30 / 20-feature models plus the tier summary figures, same renderer as `results/plots/xgboost/`; `pipelines/make_model_plots.py`, which can also be run alone; `--no-plots` skips it). `results/plots/xgboost/` is the frozen baseline and must not be touched: `scripts/baseline_manifest.py` protects it and ignores the other model folders. Compare with the XGBoost pilot (`results/experiments/feature_reduction_v1/fits.csv`) by pairing seeds and reporting effect sizes with intervals ([handoff/EXPERIMENTS.md](handoff/EXPERIMENTS.md) section 1). Heavy jobs: run one at a time.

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
| Tracked results files show as modified | a default-config `train_pipeline.py` run overwrote them: `git checkout -- results` |
| Everything slow / laptop strained | two heavy jobs at once; XGBoost already uses all cores |
