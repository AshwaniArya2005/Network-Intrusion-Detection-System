# Architecture

How the system and the ML pipeline fit together. Paths are relative to the repository root.

## 1. The pipeline in one picture

```
raw CSVs (data/raw/cic2017_improved/*.csv)
   |  src/data_loader.py  load_cic_improved / load_dataset        label map, Attempted policy, exact-duplicate removal,
   v                                                               per-class training cap, temporal split  -> one frame with a `split` column
frame: 83 feature columns + attack_cat + label + split  (+ meta_* identifiers only when data.include_meta)
   |  pipelines/train_pipeline.py  load_split_data                 known classes / zero-day families; train | val | test | unknown
   |  block_validation_splits                                       (studies) validation from contiguous time blocks of the training part
   v
Splits(train, val, test, unknown)
   |  src/feature_selection.py                                     mutual-information ranking on TRAINING data, class-balanced sample, decorrelation
   |  src/preprocessing.py  Preprocessor                           standardise numeric features, label-encode the target (alphabetical class order)
   v
X, y  --(balanced ** class_weight_power sample weights)-->  src/models/  (XGBoost by default)         -> class probabilities
   |
   |-- closed-set decision: argmax probability                      -> src/evaluation/metrics.py (accuracy, per-class P/R/F1, false positives, ECE, ROC/PR-AUC)
   |-- open-set decision: max probability < threshold  => "Unknown"   src/models/open_set_wrapper.py (default: threshold = 5% quantile of the max-probability of the NORMAL validation flows, `open_set.calibration: normal`; the frozen 9-class reference uses all known validation flows, `all_known`)
   |-- explanation: SHAP values -> narrative + remediation text       src/xai/ (shap_explainer, narrative_generator, class_reference)
   v
results/  (CSV tables, PNG figures)        dashboard/ (FastAPI backend + React frontend)
```

## 2. Modules

| Path | Responsibility |
|---|---|
| `src/data_loader.py` | `load_cic_improved`, `load_dataset(config)`, split protocols (`temporal`, `daynormal`, `random`), optional `meta_*` identifiers for error analysis. Only the corrected CIC-IDS2017 loader remains (the UNSW loaders and synthetic generators were removed in Phase 2) |
| `src/preprocessing.py` | `Preprocessor` (fit on train only; `transform_features` for rows without labels), `balanced_sample_weight`, label merging helpers |
| `src/feature_selection.py` | mutual-information ranking, `class_balanced_sample`, `decorrelate_ranking`, `balanced_decorrelated_ranking`, ranking signatures |
| `src/models/` | `base_model.py` (interface), `xgboost_model.py`, `sklearn_model.py` (random forest, logistic regression), `lightgbm_model.py` (optional), `hierarchical_model.py` (two-stage attack-vs-Normal then family), `open_set_wrapper.py`, `model_factory.py` (**the one place a model is registered**) |
| `src/openset_scores.py`, `src/openset_extra.py` | alternative zero-day scores (max-softmax, entropy, margin, isolation forest, ensembles, distance) used by the open-set studies |
| `src/evaluation/` | `metrics.py`, `plots.py` (confusion matrix, ROC, tier and stability figures), `bootstrap.py`, `overlap.py`, `operating_points.py` (validation-chosen attack-vs-normal thresholds), `cross_dataset_protocol.py` (access levels and leak-free protocol helpers kept for the Phase 5 redesign; the UNSW-specific `cross_dataset.py` was removed) |
| `src/xai/` | `shap_explainer.py`, `narrative_generator.py` (SHAP -> text + remediation, feature descriptions for the 83 features), `class_reference.py`, `faithfulness.py`, `narrative_audit.py`, `explanation_stability.py` |
| `src/utils/config_loader.py` | `load_config`, feature-pool and tier helpers, output-naming helpers (`pool_label`, `tagged`, `get_metrics_dir` ...) |
| `configs/config.yaml`, `configs/feature_sets.yaml` | all settings (see section 3); the 83-feature pool and the tier names |
| `pipelines/` | one script per experiment (table in section 4) |
| `scripts/` | tables, figures, verification and bookkeeping tools (table in section 5) |
| `dashboard/backend/` | FastAPI app: `GET /health`, `POST /predict` (uploaded CSV of flows -> predictions + SHAP narratives); `prediction_service.py` loads the saved model of `dashboard.feature_set` from `models_saved/` |
| `dashboard/frontend/` | React + Vite UI (upload form, prediction table, explanation view) |
| `tests/` | pytest suite on a small synthetic stand-in for the CIC day files (`tests/cic_fixture.py`, real raw format, real loader); 377 tests, 1.5-3.5 min, writes nothing outside a temp folder. `tests/legacy_frame.py` holds a hand-built UNSW-format frame for the few tests of categorical / engineered-feature support that `src/preprocessing.py` keeps |
| `notebooks/` | three exploratory notebooks (UNSW-era; kept for reference) |

