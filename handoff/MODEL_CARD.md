# Model card: reference XGBoost classifier

> **Two models are described here.** Sections 1-4 (9 known classes, threshold at the 5% quantile of ALL validation flows, about 0.99995, 5-seed means) describe the **frozen 9-class reference** (`configs/current.yaml`). **The default model** (`configs/config.yaml`) has 8 classes (Slowhttptest and Slowloris merged into "Slow DoS") and a threshold calibrated on Normal validation flows with a 5% budget (0.999895). Seed 42 only: accuracy 0.9926, macro F1 0.9804 (not comparable with the 9-class 0.9208), Normal flows flagged Unknown 5.93%, known flows flagged Unknown 5.06%, zero-day flows found 878 of 879. Details in section 5 and `METRICS_AND_STATUS.md`.

## 1. Summary
| | |
|---|---|
| Model | XGBoost multi-class gradient-boosted trees (`src/models/xgboost_model.py`), 400 trees, max depth 8, learning rate 0.08, balanced class weights raised to the power 0.5 (`class_weight_power`); parameters in `configs/config.yaml` (`model.params`) |
| Task | Classify a network flow into one of 9 known classes (DDoS, DoS GoldenEye, DoS Hulk, DoS Slowhttptest, DoS Slowloris, FTP-Patator, Normal, Portscan, SSH-Patator) **or flag it as Unknown** (possible zero-day attack) |
| Input | 58 numeric CICFlowMeter flow features (the decorrelated pool; list in `handoff/checkpoints/feature_lists.json`), standardised by a `Preprocessor` fitted on the training part only |
| Output | Class probabilities (columns in alphabetical class order, `handoff/checkpoints/class_mapping.json`), the predicted class, and an Unknown flag when the largest probability is below the validation threshold |
| Training data | Corrected CIC-IDS2017 (`data/DATASETS.md`); first 75% of each class by capture time, capped at 100,000 flows per class; about 305,000 training flows (Normal 77,346; Hulk 81,251; Portscan 72,246; DDoS 60,158; GoldenEye 5,675; Slowloris 2,894; FTP-Patator 2,979; SSH-Patator 2,220; Slowhttptest 635) |
| Evaluation data | Last 24% of each class by capture time (440,580 flows) and 879 held-out zero-day flows (Botnet 729, Web Attack 103, Infiltration 36, Heartbleed 11) |
| Open-set rule | Unknown if the largest class probability is below the 5% quantile of the known **validation** flows' largest probability (threshold chosen on validation data only) |
| Reproduce | seeds 42-46; `python pipelines/run_feature_reduction_study.py --step run ...` (README.md section 4) |
| Intended use | Research on explainable NIDS (zero-day detection, explanations, feature reduction, cross-dataset generalisation). **Not validated for operational deployment** |

## 2. Performance (58 features, mean +- std over 5 seeds, temporal test split)
Closed-set, per class:

| class | precision | recall | F1 |
|---|---|---|---|
| DDoS | 1.000 ± 0.000 | 0.999 ± 0.000 | 0.999 ± 0.000 |
| DoS GoldenEye | 0.998 ± 0.001 | 0.997 ± 0.000 | 0.997 ± 0.000 |
| DoS Hulk | 0.999 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| DoS Slowhttptest | 0.500 ± 0.061 | 0.652 ± 0.149 | 0.564 ± 0.091 |
| DoS Slowloris | 0.901 ± 0.041 | 0.694 ± 0.001 | 0.784 ± 0.016 |
| FTP-Patator | 0.999 ± 0.000 | 0.999 ± 0.002 | 0.999 ± 0.001 |
| Normal | 0.999 ± 0.000 | 0.994 ± 0.002 | 0.997 ± 0.001 |
| Portscan | 0.941 ± 0.020 | 0.998 ± 0.000 | 0.968 ± 0.010 |
| SSH-Patator | 1.000 ± 0.000 | 0.959 ± 0.003 | 0.979 ± 0.002 |

Overall: accuracy 0.9943 +- 0.0016, macro F1 0.9208 +- 0.0105, Normal false-positive rate 0.56% +- 0.20% (0.32% when the flows the dataset authors flag as "Attempted" are excluded), expected calibration error 0.0049 +- 0.0016. Macro F1 is held down by the two slow-DoS classes (see section 4).

