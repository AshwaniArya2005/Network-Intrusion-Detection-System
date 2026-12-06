# XAI Network IDS: handoff guide

An explainable network intrusion detection research project on the corrected CIC-IDS2017 dataset. This folder is the entry point for a teammate who has to **set the project up, reproduce the stored results, understand how it works and continue the work without asking the previous author**. The repository's root `README.md` stays the project's front page and links here.

## 1. What the project claims (the four research novelties) and where each stands

| # | Novelty | Status on the new dataset | Evidence / where |
|---|---|---|---|
| 1 | **Open-set / zero-day detection**: a confidence threshold, fixed on validation data only, flags flows the model is unsure about as "Unknown" instead of forcing them into a known class | **Evidence done** (5 seeds): 99.6% of the held-out zero-day flows are caught down to 25 features (0.77 at 20 features, very seed-dependent); frozen 9-class model with the original threshold rule: false-Unknown on known test flows 7.7-9.8% against the 5% target, **but the rare classes are mostly sent to Unknown (Slowhttptest 100%, Slowloris 76%, SSH-Patator 60% on average)** (MODEL_CARD.md). The default model (8 classes, threshold calibrated on Normal flows, 5% budget; seed 42 only) flags 5.06% of known and 5.93% of Normal test flows (METRICS_AND_STATUS.md) | `results/experiments/feature_reduction_v1/RESULTS.md`, `results/metrics/xgboost/open_set_*` |
| 2 | **Human-centred actionable explanations**: SHAP values turned into plain-English narratives with a suggested remediation | **Evidence done, automated only (no human rating):** SHAP faithfulness 0.75 (5 of 5 seeds; weak for Normal / Unknown flows), narrative audit passes except cue direction (0.82), advice backed by the model's reasons except Portscan, false-positive explanations faithful | EXPERIMENTS.md section 12, `results/experiments/phase4/` |
| 3 | **Feature selection and explanation stability**: how far can the feature set shrink without losing accuracy, zero-day reliability or stable explanations | **Evidence done** (5-seed pilot, controlled design with random and worst-N baselines): closed-set accuracy is flat down to 15 features; zero-day detection collapses between 25 and 20; SHAP rankings stay stable across seeds | `results/experiments/feature_reduction_v1/EXPERIMENT.md` and `RESULTS.md` |
| 4 | **Cross-dataset generalisation** | **Not done on the new data.** The first version (UNSW-NB15 <-> CIC-IDS2017, 14 shared features) is recoverable from tag `pre-cic-switch`; the redesign on corrected CIC-IDS2017 <-> CSE-CIC-IDS2018 (all 83 features are shared) is planned and approved: see HANDOFF.md Phase 5 and `data/DATASETS.md` | |

## 2. Where the code and results are
- Repository: `https://github.com/AshwaniArya2005/Network-Intrusion-Detection-System`
- **Branch: `main`** (the earlier integration branch `dataset/corrected-cicids2017` was merged and deleted). Create your own feature branch from `main` and open a pull request; nothing is merged without the owner's review.
- Tags: `baseline-tiers-83f` (frozen baseline results), `pre-cic-switch` (last UNSW-based state).
- Frozen baseline: `results/metrics/`, `results/plots/`, `results/rankings/`, `results/cic_improved/` are protected by a SHA-256 manifest (`python scripts/baseline_manifest.py verify` must print "0 changed, 0 missing, 0 new"). The tier plots in `results/plots/xgboost/` were replaced on 2026-12-01 by the merged-scheme ones (83/58/40/30/20 features; 58f is the default model) (the 9-class originals: `results/experiments/baseline_9class_plots/`); the manifest was re-written for exactly those 10 files. Do not edit or regenerate them in place; write new experiments to a new folder under `results/experiments/`.

## 3. Setup (about 10 minutes plus the data download)

Requirements: Python 3.14.6 is the tested version (other versions are untested). Memory: the dataset loading step is the peak and was not measured precisely; the development laptop had 15.7 GB of RAM. Disk: about 3 GB for data, models and results (about 2 GB after deleting the downloaded zip). Everything runs on CPU; XGBoost uses all cores.

```
git clone https://github.com/AshwaniArya2005/Network-Intrusion-Detection-System.git
cd Network-Intrusion-Detection-System
python -m venv .venv
.venv\Scripts\Activate.ps1                 # Windows PowerShell;  Linux/macOS: source .venv/bin/activate
pip install -r handoff/environment/requirements.lock.txt      # exact versions of the reference environment
#   or: pip install -r requirements.txt                       # minimum versions
```

Data (details, checksums and the exact preprocessing in `data/DATASETS.md`):
```
mkdir -p data/raw/cic2017_improved
curl -L -o data/raw/cic2017_improved/CICIDS2017_improved.zip https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CICIDS2017_improved.zip
python -m zipfile -e data/raw/cic2017_improved/CICIDS2017_improved.zip data/raw/cic2017_improved/
python handoff/verify_data.py                                # must print OK for every file
```