## 3. Configuration (`configs/config.yaml`)
Every path, hyperparameter and switch lives here; nothing is hard-coded in the pipelines. Set the environment variable `XAI_IDS_CONFIG=path/to/other.yaml` to use another file for the whole process.

| Section | Main keys |
|---|---|
| `paths` | `cic_improved_dir` (the raw CSV folder), `feature_ranking`, `results_dir`, `models_dir` |
| `data` | `split_protocol`, `label_map`, `attempted` (`benign` / `drop`), `max_train_per_class`, `unknown_attack_categories` (zero-day families), `excluded_attack_categories`, `val_size`, `include_meta`, `label_scheme` |
| `feature_selection` | `active_set` (the tier trained by the headline `train_pipeline.py` run, currently `"40"`; the default checkpoint and the dashboard use the 58-feature pool, `dashboard.feature_set`), `ranking_source`, `ranking_max_rows`, `redundancy_threshold` |
| `model` | `type` (`xgboost`, `random_forest`, `logistic_regression`, `lightgbm`), `params`, `class_weight_power` (0.5) |
| `open_set` | `target_false_unknown_rate` (0.05), `calibration` (`normal`, the default: 5% of the Normal validation flows; `all_known`: 5% of all known validation flows), `enabled`, held-out-class lists for the rotation study |
| `tier_study` | `block_size`, `buffer`, `seeds`, `pools`, declared parameters of the other model families |
| `feature_reduction` | the controlled feature-reduction study: `out_dir`, `ranking_seed`, `ranking_per_class`, `corr_threshold`, `tiers`, `pilot_seeds`, ... |
| `xai`, `narrative` | SHAP sample sizes; `suggested_actions` (remediation text per class) |
| `dashboard` | which saved model the API serves |

Outputs carry the model folder (`model.type`, or `model.type__<project.run_name>`), the label scheme and the feature-pool label in their file names (`get_metrics_dir`, `tagged`), so runs of different models or settings do not overwrite each other.

## 4. Pipelines (one script per experiment)
| Script | Purpose | Status |
|---|---|---|
| `pipelines/train_pipeline.py` | train and evaluate one model (headline run); also provides `load_split_data`, `block_validation_splits`, `train_and_evaluate` used by every study | active |
| `pipelines/run_feature_reduction_study.py` | the controlled feature-reduction study (arms, baselines, seeds, resumable; writes only to its own folder) | active |
| `pipelines/run_tier_study.py` | the original feature-tier study (83/40/30/20/15) with SHAP | active (its results are the frozen baseline) |
| `pipelines/run_open_set_study.py`, `run_openset_boost.py` | open-set scores, rotation (each class held out in turn) and improvements | rotation **re-run on CIC in Phase 4** (EXPERIMENTS.md section 13); the boost study is migrated and tested, not re-run |
| `pipelines/run_narrative_study.py`, `run_xai_study.py` | narrative quality, false-positive explanations, SHAP faithfulness and audit | **run on the reference model in Phase 4** with `--reference` (EXPERIMENTS.md section 12) |
| `pipelines/run_open_set_thresholds.py` | global vs class-aware open-set thresholds, 5 paired seeds, validation-only thresholds (`src/open_set_thresholds.py`) | active; results in `results/experiments/open_set_thresholds_v1/` |
| `pipelines/run_error_analysis.py`, `run_error_fix_experiments.py` | error analysis and fix experiments | active |
| `pipelines/run_bootstrap.py`, `run_headline_seeds.py`, `run_all_experiments.py`, `evaluate_pipeline.py`, `tune_*.py` | bootstrap intervals, multi-seed headline, the combined suite, evaluation of a saved model, hyperparameter search | migrated; not re-run |
| `pipelines/run_model.py` | one model through the shared comparable study: `python pipelines/run_model.py --model random_forest [--smoke]` runs the feature-reduction study for that model type into `results/experiments/feature_reduction_v1_<model>/` | active (replaces the UNSW workflow) |
| `run_cross_dataset_study.py`, `run_adaptation.py`, `run_fpr_study.py`, `run_leakage_checks.py`, `run_label_scheme_comparison.py`, `run_methods.py`, `run_operating_point.py`, `tune_logistic_regression.py` | UNSW-only studies (the `operating_points` helper of `run_operating_point.py` lives on in `src/evaluation/operating_points.py`) | **removed in Phase 2** (tag `pre-cic-switch`; the cross-dataset study is rebuilt in Phase 5) |

