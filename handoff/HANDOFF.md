# Handoff status: what is done, what is next

Read after `README.md`. This is the live status page: update it in the same pull request that changes the status.

## 1. Where the code is
- Repository `https://github.com/AshwaniArya2005/Network-Intrusion-Detection-System`, branch **`main`** (the earlier integration branch `dataset/corrected-cicids2017` was merged and deleted). Feature branches branch from `main` and are merged by pull request. **Nothing is merged without the owner's review.**
- Tags: `baseline-tiers-83f` (frozen baseline results), `pre-cic-switch` (last UNSW-based state, source of all legacy code).
- Last commit before the handoff work: `12d267c` (error-fix experiments). Phase commits follow in `git log`.
- Frozen baseline: protected by a SHA-256 manifest: `python scripts/baseline_manifest.py verify` ("0 changed, 0 missing, 0 new"). The existing research results (`results/metrics`, `results/plots`, `results/rankings`, `results/cic_improved`, `results/experiments/*`) must not be overwritten or regenerated in place.

## 2. Plan and status by phase

| Phase | Content | Status |
|---|---|---|
| 1 | Handoff folder, documentation, environment lock, dataset checksums, feature lists | **Done** (this folder). Open: nothing known; see section 4 for the documentation checker |
| 2 | Dataset-independent pipeline; delete the UNSW code; dependency cleanup; migrate the test suite to small CIC fixtures; a `--model` option for the studies; rewrite `download_datasets.py` and `run_model.py` | **Done** (section 3; the test suite is green: 290 passed) |
| 3 | Dashboard compatibility (regenerate `data/samples`, verify `/predict` end to end), reference checkpoint with preprocessor and threshold, reproducibility check | **Done** (section 3) |
| 4 | Novelty 2 evidence on the new data (narrative study, SHAP faithfulness, false-positive explanations); re-run of the open-set rotation study; per-class open-set thresholds; dashboard confidence fix; pickle review | **Done** (section 3; one decision pending: `PICKLE_REVIEW.md`) |
| 5 | Cross-dataset experiment corrected CIC-IDS2017 <-> CSE-CIC-IDS2018 | **Streaming test done; stopped for the owner's review** (section 3 and `data/DATASETS.md` section 2); no full download, no model training |
| 6 | Fresh-clone acceptance test: a clean clone, the documented setup, the reproduction of the baseline, without the author | Pending |

After each phase: a summary of changes, tests passed, outstanding issues and the Git commit. The frozen baseline and existing results are never overwritten.

## 3. Details of the phases

