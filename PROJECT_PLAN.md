# XIDS Capstone: Project Plan (corrected CIC-IDS2017 version)

Revised after the project moved from UNSW-NB15 to the corrected CIC-IDS2017. The earlier plan (UNSW-era findings and numbers) is kept verbatim in [handoff/legacy/PROJECT_PLAN_unsw_era.md](handoff/legacy/PROJECT_PLAN_unsw_era.md). Current results and status are in [handoff/](handoff/README.md).

## Overview
XIDS (Explainable AI-based Network Intrusion Detection System) classifies network flows into Normal and seven attack classes (the default 8-class scheme merges Slowhttptest and Slowloris into "Slow DoS"; the frozen reference has eight attack classes), flags flows it cannot place as *Unknown* (possible zero-day attacks), and explains each prediction in plain language with SHAP values and a suggested remediation. The project is research-led: it also reports candidly where methods fail.

**Team:** Ashwani, Anjali, Anshu, Ashika, Samiksha Tiwari.

## Why the dataset changed
On UNSW-NB15's official split every model stalled at about 0.74 accuracy: train and test Normal flows are distinguishable (AUC 0.81-0.84 even block-grouped), 34-44% of rows are duplicates, and the best accuracy any classifier could reach was about 0.91. The corrected CIC-IDS2017 (relabelled and regenerated from the PCAPs by Liu et al., CNS 2022) removed this ceiling (accuracy 0.994 on the same kind of temporal split). Details: [handoff/EXPERIMENTS.md](handoff/EXPERIMENTS.md) sections 2-3.

## Objectives and research novelties
| # | Novelty | Status |
|---|---|---|
| 1 | Open-set / zero-day detection (confidence threshold chosen on validation data only) | Evidence done (5 seeds). Re-run of the rotation study pending |
| 2 | Human-centred actionable explanations (SHAP -> narrative -> remediation) | Code migrated; evaluation on the new data pending (Phase 4) |
| 3 | Feature selection and explanation stability | Evidence done (5-seed controlled study with random and worst-N baselines) |
| 4 | Cross-dataset generalisation | Redesign approved: corrected CIC-IDS2017 <-> CSE-CIC-IDS2018, all 83 features shared; not run (Phase 5) |

## Datasets
Corrected CIC-IDS2017 (primary, in use) and corrected CSE-CIC-IDS2018 (cross-dataset target, to be streamed, not stored). Sources, checksums and preprocessing: [handoff/data/DATASETS.md](handoff/data/DATASETS.md). Label harmonisation decisions for the cross-dataset study: FTP-/SSH-Patator merged with the 2018 BruteForce classes; LOIC-HTTP, LOIC-UDP and HOIC merged into DDoS; Portscan stays 2017-only; Heartbleed <-> Heartleech merged only after verification; Attempted flows treated as Normal in both datasets and reported with and without; target test data kept isolated from feature selection, alignment, calibration and few-shot training; shared-class classification, target-exclusive attack detection and zero-day detection reported separately.

## System architecture
See [handoff/ARCHITECTURE.md](handoff/ARCHITECTURE.md): data loader -> temporal split -> training-only feature selection -> model (XGBoost reference) -> closed-set decision, open-set Unknown rule, SHAP narratives -> results and dashboard.

## Model comparison plan
XGBoost is the reference. Random Forest, LightGBM, MLP and Logistic Regression are to be run on the same split, seeds and feature tiers and compared with paired seeds and effect sizes; see [ONBOARDING.md](ONBOARDING.md). Unmerged results exist on the branches `model/lightgbm`, `model/logistic_regression` and `model/random_forest`; they use different label schemes and threshold rules, so they must be re-run on the default setup (8 classes, Normal-5% threshold) before they are compared with XGBoost.

## Validation and rigor
- Temporal split inside every class; the test set is identical for every seed and model and its hash is recorded.
- Feature ranking, correlation filtering, class weights and thresholds use training and validation data only; no test or zero-day flow is used for any choice.
- Five paired seeds (42-46); mean +- std, paired differences with intervals and effect sizes; Wilcoxon with Holm correction (the smallest attainable p is 0.0625 with five seeds, so intervals carry the evidence).
- Random-subset and worst-N baselines for every feature tier; per-fit integrity checks; a SHA-256 manifest of the frozen baseline.
- Pre-registered decision rules for fix experiments; deviations logged.

## Remaining work
Authoritative list, by phase, in [handoff/HANDOFF.md](handoff/HANDOFF.md). In short:
- [ ] Phase 2: dataset-independent pipeline, removal of the UNSW code, test-suite migration, `--model` option for the studies
- [ ] Phase 3: dashboard on the new model, reference checkpoint, reproducibility check
- [ ] Phase 4: novelty-2 evidence (narratives, SHAP faithfulness) and open-set rotation re-run
- [ ] Phase 5: cross-dataset experiment (corrected CIC-IDS2017 <-> CSE-CIC-IDS2018)
- [ ] Phase 6: fresh-clone acceptance test and final handoff
- [ ] Teammates' model comparison (RF, LightGBM, MLP, LR) on the new split
- [ ] Postponed by decision: seeds 47-51, extra random draws, mechanism probe, 2x2 factorial of decorrelation and balanced sampling

## Timeline
*(Not derivable from the repository; carried over unchanged from the earlier plan.)*
Review 1: data preprocessing, baseline XGBoost, taxonomy validation: completed. Review 2: multi-model comparison, explainability validation, open-set threshold tuning: in progress. Review 3: dashboard integration, cross-dataset analysis, final evaluation and report: planned.

## References
1. Liu, L., Engelen, G., Lynar, T., Essam, D., & Joosen, W. (2022). Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018. *IEEE CNS*.
2. Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization. *ICISSP*, 1, 108-116.
3. Moustafa, N., & Slay, J. (2015). UNSW-NB15: A comprehensive data set for network intrusion detection systems. *MilCIS*, IEEE (first version of the project).
4. Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. *NeurIPS*, 30.
5. Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *KDD*, 785-794.
6. Ke, G., et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. *NeurIPS*, 30.
7. Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1), 5-32.