## 5. Scripts
| Script | Purpose |
|---|---|
| `scripts/baseline_manifest.py write|verify` | SHA-256 manifest of the frozen baseline results |
| `scripts/feature_reduction_report.py` | tables, statistics and figures of the feature-reduction study |
| `scripts/error_analysis_report.py`, `error_fix_report.py`, `verify_roc_auc.py`, `verify_pilot_thresholds.py` | error analysis, fix-experiment report, independent ROC/AUC and threshold verification |
| `scripts/run_cic_improved.py` | the first corrected-CIC experiment (temporal / day / random splits, accuracy ceiling) |
| `scripts/download_datasets.py` | downloads the corrected CIC-IDS2017 zip, extracts it and verifies the SHA-256 of every file (`--verify` only checks) |
| `scripts/make_reference_checkpoint.py` | trains / verifies the reference model and regenerates the dashboard samples and `handoff/checkpoints/reference_model.json` (`--check`: verify only) |
| `scripts/make_phase4_config.py` | writes `configs/phase4.yaml` (the config with every OUTPUT path moved to `results/experiments/phase4/`) so studies never write into the frozen baseline: run them with `XAI_IDS_CONFIG=configs/phase4.yaml` |
| `scripts/open_set_thresholds_report.py`, `novelty2_figures.py`, `remediation_consistency.py`, `pickle_review.py` | the threshold experiment's tables / verdict / figures; the novelty-2 figures; the remediation-coherence check; the pickle review of the checkpoint |
| `scripts/dashboard_end_to_end.py` | the dashboard API against an independent computation from the same saved files |
| `scripts/*_summary.py`, `make_ab_sheet.py`, `make_human_audit_sheet.py`, `scripts/tier_summary.py` | table builders of the tier, open-set, narrative and explanation studies. **`open_set_summary.py` and `open_set_boost_summary.py` still hard-code UNSW class names; they are migrated when those studies are re-run on CIC (Phase 4)** |
| `pipelines/run_headline_seeds.py`, `run_bootstrap.py`, `tune_xgboost.py` | multi-seed headline, bootstrap intervals and hyperparameter search for pools of `experiments.pool_variants` (`base` = 83 features, `no_dst_port` = 82); written for the old two-pool design, tested, not re-run on CIC |
| `handoff/verify_data.py`, `handoff/check_docs.py` | dataset checksum check; documentation link and path check |

## 6. Invariants the code enforces (do not weaken them)
- **Temporal split, one test set.** `data.split_protocol: temporal` does not depend on the seed. Studies hash the test and zero-day frames and stop if the hash differs between seeds or arms.
- **Validation-only thresholds.** The open-set threshold is the 5% quantile of the max-probability of the known validation flows (default: the Normal ones only, `open_set.calibration: normal`). The feature-reduction study recomputes it independently from the validation probabilities for every fit and aborts on a mismatch. **Known issue:** on `main` that check still assumes `all_known`, so the study (and `run_model.py`) aborts under the default `normal` calibration; a fix exists on the unmerged branch `model/logistic_regression` and needs the owner's review.
- **Training-only feature selection.** Rankings and correlation filters read the training part only.
- **Evaluation checks per fit.** Class order = sorted known classes; probabilities sum to 1 and agree with the predicted class; the confusion matrix reproduces the reported accuracy; ROC curves reproduce the reported AUC.
- **Resumable, append-only studies.** A fit counts as done only when all its outputs are written; reruns skip finished fits.
- **Row order matters.** XGBoost's row subsampling depends on the training-row order: a model trained on a re-ordered frame is a different model (this once broke an exact reproduction).

