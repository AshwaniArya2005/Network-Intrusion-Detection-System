# Handoff status: what is done, what is next

Read after `README.md`. This is the live status page: update it in the same pull request that changes the status.

## 1. Where the code is
- Repository `https://github.com/AshwaniArya2005/Network-Intrusion-Detection-System`, integration branch **`dataset/corrected-cicids2017`**. Feature branches branch from it and are merged into it by pull request. **Nothing is merged to `main` without the owner's review.**
- Tags: `baseline-tiers-83f` (frozen baseline results), `pre-cic-switch` (last UNSW-based state, source of all legacy code).
- Last commit before the handoff work: `12d267c` (error-fix experiments). Phase commits follow in `git log`.
- Frozen baseline: protected by a SHA-256 manifest: `python scripts/baseline_manifest.py verify` ("0 changed, 0 missing, 0 new"). The existing research results (`results/metrics`, `results/plots`, `results/rankings`, `results/cic_improved`, `results/experiments/*`) must not be overwritten or regenerated in place.

## 2. Plan and status by phase

| Phase | Content | Status |
|---|---|---|
| 1 | Handoff folder, documentation, environment lock, dataset checksums, feature lists | **Done** (this folder). Open: nothing known; see section 4 for the documentation checker |
| 2 | Dataset-independent pipeline; delete the UNSW code; dependency cleanup; migrate the test suite to small CIC fixtures; a `--model` option for the studies; rewrite `download_datasets.py` and `run_model.py` | Pending |
| 3 | Dashboard compatibility (regenerate `data/samples`, verify `/predict` end to end), reference checkpoint with preprocessor and threshold, reproducibility check | Pending |
| 4 | Novelty 2 evidence on the new data (narrative study, SHAP faithfulness, false-positive explanations); re-run of the open-set rotation study | Pending |
| 5 | Cross-dataset experiment corrected CIC-IDS2017 <-> CSE-CIC-IDS2018 | Pending; designed and approved (section 3) |
| 6 | Fresh-clone acceptance test: a clean clone, the documented setup, the reproduction of the baseline, without the author | Pending |

After each phase: a summary of changes, tests passed, outstanding issues and the Git commit. The frozen baseline and existing results are never overwritten.

## 3. Details of the pending phases

### Phase 2: code and tests
- Delete UNSW-only code (it stays in tag `pre-cic-switch`): `load_unsw` and the synthetic generators in `src/data_loader.py`, `pipelines/run_cross_dataset_study.py`, `run_adaptation.py`, `run_fpr_study.py`, `run_leakage_checks.py`, `run_label_scheme_comparison.py`, `run_methods.py`, `run_operating_point.py` and the UNSW parts of `scripts/`. **Dependencies first:** `run_tier_study.py` imports a helper `operating_points` from `run_operating_point.py`; `src/adaptation.py`, `src/fpr_methods.py` and `src/evaluation/overlap.py` are imported by code that stays. Move or remove those imports before deleting.
- Rewrite `scripts/download_datasets.py` (CIC-IDS2017 corrected; prints and checks the URL and the checksums of `handoff/data/checksums.sha256`) and `pipelines/run_model.py` (the shared "run my model" workflow on the temporal split). Add a `--model` option to `run_feature_reduction_study.py` (an MLP needs a branch in `model_factory`).
- Tests: 352 are collected; a partial run (77 tests) gave 67 passed and 10 failed or errored, then was stopped. Classify every test as **active pipeline**, **dataset-specific** (rewrite on a small CIC fixture), **historical UNSW** (keep only if still meaningful) or **obsolete / redundant**; do not retire them blindly. Goal: a green active suite that writes nothing outside a temp folder.

### Phase 3: dashboard and checkpoint
- `data/samples/` still has UNSW columns. Regenerate a small sample from the CIC test split, train and save a reference model (XGBoost, 58 features, seed 42) with its `Preprocessor`, `open_set_*.json` threshold and class reference, and check `POST /predict` end to end. Record the checkpoint's SHA-256 and the metrics it reproduces in `handoff/checkpoints/README.md`. Do not commit weights above a few MB: publish them as a release asset or document the command that recreates them.
- Security: artifacts are loaded with joblib/pickle; load only files this project wrote.

### Phase 4: novelty 2 and open-set rotation
- Run `pipelines/run_narrative_study.py` and `run_xai_study.py` on the CIC reference model; add class-specific narratives for the classes of this dataset; evaluate with faithfulness checks and, if possible, a small human rating (the ratings sheet generator exists in the legacy code). Report with and without Attempted flows.
- Re-run `pipelines/run_open_set_study.py` (rotation, about 25 minutes) now that `data.excluded_attack_categories` and `held_out_config()` are fixed.

### Phase 5: cross-dataset generalisation (novelty 4)
**Protocol (approved decisions).**
1. *Streaming test first.* The corrected CSE-CIC-IDS2018 archive is 10.43 GB compressed (about 36 GB uncompressed) and the development machine had 14.6 GB free. Stream it from `https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CSECICIDS2018_improved.zip` (HTTP range requests / streaming extraction), keep only the 83 features plus label, timestamp and Attempted marker, and write a compact file. Before the full run: parse one day's CSV, confirm the archive need not be stored, measure the compact output size and the free disk. Keep the original corrected 2017 data untouched. Record the source URL, checksums and the preprocessing configuration in `data/DATASETS.md`.
2. *Label harmonisation.* FTP-Patator <-> FTP-BruteForce and SSH-Patator <-> SSH-Bruteforce merged; LOIC-HTTP, LOIC-UDP and HOIC -> DDoS; Portscan retained as 2017-only (not mapped to Infiltration); Heartbleed <-> Heartleech merged only after verifying they are semantically the same attack; "Attempted" -> Normal in both datasets, with metrics also reported excluding Attempted-marked flows.
3. *Isolation.* The target dataset's test data is kept completely apart from feature selection, feature alignment, calibration and few-shot training. Access levels are reported separately: zero-shot, transductive (unlabelled target data), few-shot (a few labelled target flows).
4. *Reporting.* Five paired seeds (42-46) first. Report three things separately: shared-class classification, target-exclusive attack detection, zero-day detection.
5. *Code.* Rewrite `pipelines/run_cross_dataset_study.py` and `src/evaluation/cross_dataset*.py` (UNSW-era, 14 shared features) for the 83 shared features. The first-version results (UNSW <-> CIC: no transfer) are in the legacy documents and tag `pre-cic-switch`.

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
- **No model checkpoint is committed**: reproducing anything needs about 3 minutes of training (one model) up to 16 minutes per seed (the pilot).
- **Tests are not green** until Phase 2; `pytest` currently mixes UNSW fixtures with the new code.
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
python -m pytest tests -q                                       # not green until Phase 2
python pipelines/run_feature_reduction_study.py --step rank     # feature ranking (training data only)
python pipelines/run_feature_reduction_study.py --step run --seeds 42 --out-dir results/experiments/repro   # one seed, ~16 min
```