Open-set: **99.6% +- 1.0% of the zero-day flows are flagged Unknown** (per seed 1.00 1.00 1.00 1.00 0.98), zero-day AUROC 0.991. The price is a **false-Unknown rate of 7.7% +- 0.9% on known test flows** against the 5% design target (the train-to-test shift pushes known flows toward lower confidence); for these flows a human or a second stage has to decide.

Per class, **mean over the five seeds** (`results/experiments/open_set_thresholds_v1/per_class.csv`; the reference model alone, seed 42, is the worst seed: `reference_checkpoint/false_unknown_by_class.csv`): the share of **known** test flows sent to Unknown by the global rule is Hulk 1.9%, Portscan 2.5%, DDoS 2.8%, Normal 8.6%, FTP-Patator 14%, GoldenEye 36%, **Slowloris 76% (std 9), SSH-Patator 60% (std 28; 29% to 100% across seeds) and Slowhttptest 100%**. The overall 7.7% is dominated by the three large classes. The validation-quantile threshold is about 0.99995, so any class the model is not near-certain about is sent to a human: the open-set rule trades the closed-set classification of the rare classes (SSH-Patator closed-set recall 0.96) for catching zero-days. Report both numbers together. A class-aware threshold does not fix it (`EXPERIMENTS.md` section 11).

Smaller feature sets (same study, full tables in `EXPERIMENTS.md`): accuracy stays 0.993-0.995 down to 15 features, zero-day detection holds to 25 features (0.999) and drops to 0.77 +- 0.24 at 20 and 0.87 +- 0.11 at 15 features, depending strongly on the seed.

Zero-day detection by family is dominated by Botnet (83% of the 879 flows); see `results/experiments/feature_reduction_v1/report/zero_day_by_family.csv` before claiming anything about a single family.

### Closed-set vs deployed (open-set) performance
The tables above are **closed-set**: each known test flow is forced into one of the 9 classes (there is no Unknown and no zero-day flow). The **deployed** system also rejects flows below the open-set threshold, which changes what an operator sees, most for the rare classes: for the seed-42 reference model Slowhttptest (418 flows) and SSH-Patator (711) are **never** returned under their own name (closed-set recall 0.50 and 0.97, all of their flows called Unknown), Slowloris keeps 13.5% (closed-set 0.69), GoldenEye 60% (0.997), Normal 89.7% (0.992); all 879 zero-day flows are called Unknown. The deployed system almost never names a wrong class (1 known flow of 440,580): its errors are rejections. Full matrix with counts, class support and rejection rates, a separate zero-day view and the reconciliation with every stored report: `results/experiments/open_set_confusion_v1/RESULTS.md` (`EXPERIMENTS.md` section 15). One seed: the 5-seed mean rejection of SSH-Patator is 0.60, zero-day detection 0.996.

## 3. Explanations
SHAP values (TreeExplainer, exact for trees) are turned into a short narrative with a suggested action by `src/xai/narrative_generator.py` (classic or class-relative style). Measured on this model (EXPERIMENTS.md section 12; automated, **no human rating**): SHAP additivity exact to 1.8e-5; removing the top-5 SHAP features lowers the predicted-class probability by 0.75 more than removing random ones (5 of 5 seeds, also on shifted flows), but only 0.047 for Normal predictions and 0.28 for Unknown flags; narrative checks (quoted probability, cited features in the SHAP top 5, cue wording, remediation text, label statement) pass at 1.000, **but the cue direction agrees with the SHAP-vs-value relation in only 82% of cases (GoldenEye 48%, FTP-Patator 43%)**; the remediation advice is backed by the model's top reason for all DoS, DDoS and Patator classes and only weakly for Portscan; explanations of the Normal-to-Portscan false positives are faithful and the model is not confidently wrong on them (AUROC 0.994 against true Portscan, 97% already flagged Unknown). For rejected flows the narrative names the closest known class, its probability and the rejection threshold instead of a confidence.

