# XAI Network IDS

An explainable network intrusion detection system (NIDS) built as a research project on the **corrected CIC-IDS2017** dataset. A gradient-boosted classifier labels network flows, flags flows it is unsure about as *Unknown* (possible zero-day attacks), and explains each decision with SHAP values turned into plain-English narratives and remediation advice.

> **New teammate? Start with [handoff/README.md](handoff/README.md).** It covers setup, reproducing the stored results, the architecture, what is done and what is pending. This page is the short front door.

## Research novelties and their status

| # | Novelty | Status on the corrected CIC-IDS2017 |
|---|---|---|
| 1 | Open-set / zero-day detection with a validation-only confidence threshold | Evidence done: 99.6% of 879 held-out zero-day flows flagged down to 25 features (seed-dependent at 20 and 15); 7.7-9% false-Unknown on known flows against a 5% target, concentrated in the rare classes (Slowhttptest 100%, Slowloris 76%, SSH-Patator 60% on average) |
| 2 | Human-centred actionable explanations (SHAP -> narrative -> remediation) | Evaluated on the reference model with automated checks (faithfulness 0.75, narrative audit, false-positive explanations); **no human rating**; weak for Normal / Unknown flows and some cue directions |
| 3 | Feature selection and explanation stability | Evidence done (5 seeds, random and worst-N baselines): closed-set accuracy flat down to 15 features, zero-day detection collapses between 25 and 20, explanations stable across seeds |
| 4 | Cross-dataset generalisation | **Redesign approved, not run**: corrected CIC-IDS2017 <-> CSE-CIC-IDS2018 (all 83 features shared). The earlier UNSW <-> CIC version is in tag `pre-cic-switch` |

Headline result (XGBoost, 58 decorrelated features, temporal test split of 440,580 flows, mean over 5 seeds): accuracy 0.9943, macro F1 0.9208, Normal false-positive rate 0.56%. Known weak spots: the two slow-DoS classes (F1 0.56 and 0.78) and Normal flows called Portscan; both are diagnosed in [handoff/ERROR_ANALYSIS.md](handoff/ERROR_ANALYSIS.md). Details and limits: [handoff/MODEL_CARD.md](handoff/MODEL_CARD.md).

## Quick start

```
git clone https://github.com/AshwaniArya2005/Network-Intrusion-Detection-System.git
cd Network-Intrusion-Detection-System
git checkout dataset/corrected-cicids2017
python -m venv .venv
.venv\Scripts\Activate.ps1                       # Linux/macOS: source .venv/bin/activate
pip install -r handoff/environment/requirements.lock.txt
# get the data and verify its checksums: handoff/data/DATASETS.md
python handoff/verify_data.py
python scripts/baseline_manifest.py verify       # the frozen baseline results are intact
```

Reproduction commands, run times and expected outputs: [handoff/README.md](handoff/README.md), section 4.

## Documentation

| Document | Content |
|---|---|
| [handoff/README.md](handoff/README.md) | Setup, reproduction, ground rules, map of the documents |
| [handoff/ARCHITECTURE.md](handoff/ARCHITECTURE.md) | Pipeline, modules, configuration, how to add a model |
| [handoff/EXPERIMENTS.md](handoff/EXPERIMENTS.md) | Methodology and every experiment with its findings |
| [handoff/MODEL_CARD.md](handoff/MODEL_CARD.md) | Reference model, measured performance, limits |
| [handoff/ERROR_ANALYSIS.md](handoff/ERROR_ANALYSIS.md) | Known classification problems and the fixes tried |
| [handoff/HANDOFF.md](handoff/HANDOFF.md) | Done / pending by phase, next commands, decisions, risks |
| [handoff/data/DATASETS.md](handoff/data/DATASETS.md) | Dataset sources, checksums, preprocessing |
| [ONBOARDING.md](ONBOARDING.md) | Teammates working on other models (LR, RF, MLP) |
| [PROJECT_PLAN.md](PROJECT_PLAN.md) | Objectives, plan and team roles |

## Repository layout

```
configs/      config.yaml (all settings) and feature_sets.yaml (feature pool, tiers)
src/          data loading, preprocessing, models, feature selection, XAI, evaluation
pipelines/    one script per experiment (train, feature-reduction study, error analysis, ...)
scripts/      reports, verification and bookkeeping tools
dashboard/    FastAPI backend and React frontend (serves the reference model; verified end to end)
tests/        pytest suite on a small synthetic CIC fixture (295 tests, 1.5-3.5 min)
results/      metrics and figures; the frozen baseline is protected by a SHA-256 manifest
handoff/      teammate handoff package (documents, environment lock, checksums, feature lists)
data/raw/     datasets (git-ignored; see handoff/data/DATASETS.md)
```

## Branches and rules
`dataset/corrected-cicids2017` is the integration branch: create a feature branch from it and open pull requests into it. Nothing is merged into `main` without the owner's review. Do not edit or regenerate the frozen baseline in `results/metrics`, `results/plots`, `results/rankings` or `results/cic_improved`; write new experiments under `results/experiments/<name>/`.

## Earlier (UNSW-NB15) version
The project started on UNSW-NB15, whose official split caps accuracy at 0.74 for every model (strong train-to-test shift and duplicates; see handoff/EXPERIMENTS.md section 2). The old README, onboarding guide and plan are kept in [handoff/legacy/](handoff/legacy/); the complete old code and results are in git tag `pre-cic-switch`.