## 7. Adding a model (for example the MLP)
1. Implement a class in `src/models/your_model.py` inheriting `BaseModel` (`src/models/base_model.py`): `fit(X, y, sample_weight)`, `predict`, `predict_proba` (shape `(n, n_classes)`, columns in encoder order), `get_feature_importance`, `save`, `load`, `underlying_model`.
2. Register it with one `elif` branch in `src/models/model_factory.py::create_model`.
3. Put its parameters under `model.params` in a copy of the config (`XAI_IDS_CONFIG=...`) and declare them for studies under `tier_study.model_params.<type>`.
4. Train with `pipelines/train_pipeline.py`; for the controlled comparison use the feature-reduction study (`python pipelines/run_model.py --model <type>`). SHAP is exact and fast for tree models and slow for other model types (KernelExplainer).
Any model must expose calibrated-enough probabilities: the open-set rule and the error analysis use them directly.

## 8. Dashboard
Install the reference checkpoint (MODEL_CARD.md section 5), then `uvicorn dashboard.backend.main:app --port 8000` (backend) and `cd dashboard/frontend && npm install && npm run dev` (frontend, http://localhost:5173; production build `npm run build`). The backend loads `models_saved/<model>/<model>_<feature_set>_<open|closed>.<ext>` (`dashboard.feature_set` is `"58"`), the matching `preprocessor_*.pkl`, `open_set_*.json` (validation threshold), `calibration_*.json` and `class_reference_*.npz`. Upload `data/samples/sample_flows.csv` (60 flows of the test split / zero-day set with the 83 raw feature columns; the true labels are in `sample_flows_answers.csv`); at most `dashboard.max_rows` rows and 10 MB per request. **Security note: these files are loaded with joblib/pickle; only ever load artifacts this project wrote itself (check the SHA-256 in `handoff/checkpoints/reference_model.json`).**

**What a response contains (Phase 4 correction).** Per flow: `prediction` (a class, or `Unknown`), `top_known_class` (the model's closest known class, also given for rejected flows), `max_known_probability` (its probability, 6 decimals), `open_set_threshold` (the rejection threshold) and `open_set_decision` (`accepted`, `rejected_below_threshold`, or `disabled`); `confidence` is kept for compatibility and equals `max_known_probability` rounded to 4 decimals. **For an Unknown flow it is not a confidence in any label.** The old display showed "100.0%" next to Unknown because the threshold is 0.99995 and the percentage was rounded to one decimal; probabilities of 99% and above now show three decimals, the table has the columns *Closest known class / Its probability / Open-set decision* ("rejected: 99.990% < 99.995%"), and a rejected flow's narrative reads "flagged as an unrecognized (potential zero-day) pattern: the closest known class is X (probability 99.991%), below the rejection threshold of 99.995%". Tests: `tests/test_xai_audit.py`, `tests/test_reference_checkpoint.py`.

Verified on the reference model (Phase 3, repeated after the Phase 4 correction): `scripts/dashboard_end_to_end.py` (the API and an independent computation from the same files agree on prediction, confidence, Unknown flag, narrative and top SHAP features for all 60 sample flows; `results/experiments/reference_checkpoint/`), a real `uvicorn` server answering `/health` and `/predict` over HTTP (HTTP 200, and 400 with a clear message for a non-CSV file or missing columns), the production frontend build, and the UI in a browser (`results/experiments/reference_checkpoint/dashboard_screenshot.png`). Things to know: the sample is class-balanced (5 flows per known class), so many rare-class flows show as **Unknown** (per-class false-Unknown rates in MODEL_CARD.md); the narratives are evaluated in `EXPERIMENTS.md` section 12. The preprocessor can be served from JSON instead of a pickle (`PICKLE_REVIEW.md`).

## 9. Results layout
```
results/metrics/xgboost/        frozen baseline tables (tier study, open-set scores, split tables)
results/plots/xgboost/          tier plots of the default scheme (*_slow_dos.png: 83/58/40/30/20 features, 58f = the default model) + the four 9-class study plots
results/rankings/               feature rankings of the baseline
results/cic_improved/           the first corrected-CIC experiment (temporal / day / random splits)
results/experiments/feature_reduction_v1/   controlled feature-reduction pilot (fits, report, figures, rankings, manifest)
results/experiments/error_analysis_v1/      error analysis, ROC/AUC verification, fix experiments
```
Logs (`*.log`) and per-flow prediction files are git-ignored.