### Phase 2: code and tests (done)
- **Removed** (recoverable from tag `pre-cic-switch`): the UNSW loaders and synthetic generators of `src/data_loader.py`; `src/evaluation/cross_dataset.py`; the pipelines `run_cross_dataset_study`, `run_adaptation`, `run_fpr_study`, `run_leakage_checks`, `run_label_scheme_comparison`, `run_methods`, `run_operating_point`, `tune_logistic_regression` and its config copy; 14 UNSW-only scripts (accuracy / overlap / shift / leakage / FPR tables, `check_explainability`, `fill_model_template`, ...); and the UNSW-only config keys. Kept because kept code imports them: `src/adaptation.py`, `src/fpr_methods.py`, `src/neighbours.py`, `src/evaluation/overlap.py`, `src/openset_*.py`, `src/evaluation/cross_dataset_protocol.py` (the helper `operating_points` moved to `src/evaluation/operating_points.py`).
- **New / rewritten:** `scripts/download_datasets.py` (download, extract, SHA-256 verify), `pipelines/run_model.py` (one model through the controlled study; `--model` option added to `run_feature_reduction_study.py`; output `results/experiments/feature_reduction_v1_<model>/`, never the XGBoost pilot's folder), `tests/cic_fixture.py` (synthetic day files in the real raw format).
- **Verified on the real data:** `python pipelines/run_model.py --model random_forest --smoke` ran 2 fits in 1.2 min (accuracy 0.992, same test-set hash as the XGBoost pilot). The full five-seed runs of Random Forest, Logistic Regression, LightGBM and the MLP are the teammates' task (ONBOARDING.md); LightGBM and the MLP are untested (the MLP is not implemented).
- **Tests:** 352 collected before, **290 passing at the end of Phase 2 (377 tests are collected and pass now)** (all fast: the six files that used to load the real 1.8M-row dataset by accident now use the fixture). Classification: *active pipeline* (the pipeline, loader, label scheme, feature pool, tier, open-set, narrative, XAI and dashboard-service tests, ported to the fixture); *dataset-specific* (rewritten for CIC class names, pools 83/82, `Portscan` instead of `Fuzzers`); *historical UNSW format kept on purpose* (categorical and engineered-feature support in `src/preprocessing.py`, tested on `tests/legacy_frame.py`; the by-hand tests of `scripts/open_set_boost_summary.py`, which still hard-codes UNSW class names); *obsolete, deleted with their code*: cross-dataset (UNSW), FPR study, shift diagnostics, the old `run_model`. No test was dropped without its code.
- **Left for later phases (known):** `scripts/open_set_summary.py` and `open_set_boost_summary.py` hard-code UNSW class names (migrate when the open-set studies are re-run, Phase 4); `run_headline_seeds`, `run_bootstrap` and `tune_xgboost` were written for the old two-pool design (pools `base` = 83 and `no_dst_port` = 82 now) and are tested but not re-run on CIC; `src/preprocessing.py` keeps the UNSW categorical / engineered-feature support because `src/adaptation.py` and `overlap.py` use it; `notebooks/` are UNSW-era.
- A tie-break note: `group_masks` in `pipelines/run_narrative_study.py` takes the most frequent wrong class of Normal flows as the "sink"; with a tie the alphabetically first class wins (the test now uses an unambiguous case).

### Phase 3: dashboard and checkpoint (done)
- **Reference checkpoint** committed in `handoff/checkpoints/reference/` (4 MB) with `reference_model.json` (SHA-256, versions, commit). Built by `scripts/make_reference_checkpoint.py` with exactly the pilot's procedure; the saved files reproduce the pilot's seed-42 fit on every number checked (accuracy, macro F1, Normal false-positive rate, zero-day detection; 440,580 test flows, 879 zero-day flows). `--check` verifies hashes first, then the metrics.
- **Dashboard**: `dashboard.feature_set` is `"58"`; `data/samples` regenerated from the CIC test split / zero-day set (60 flows, 83 raw features + answers); API vs independent computation: 60/60 identical on every field; real `uvicorn` server tested over HTTP; production frontend builds; UI driven in a browser (screenshot in `results/experiments/reference_checkpoint/`). `tests/test_reference_checkpoint.py` (5 tests) keeps this from rotting. `scripts/dashboard_end_to_end.py` now writes to `results/experiments/reference_checkpoint/` instead of the frozen baseline folder.
- **New finding (important for novelty 1):** the open-set rule sends most flows of the rare classes to Unknown: five-seed mean **Slowhttptest 100%, Slowloris 76%, SSH-Patator 60% (29-100% across seeds), GoldenEye 36%** (global threshold about 0.99995; overall 7.7%, 9.25% for seed 42). The overall false-Unknown rate hid this. The baseline is unchanged; Phase 4 tested a class-aware threshold and a sensitivity analysis (section 4 below).
- Security: artifacts are loaded with joblib/pickle; load only files this project wrote (the SHA-256 in the record is checked by `--check`).

### Phase 4: novelty 2, open-set rotation and thresholds (done)
- **Per-class open-set thresholds** (pre-registered, `results/experiments/open_set_thresholds_v1/`): the class-aware rule does not meet the criteria and is not recommended; A and B lie on the same trade-off curve; the rare classes cannot be rescued by a threshold on the maximum probability without losing about a quarter of the zero-day detection. A stricter global target (about 2%) looks better on test data but must be chosen on validation data (pseudo-unknown experiment, **not run: decision for the owner**). See EXPERIMENTS.md section 11.
- **Novelty 2** on the reference model (EXPERIMENTS.md section 12): faithfulness, narrative audit, remediation coherence, false-positive explanations; automated only, **no human rating**; weak spots: Normal / Unknown explanations, cue direction for GoldenEye / FTP-Patator / DDoS, Portscan advice. Pipelines accept `--reference`; outputs under `results/experiments/phase4/` via `configs/phase4.yaml` (generated by `scripts/make_phase4_config.py`; every output path redirected so the frozen baseline is untouched).
- **Open-set rotation re-run** (45 runs, about 2 hours; EXPERIMENTS.md section 13): detection of a never-seen class 1.00 for DoS / DDoS / FTP-Patator, 0.84 SSH-Patator, 0.51 Portscan. Both open-set summary scripts and the explanation-study summaries are migrated to config-driven CIC class names.
- **Dashboard confidence correction:** rejected flows show the closest known class, its probability (three decimals from 99% up), the threshold and an explicit rejected / accepted decision; new API fields `top_known_class`, `max_known_probability`, `open_set_threshold`, `open_set_decision`; rejected-flow narratives name the closest class and the threshold. Verified in a browser; tests in `test_xai_audit.py` and `test_reference_checkpoint.py`.
- **Pickle review:** `PICKLE_REVIEW.md`; the preprocessor can be saved and loaded as JSON (bit-identical transform; the service prefers it). **The committed checkpoint is unchanged; awaiting the owner's decision.**
- **Infrastructure:** the dataset load is cached per process and memory-lean (3 GB peak instead of 6-8 GB; results bit-identical, verified on the pilot's hashes); an audit bug (rounding of the quoted probability) found and fixed.
- **Known limits:** no human evaluation of narratives; the remediation mapping is an assumption; the per-class threshold result uses five seeds and the held-out families chosen by the project.

### Phase 5: cross-dataset generalisation (novelty 4): streaming test done, waiting for approval
**State:** the small streaming test ran (details and numbers: `data/DATASETS.md` section 2, raw record `results/experiments/streaming_test_2018/report.json`). Verified: streaming without storing the archive, retry at the same offset, entry-level restart with identical output, CSV parsing, all 83 features in all 10 files, timestamp format, a 126-byte compact record, memory 0.18 GB. **Not verified (the sampled prefixes are all Benign): attack labels, Attempted flows, CRC of complete entries.**
**Findings the owner must weigh before approving the full run:** (1) the dataset server's speed varies from 10 KB/s to 3.6 MB/s (the full 9.71 GB: 45 minutes to 10 days); (2) rows are not in time order, so the temporal split needs a timestamp sort after streaming; (3) the uncompressed size (33.57 GB) implies roughly 61-66 million rows (crude estimate) and about 7.7 GB of compact output against 4.4 GB of free disk, so the output must be reduced first (attack flows plus a time-stratified Benign sample is the proposal) or space freed (see `DISK_CLEANUP_INVENTORY.md`, nothing deleted); (4) two classes have no 2018 counterpart (Heartleech absent, Slowhttptest has no successful attack) and `Infiltration - NMAP Portscan` is deliberately not mapped to Portscan.
**Approved protocol (unchanged):** label harmonisation as in `src/label_harmonisation.py`; Attempted -> Normal in both datasets with metrics reported with and without them; target test data isolated from feature selection, alignment, calibration and few-shot training; five paired seeds (42-46); three results kept apart (shared-class classification, target-exclusive attack detection, zero-day detection); access levels zero-shot / transductive / few-shot reported separately. `pipelines/run_cross_dataset_study.py` and the old cross-dataset module were removed in Phase 2; `src/evaluation/cross_dataset_protocol.py` can be reused. **No cross-dataset model has been trained and the full dataset has not been downloaded.**

### Phase 6: acceptance test
A clean clone on another machine (or a fresh directory), the setup from `README.md`, `verify_data.py`, `baseline_manifest.py verify`, the quick reproductions, the test suite and the dashboard smoke test, by someone who did not write the code. Fix every documentation gap found.

## 4. Documentation checker
`python handoff/check_docs.py` checks that every relative link and every inline path in the handoff documents, `README.md`, `ONBOARDING.md` and `PROJECT_PLAN.md` exists. Run it before every documentation pull request.

## 5. Decisions log (do not re-litigate without the owner)
| Decision | Why |
|---|---|
| Move off UNSW-NB15; delete its code (recoverable from tag `pre-cic-switch`) | the official split caps every model at 0.74 accuracy for data reasons |
| Primary dataset: corrected CIC-IDS2017, 83 features | the original has label and flow-construction errors; the corrected release fixes them |
| "Attempted" flows relabelled Normal; report with and without | the dataset authors advise treating them as Benign when in doubt |
| Temporal split per class, identical for every seed | tests the realistic case (train on the past); a random split reports 0.9999 and is misleading |
| Feature pool 58 (decorrelated at 0.95), tiers 58/40/30/25/20/15 | training-only ranking; decorrelation moves the zero-day collapse from about 30 to 20 features |
| Five paired seeds first; extra draws, seeds 47-51, mechanism probe, 2x2 factorial postponed | cost; to be decided after review |
| Baseline kept after the error-fix experiments | no fix validated end to end (`ERROR_ANALYSIS.md`) |
| Cross-dataset via CSE-CIC-IDS2018 (shared 83 features), harmonisation as in section 3 | a fair cross-dataset test needs the same features and capture tool; remaining differences (network, year, attacker tools) are the thing being measured |
| Root README stays the front page; ONBOARDING and PROJECT_PLAN updated, old versions in `handoff/legacy/` | owner's instruction |
| Disk cleanup of old local files is **not** done | awaiting the owner's approval; a report of candidates (names, sizes, checksums, recoverability) was delivered |

## 6. Risks and open issues
- The committed checkpoint is one model (XGBoost, seed 42, 58 features); other models or seeds need training (about 3 minutes for one model, 16 minutes per seed for the pilot). A freshly trained model can differ in the last digits on another CPU or library version; the 4-decimal metrics are the portable check.
- **The open-set rule is class-blind**: rare known classes are mostly sent to Unknown (see above).
- **Tests run on a synthetic fixture**, not on the real data: they check the code paths (377 pass), not the research results; real-data checks are the baseline manifest and the reproduction commands.
- **XGBoost depends on the row order of the training data**: reordering the frame produces a different model. New code paths must reproduce the stored probabilities (gap 0.0) before being used for comparisons.
- Python 3.14.6 with very recent library versions is the only tested environment; other versions may change results in the last digits or fail to install.
- Thin zero-day evidence (879 flows, 83% Botnet) and only five seeds.
- The dashboard and the narratives have not been validated on the new model.
- The legacy `results/0*.md` area files and the `results/NUMBERS_LEDGER.md` refer to the UNSW pipeline: do not quote them.
- The local machine's `models_saved/xgboost/` holds old UNSW-era files (git-ignored); ignore them.

## 7. Commands cheat sheet
```
python handoff/verify_data.py                                   # dataset checksums
python scripts/baseline_manifest.py verify                      # frozen baseline intact
python handoff/check_docs.py                                    # documentation links and paths
python -m pytest tests -q                                       # 377 passed, 2-4 min
python pipelines/run_feature_reduction_study.py --step rank     # feature ranking (training data only)
python pipelines/run_feature_reduction_study.py --step run --seeds 42 --out-dir results/experiments/repro   # one seed, ~16 min
```