## 4. Reproduce the stored results

All commands run from the repository root. Times are measured on a 16-thread laptop.

| Goal | Command | Time | Output |
|---|---|---|---|
| Check the frozen baseline is intact | `python scripts/baseline_manifest.py verify` | seconds | "0 changed, 0 missing, 0 new" |
| Re-rank the features (training data only) | `python pipelines/run_feature_reduction_study.py --step rank` | ~3 min | `results/experiments/feature_reduction_v1/rankings/` (identical to the committed files) |
| Train and evaluate one model (headline run) | `python pipelines/train_pipeline.py --write-ranking` | ~3 min | `results/metrics/xgboost/`, `results/plots/xgboost/`, `results/rankings/` (these are tracked baseline files: the run overwrites them. Afterwards run `git checkout -- results` unless you mean to change them, then `python scripts/baseline_manifest.py verify`) |
| Reproduce the 5-seed feature-reduction pilot into a scratch folder | `python pipelines/run_feature_reduction_study.py --step run --seeds 42 43 44 45 46 --out-dir results/experiments/repro` | ~16 min per seed, resumable | compare `repro/fits.csv` with the committed `feature_reduction_v1/fits.csv`: the metrics are identical |
| Tables and figures of a study | `python scripts/feature_reduction_report.py --out-dir results/experiments/repro` | ~2 min | `repro/RESULTS.md`, `repro/figures/` |
| Error analysis: refit, diagnosis, ROC/AUC verification | see `ERROR_ANALYSIS.md` | ~10 min + 40 min for the fix experiments | `results/experiments/error_analysis_v1/` |
| Tests | `python -m pytest tests -q` | 2-4 min | `377 passed` (synthetic fixture plus the committed checkpoint; nothing is written outside a temp folder) |

Run one heavy job at a time: every XGBoost fit already uses all CPU cores, and two jobs only make both slower (and previously strained the author's laptop).

## 5. Map of the documents
| File | What it answers |
|---|---|
| `ARCHITECTURE.md` | How the pipeline and the modules fit together; the configuration system; where results go; how to add a model |
| `EXPERIMENTS.md` | Methodology (splits, seeds, statistics), every experiment run so far and its findings |
| `MODEL_CARD.md` | What the reference model is, its measured performance with intervals, and its limits |
| `ERROR_ANALYSIS.md` | The known classification problems, their diagnosed causes and the fixes tried |
| `HANDOFF.md` | What is done, what is pending (by phase), the exact next commands, decisions taken, risks |
| `TODO.md` | What is left, in priority order: owner decisions, work on CIC-IDS2017, and the cross-dataset study on CIC-IDS2018 (on hold) |
| `METRICS_AND_STATUS.md` | Every metric with a verdict (best / good / weak / bad), the four deployed variants side by side, the current issues and what is left. Figures: `results/confusion_matrices/` (`<variant>/<model>/closed_set.png` and `open_set.png`) |
| `data/DATASETS.md` | Dataset sources, sizes, checksums, preprocessing configuration |
| `environment/` | Pinned dependency lock and Python version |
| `checkpoints/` | Feature lists, class mapping, configuration snapshot and the committed reference model of the dashboard |
| `PICKLE_REVIEW.md` | Pickle security review of the checkpoint and the proposed JSON replacement (decision pending) |

## 6. Ground rules (they keep results comparable)
1. **Same split everywhere.** The temporal train/test split does not depend on the seed; experiments record a hash of the test set and refuse to run if it changes.
2. **Thresholds and feature selection use training / validation data only**, never the test split or the zero-day flows.
3. **Seeds 42-46** are the standard paired seeds; compare methods by pairing the same seed. Five seeds cannot reach p < 0.05 with a Wilcoxon test, so report effect sizes and intervals.
4. **Closed-set and open-set results are reported separately** (accuracy / per-class precision and recall / false positives are one thing, zero-day detection is another).
5. Do not run a script with `--help` unless it uses argparse: scripts without it execute their work (this once overwrote committed plots).

## 7. How to read the claims (what the evidence is, and what it is not)
- **Automated SHAP faithfulness is not human evaluation.** Deletion tests, additivity and audit checks show that explanations follow the model and that the text says what the model says; no human has rated the narratives.
- **Narrative consistency is not analyst usefulness.** A narrative can be consistent with the model and still be unhelpful or misleading (the cue wording disagrees with the SHAP trend in 18% of cases); usefulness needs a study with analysts.
- **Unknown detection is not confirmed malicious traffic.** "Unknown" means the model is not confident; zero-day flows are 0.2% of the evaluated traffic, so most Unknown flags are known traffic (precision of Unknown 2.5-4.5%), and the 879 zero-day flows are four families of one lab capture.
- **Same-lab cross-dataset transfer is not independent real-world generalisation.** CIC-IDS2017 and CSE-CIC-IDS2018 come from the same institute, the same tooling and the same style of testbed; a result across them says something about drift over time and configuration, not about unseen networks.

