# Model card: reference XGBoost classifier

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

Per class (the reference model, seed 42, `results/experiments/reference_checkpoint/false_unknown_by_class.csv`): the share of **known** test flows sent to Unknown is Portscan 1.6%, Hulk 2.8%, DDoS 3.5%, Normal 10.3%, FTP-Patator 20%, GoldenEye 40%, Slowloris 87%, **Slowhttptest 100% and SSH-Patator 100%** (the overall 9.25% is dominated by the three large classes). The validation-quantile threshold is 0.99995, so any class the model is not near-certain about is sent to a human: the open-set rule trades the closed-set classification of the rare classes (SSH-Patator closed-set recall 0.96) for catching zero-days. Report both numbers together.

Smaller feature sets (same study, full tables in `EXPERIMENTS.md`): accuracy stays 0.993-0.995 down to 15 features, zero-day detection holds to 25 features (0.999) and drops to 0.77 +- 0.24 at 20 and 0.87 +- 0.11 at 15 features, depending strongly on the seed.

Zero-day detection by family is dominated by Botnet (83% of the 879 flows); see `results/experiments/feature_reduction_v1/report/zero_day_by_family.csv` before claiming anything about a single family.

## 3. Explanations
SHAP values (TreeExplainer, exact for trees) are turned into a short narrative with a suggested action by `src/xai/narrative_generator.py` using the feature descriptions and per-class remediation text in the config. SHAP importance rankings are stable across seeds (Spearman 0.95-0.99 between seeds). **The narratives themselves have not been evaluated on this dataset yet** (no human study or faithfulness result on the new data: HANDOFF.md, Phase 4).

## 4. Known limits
- **One lab, one week.** The data is a single synthetic testbed; results say nothing about other networks until the cross-dataset study is done. Cross-dataset results from the previous dataset are not transferable to this model.
- **Slow DoS is weak**: Slowhttptest F1 0.56 and Slowloris F1 0.78, because the late phase of each attack is missing from training; see `ERROR_ANALYSIS.md`.
- **Normal -> Portscan** false positives (0.56%): 43% are "Attempted" flows relabelled Normal by project policy.
- **Zero-day evidence is thin**: 879 flows, 83% Botnet, Heartbleed only 11 flows.
- **Open-set threshold** (0.99995 for the reference model) sends 9% of known test flows to Unknown at a 5% target, and almost all flows of the rare classes (Slowhttptest, SSH-Patator 100%, Slowloris 87%, GoldenEye 40%); at 20 or fewer features zero-day detection is unreliable. A class-aware threshold (the per-class rule of the open-set boost study) is the obvious next experiment.
- **Temporal test = the end of each attack**: errors are measured on the hardest part of each class; a random split would report 0.9999 and is misleading.
- **No adversarial evaluation**, no robustness testing against evasion, no latency or throughput measurement for production.
- Rankings use mutual information and decorrelation computed on the training part; a different dataset needs them recomputed.

## 5. Checkpoint
The reference model is committed in `handoff/checkpoints/reference/` (4 MB: `xgboost_58_closed.json`, `preprocessor_58.pkl`, `open_set_58.json`, `calibration_58.json`, `class_reference_58.npz`); `handoff/checkpoints/reference_model.json` records the SHA-256 of every file, the library versions, the commit and what it reproduces. **Reproduces the pilot's seed-42 fit exactly** (accuracy 0.9921, macro F1 0.9089, Normal false-positive rate 0.0082, zero-day detection 1.0, on the 440,580 test flows and 879 zero-day flows). Install and verify:
```
mkdir models_saved\xgboost                                          # Linux/macOS: mkdir -p models_saved/xgboost
copy handoff\checkpoints\reference\* models_saved\xgboost\          # Linux/macOS: cp handoff/checkpoints/reference/* models_saved/xgboost/
python scripts/make_reference_checkpoint.py --check                # SHA-256 first, then the metrics against the pilot (needs the dataset; ~2 min)
```
`preprocessor_58.pkl` is a joblib pickle: load it only after the SHA-256 matches the record (the script does this). To retrain instead of using the committed files: `python scripts/make_reference_checkpoint.py` (about 3 minutes). The dashboard serves this model (`dashboard.feature_set: "58"`).