## 4. Known limits
- **One lab, one week.** The data is a single synthetic testbed; results say nothing about other networks until the cross-dataset study is done. Cross-dataset results from the previous dataset are not transferable to this model.
- **Slow DoS is weak**: Slowhttptest F1 0.56 and Slowloris F1 0.78, because the late phase of each attack is missing from training; see `ERROR_ANALYSIS.md`. Counted as one "slow DoS" alert class the two reach recall 0.92 and precision 0.99 (5-seed means; `EXPERIMENTS.md` section 16, a reporting view; attack -> Normal misses are unchanged). A retrained model with this merged class is available as the label scheme `slow_dos` (`EXPERIMENTS.md` section 16b, checkpoint `handoff/checkpoints/reference_slow_dos/`, seed 42: accuracy 0.9926, macro F1 0.9804), but deployed, 70.8% of slow-DoS flows are still called Unknown.
- **Normal -> Portscan** false positives (0.56%): 43% are "Attempted" flows relabelled Normal by project policy.
- **Zero-day evidence is thin**: 879 flows, 83% Botnet, Heartbleed only 11 flows.
- **Open-set threshold** (about 0.99995) sends 7.7% of known test flows to Unknown at a 5% target (9.25% for the seed-42 reference model), and most flows of the rare classes (Slowhttptest 100%, Slowloris 76%, SSH-Patator 60% on average over seeds, GoldenEye 36%); at 20 or fewer features zero-day detection is unreliable. A class-aware threshold was tested and does not fix this (EXPERIMENTS.md section 11); calibrating the threshold on the Normal validation flows instead of all validation flows (variant `normal5`, section below; the owner's choice) brings it to 5.0-5.2% of known flows and 5.7-6.2% of Normal flows, at a small cost in zero-day detection.
- **Temporal test = the end of each attack**: errors are measured on the hardest part of each class; a random split would report 0.9999 and is misleading.
- **No adversarial evaluation**, no robustness testing against evasion, no latency or throughput measurement for production.
- Rankings use mutual information and decorrelation computed on the training part; a different dataset needs them recomputed.

## 5. Checkpoint
### Default model: merged `slow_dos` scheme, threshold calibrated on Normal flows (since 2026-12-01)
`configs/config.yaml` now defaults to `data.label_scheme: slow_dos` (8 classes: Slowhttptest and Slowloris merged into "Slow DoS"), `open_set.calibration: normal` with a 5% budget, and `feature_selection.variant_tag: _normal5`. Everything that reads the default config uses them: the dashboard, `pipelines/train_pipeline.py`, `pipelines/run_model.py` (any model type), the studies. Artifacts and results carry the suffix `_slow_dos_normal5`. Committed in `handoff/checkpoints/reference_slow_dos_normal5/` with the record `reference_model_slow_dos_normal5.json` (SHA-256 of every file); seed 42, 58 features, closed-set accuracy 0.9926, macro F1 0.9804; on the test split Normal false alarms 5.9%, known flows flagged Unknown 5.06%, zero-day detected 878 of 879 (`results/confusion_matrices/slow_dos_normal5/xgboost/`, `METRICS_AND_STATUS.md`).
```
mkdir models_saved\xgboost                                                                # Linux/macOS: mkdir -p models_saved/xgboost
copy handoff\checkpoints\reference_slow_dos_normal5\* models_saved\xgboost\                  # Linux/macOS: cp handoff/checkpoints/reference_slow_dos_normal5/* models_saved/xgboost/
python scripts/make_reference_checkpoint.py --check                                      # SHA-256 first, then the numbers against the record (needs the dataset; ~2 min)
```
The frozen 9-class reference (original threshold rule, the baseline of all stored results) is one config away: `XAI_IDS_CONFIG=configs/current.yaml` (written by `python scripts/make_scheme_config.py current`); the other variants are `configs/slow_dos.yaml`, `configs/current_normal5.yaml`, `configs/current_seed44.yaml`. The seed-44, normal5 and slow_dos sections below describe those variants; the sizes and numbers quoted for "the reference model" are the 9-class one.

### Frozen 9-class reference model
The reference model is committed in `handoff/checkpoints/reference/` (4 MB: `xgboost_58_closed.json`, `preprocessor_58.pkl`, `open_set_58.json`, `calibration_58.json`, `class_reference_58.npz`); `handoff/checkpoints/reference_model.json` records the SHA-256 of every file, the library versions, the commit and what it reproduces. **Reproduces the pilot's seed-42 fit exactly** (accuracy 0.9921, macro F1 0.9089, Normal false-positive rate 0.0082, zero-day detection 1.0, on the 440,580 test flows and 879 zero-day flows). Install and verify:
```
mkdir models_saved\xgboost                                          # Linux/macOS: mkdir -p models_saved/xgboost
copy handoff\checkpoints\reference\* models_saved\xgboost\          # Linux/macOS: cp handoff/checkpoints/reference/* models_saved/xgboost/
XAI_IDS_CONFIG=configs/current.yaml python scripts/make_reference_checkpoint.py --check      # (cmd: set XAI_IDS_CONFIG=configs/current.yaml first) SHA-256 first, then the metrics against the pilot (needs the dataset; ~2 min)
```
`preprocessor_58.pkl` is a joblib pickle: load it only after the SHA-256 matches the record (the script does this). To retrain instead of using the committed files: `XAI_IDS_CONFIG=configs/current.yaml python scripts/make_reference_checkpoint.py` (about 3 minutes). The dashboard serves this model with the same `XAI_IDS_CONFIG` (`dashboard.feature_set: "58"`); without it the dashboard serves the default model above.

### Reference model of seed 44 (a tagged variant; the seed-42 checkpoint above stays the reference)
`handoff/checkpoints/reference_seed44/` with its record `reference_model_seed44.json` (SHA-256 of every file). Trained with `XAI_REFERENCE_SEED=44 python scripts/make_reference_checkpoint.py` (files and record carry the suffix `_seed44`, so the seed-42 files are never touched) and **reproduces the pilot's seed-44 fit exactly**: accuracy 0.9946, macro F1 0.9308, Normal false-positive rate 0.0053, zero-day detection 1.000; its own open-set threshold is 0.999929 and it flags 6.8% of the known test flows as Unknown (seed 42: 9.25%). To serve it in the dashboard copy its files to `models_saved/xgboost/` and run with `XAI_IDS_CONFIG=configs/current_seed44.yaml` (generated by `python scripts/make_scheme_config.py current 44`); API against an independent computation on the 60 sample flows: all five checks 1.0 (`results/experiments/reference_checkpoint_seed44/`).
**How the seed was chosen:** by the project owner after seeing the 5-seed table, not by a validation criterion. Seed 44 is the third best of the five on the test split (seed 45 is the best, seed 42 the weakest), so this checkpoint is **one seed**: quote the 5-seed mean +- std as the headline result.

### Open-set threshold calibrated on Normal flows (variant `normal5`, the owner's choice)
**The problem:** the original rule sets the threshold at the 5% quantile of ALL validation flows. The validation split is 28% Normal and 72% well-separated attacks (33% Portscan, 26% Hulk, 13% DDoS) and has no flows of GoldenEye, Slowloris, FTP-Patator or SSH-Patator; the test period is 78% Normal. Normal flows are rejected about 10% of the time, so a "5%" target realised 9.25% of known flows (seed 42; 6.8-9.25% over the five seeds). Mostly a class-mix effect, not drift: at the same threshold Normal is rejected 9.7% on validation and 10.3% on test.
**The fix:** `open_set.calibration: normal` (default stays `all_known`) makes the target a share of the NORMAL validation flows (`select_normal_threshold`, known data only). Variant checkpoint `handoff/checkpoints/reference_normal5/` (same model, tagged `_normal5`, record `reference_model_normal5.json`; `configs/current_normal5.yaml` from `python scripts/make_scheme_config.py current normal5`); the original threshold of the reference checkpoint stays the frozen reference.

| (test split, thresholds from validation only) | seed 42, original | seed 42, `normal5` | seed 44, original | seed 44, `normal5` |
|---|---|---|---|---|
| Normal flows flagged Unknown | 10.3% | **6.2%** | 7.5% | **5.7%** |
| all known flows flagged Unknown | 9.25% | **5.2%** | 6.8% | **5.0%** |
| known flows flagged (count) | 40,752 | 23,094 | 29,944 | 22,161 |
| zero-day flows detected (879) | 1.000 | 0.998 (877; Botnet 727/729) | 1.000 | 0.989 (Infiltration 27/36) |
| precision of Unknown | 0.021 | 0.037 | 0.029 | 0.038 |
| seed 42 deployed recall, rare classes (SSH / Slowloris / GoldenEye / FTP) | 0.00 / 0.14 / 0.60 / 0.80 | **0.95 / 0.49 / 0.80 / 0.99** | | |

**Reading:** the realised Normal rate is 1.15-1.24 times the 5% budget (the rest is real drift), against about 2 times before; the Normal false alarms fall 40% (seed 42) and 23% (seed 44), and the rare classes keep their names far more often. The cost is a little zero-day detection, mostly Infiltration (36 flows). Two seeds only. The original calibration is kept as the frozen 9-class reference (`configs/current.yaml`); the Normal-5% calibration is now the default (see the start of this section).
