# Experiments: methodology and findings

Everything that was run, how, and what it showed. Numbers are mean ± std over seeds 42-46 unless stated; each section names the folder with the files they come from. The conclusions are scoped to this dataset (corrected CIC-IDS2017, one lab, one capture week).

## 1. Methodology

**Data and split.** Corrected CIC-IDS2017, 83 features, exact duplicates removed, nine known classes and four held-out zero-day families (`data/DATASETS.md`). The test set is a **temporal split inside each class** (first 75% by capture time train, 1% gap, last 24% test) and does not depend on the seed. Consequence: the test period of an attack is its *end*, which matters for the error analysis (section 8).

**Seeds and pairing.** A seed changes the model seed (XGBoost's row/column subsampling), which training rows survive the per-class cap, and the validation blocks; the test set is fixed. All comparisons pair the same seed across arms and methods. Standard seeds 42-46.

**Metrics.** *Closed-set*: accuracy, macro F1, per-class precision/recall/F1, Normal false-positive rate (Normal flows called any attack), ECE, ROC/PR-AUC, computed on the known classes of the test split. *Open-set*: a flow is flagged Unknown when its largest class probability is below the 5% quantile of the known **validation** flows' largest probability; zero-day detection = share of the 879 held-out zero-day flows flagged; zero-day AUROC; the false-Unknown rate on known test flows (it exceeds the 5% target because of the train-to-test shift). Closed-set and open-set results are always reported separately.

**Statistics.** Mean, sample std (ddof 1), median, min-max per cell; paired differences with a 95% t-interval and Cohen's d_z; Wilcoxon signed-rank with Holm correction. With 5 seeds the smallest attainable two-sided Wilcoxon p is 0.0625, so effect sizes and intervals carry the evidence.

**Integrity.** The frozen baseline is protected by a SHA-256 manifest; every fit of the controlled studies checks class order, probability sums, confusion-matrix-vs-accuracy and test-set identity (ARCHITECTURE.md section 6); new experiments write to a new folder and are resumable.

## 2. Why the project moved off UNSW-NB15 (history; recoverable from tag `pre-cic-switch`)
On the official UNSW-NB15 split accuracy stalled at 0.74 and the Normal false-positive rate at about 0.29 for every model. Diagnostics showed the cause was the dataset: a classifier separates training-Normal from test-Normal flows with AUC 0.81-0.84 even with block-grouped folds, 34-42% of rows are exact duplicates, and the best accuracy any classifier could reach was about 0.91. A teammate's independent pipeline on the same data showed the same validation-to-test gap (0.852 -> 0.784).

## 3. First corrected-CIC experiment (`results/cic_improved/`, `scripts/run_cic_improved.py`)
Three splits on the corrected data: temporal (accuracy 0.9933, macro F1 0.928, Normal false-positive rate 0.66%), temporal-by-day for Normal flows (0.9943, 0.909, 0.53%) and random (0.9999, 0.999, 0.00%; optimistic because neighbouring flows leak). The accuracy ceiling (identical feature vectors can only get one label) is 1.0, against 0.91-0.92 on UNSW. The weak spots already visible: Slowhttptest recall 0.47 and Slowloris 0.67 under the temporal split.

## 4. Original feature-tier study (the frozen baseline: `results/metrics/xgboost/`; its tier plots are in `results/experiments/baseline_9class_plots/`, the four study plots are still in `results/plots/xgboost/`)
XGBoost on the top-N features of a mutual-information ranking (random 20k-row sample, no decorrelation), N = 83, 40, 30, 20, 15, five seeds, SHAP importance per fit, and open-set scores. Closed-set accuracy stays at 0.992-0.995 for every N; zero-day detection holds down to 30 features and collapses at 20 and 15 (0.51 ± 0.36 and 0.50 ± 0.39, bimodal across seeds: 0.2 on some seeds, 0.9 on others). This result motivated the controlled study below.

## 5. Controlled feature-reduction study (`results/experiments/feature_reduction_v1/`, record in `EXPERIMENT.md` there)

**Design.** Features ranked once on the *training* part (class-balanced sample, mutual information), then redundant features removed greedily at |Pearson r| > 0.95: 83 -> **58 features** (49 at 0.90, 71 at 0.99). Tiers = whole pool, 40, 30, 25, 20, 15. Arms (28 fits per seed, 140 for five seeds): **A** decorrelated + class-balanced ranking (the proposed method), **A baselines** (one random subset and the worst-N subset per tier), **C** = A without `dst_port`, **D** = the original ranking (it reproduces the frozen baseline *exactly*: maximum difference 0.0 over 35 tier-metric rows x 5 seeds). Deviations from the plan are listed in that folder's `EXPERIMENT.md`.

**Closed-set** (arm A, ranked):

| features | accuracy | macro F1 | Normal false-positive rate | ECE |
|---|---|---|---|---|
| 58 (whole pool) | 0.9943 ± 0.0016 | 0.9208 ± 0.0105 | 0.0056 ± 0.0020 | 0.0049 ± 0.0016 |
| 40 | 0.9946 ± 0.0017 | 0.9196 ± 0.0108 | 0.0052 ± 0.0021 | 0.0048 ± 0.0016 |
| 30 | 0.9954 ± 0.0018 | 0.9274 ± 0.0084 | 0.0045 ± 0.0023 | 0.0046 ± 0.0015 |
| 25 | 0.9926 ± 0.0004 | 0.9179 ± 0.0076 | 0.0079 ± 0.0006 | 0.0068 ± 0.0006 |
| 20 | 0.9926 ± 0.0006 | 0.9097 ± 0.0139 | 0.0075 ± 0.0007 | 0.0067 ± 0.0006 |
| 15 | 0.9926 ± 0.0006 | 0.9102 ± 0.0133 | 0.0076 ± 0.0007 | 0.0066 ± 0.0006 |

**Open-set** (arm A, ranked):

| features | zero-day detection | per seed (42-46) | zero-day AUROC | false-Unknown on known test flows (target 0.05) |
|---|---|---|---|---|
| 58 (whole pool) | 0.996 ± 0.010 | 1.00 1.00 1.00 1.00 0.98 | 0.991 ± 0.002 | 0.077 ± 0.009 |
| 40 | 0.995 ± 0.010 | 1.00 1.00 1.00 1.00 0.98 | 0.989 ± 0.003 | 0.079 ± 0.011 |
| 30 | 0.997 ± 0.007 | 1.00 1.00 1.00 1.00 0.98 | 0.995 ± 0.001 | 0.088 ± 0.008 |
| 25 | 0.999 ± 0.002 | 1.00 1.00 1.00 1.00 1.00 | 0.994 ± 0.002 | 0.087 ± 0.007 |
| 20 | 0.769 ± 0.239 | 0.65 0.93 0.40 0.91 0.95 | 0.935 ± 0.023 | 0.098 ± 0.009 |
| 15 | 0.868 ± 0.108 | 0.68 0.93 0.88 0.93 0.92 | 0.947 ± 0.015 | 0.095 ± 0.007 |

**Explanation stability** (SHAP importance rankings, arm A):

| features | Spearman vs whole-pool model (same seed) | Spearman, same features, other seed | top-10 overlap (Jaccard) vs whole pool |
|---|---|---|---|
| 58 (whole pool) | 1.000 | 0.984 | 1.00 |
| 40 | 0.988 | 0.967 | 0.89 |
| 30 | 0.945 | 0.970 | 0.73 |
| 25 | 0.950 | 0.965 | 0.79 |
| 20 | 0.875 | 0.975 | 0.49 |
| 15 | 0.853 | 0.970 | 0.47 |

**Findings.**
1. *Feature reduction is free in the closed-set*: accuracy 0.9926-0.9954 and macro F1 0.91-0.93 at every tier, differences inside seed noise. The Normal false-positive rate has two regimes (0.45-0.56% at 30 features and more, 0.75-0.79% at 25 and fewer, in every arm).
2. *Zero-day detection holds to 25 features and collapses at 20.* Decorrelation moves the collapse from about 30 features (arm D: 0.97 at 30 and 25, 0.51 at 20) to 20 features, and the 20/15-feature results stay seed-dependent. Features ranked 21-24 (`subflow_fwd_bytes`, `fwd_psh_flags`, `down_up_ratio`, `psh_flag_count`) are removed exactly there (a hypothesis; the mechanism probe that would test it was postponed).
3. *Does the ranking beat random and worst-N?* Against worst-N, clearly (F1 0.84 / 0.78 / 0.52 / 0.33 at 30 / 25 / 20 / 15 features). Against one random subset of the same pool, **not on the closed-set at any tier**; on zero-day detection only at 25 features (0.999 vs 0.44 ± 0.34). The pre-registered rule for raising the random draws to 3 fired for 14 of 15 tier-metric cells. Mutual-information rank is not a good predictor of closed-set usefulness (the worst-ranked 40 features do as well as the best 40); what matters is removing duplicate features.
4. *`dst_port` is not the problem*: removing it leaves closed-set results unchanged and costs about 0.02 zero-day AUROC; its SHAP share is about 10%; the collapse also occurs without it.
5. *Explanations are stable across seeds* (0.95-0.99) and stay close to the whole-pool explanation down to 30 features; cross-seed stability is similar for the original ranking (0.95-0.99, `report/explanation_stability.csv`); agreement with the whole-pool explanation is lower for the original ranking (20 features: 0.727 against its 83-feature model vs 0.875 for arm A against its 58-feature model; the references differ, so this is indicative only).
6. Known limits: five seeds, one random draw per tier, 879 zero-day flows of which 83% are Botnet.

## 6. ROC / AUC verification (`results/experiments/error_analysis_v1/roc_auc_verification/`)
29 of 29 independent checks pass: every per-class AUC is recomputed three ways (sklearn, trapezoid, a rank statistic written out), the ROC curves, confusion matrices and pilot metrics describe the same 440,580 flows and the same models, class order is right. A near-perfect ROC-AUC with low recall is real for rare classes: Slowhttptest has 418 positives against 440,162 negatives (AUC 0.9996, recall 0.50, precision 0.43; AUC against Normal alone 1.000, against Slowloris alone 0.847). Use precision-recall curves and per-class precision/recall.

## 7. Open-set studies
The open-set score study (max-softmax, entropy, margin, isolation forest and combinations; five seeds, 83 features; `results/metrics/xgboost/open_set_*_83f.csv`) is part of the frozen baseline. The rotation study (each class held out in turn) failed on its first run because rare zero-day families became "known" classes with no training rows; it was fixed (`data.excluded_attack_categories`) and **has not been re-run**. The open-set boost study is migrated and untested.

**Per-class false Unknowns (found when the reference checkpoint was built; restated with five seeds in section 11).** Per class, **mean over the five seeds** (`results/experiments/open_set_thresholds_v1/per_class.csv`; the reference model alone, seed 42, is the worst seed: `reference_checkpoint/false_unknown_by_class.csv`): the share of **known** test flows sent to Unknown by the global rule is Hulk 1.9%, Portscan 2.5%, DDoS 2.8%, Normal 8.6%, FTP-Patator 14%, GoldenEye 36%, **Slowloris 76% (std 9), SSH-Patator 60% (std 28; 29% to 100% across seeds) and Slowhttptest 100%**. The overall 7.7% is dominated by the three large classes. The validation-quantile threshold is about 0.99995, so any class the model is not near-certain about is sent to a human: the open-set rule trades the closed-set classification of the rare classes (SSH-Patator closed-set recall 0.96) for catching zero-days. Report both numbers together. A class-aware threshold does not fix it (`EXPERIMENTS.md` section 11). The overall rate of the pilot is reproduced exactly (seed 42: 0.0925); the five-seed tables above report only the overall rate.

## 8. Error analysis and fix experiments (`results/experiments/error_analysis_v1/ERROR_ANALYSIS.md`, summary in `handoff/ERROR_ANALYSIS.md`)
Three problems (Normal -> Portscan, Slowhttptest -> Normal, Slowloris <-> Slowhttptest) were diagnosed; 12 pre-registered candidates were tested on a temporal validation split; no fix is validated end to end (one replicated gain: Slowloris precision 0.901 -> 0.967). The baseline is kept.

## 9. Lessons that cost time (so you do not repeat them)
- **Validate the validation set.** The block-grouped validation split scores 0.9999 and cannot show the test errors, which live in the last minutes of each attack (not in the training period). A candidate that wins on such a validation set may not transfer.
- **Reproduce before comparing.** A re-implemented training path must reproduce the baseline probabilities bit for bit before any candidate is compared; row order changes XGBoost's model.
- **Thresholds do not transfer between models.** A probability threshold tuned for one model gave a 95% false-positive reduction in its own protocol and almost nothing on a differently trained model.
- **Count the label policy.** 43% of the Normal -> Portscan errors are flows the dataset authors flag as "Attempted"; report metrics with and without them.
- **Record decisions before running** (pre-registration) and log deviations; several bugs were caught only because a check aborted the run.

## 10. Not run (postponed on purpose)
Seeds 47-51 for the feature-reduction study; extra random draws; the mechanism probe (which of the features ranked 21-24 causes the zero-day collapse); the 2x2 factorial (decorrelation vs balanced-sampling effect); the choice of the open-set target on validation data with pseudo-unknown classes (section 11); a human rating of the narratives; the open-set boost study re-run on CIC (its summary script is migrated and tested); **the cross-dataset study** (HANDOFF.md, Phase 5).

## 11. Global vs class-aware open-set thresholds (Phase 4; `results/experiments/open_set_thresholds_v1/`, protocol `PREREGISTRATION.md` committed before the run)
**Question:** can the open-set rule stop rejecting legitimate Slowhttptest, SSH-Patator and Slowloris flows without substantially sacrificing zero-day detection? **Design:** the reference recipe, seeds 42-46, thresholds from validation data only, then one evaluation on the test split and the 879 zero-day flows. **A** = the pilot's global 5% quantile; **B** = per predicted class 5% quantile (global fallback under 50 validation flows); **C** = sensitivity over the target q and over absolute thresholds (reported, never used for selection). Every refit equals the pilot's fit (accuracy, macro F1, threshold, set hashes).

**Result (mean over 5 seeds, B − A, 95% interval): the class-aware rule does not meet the pre-registered criteria and is not recommended.**

| | A global | B class-aware | B − A |
|---|---|---|---|
| zero-day detection | 0.996 | 0.988 | −0.007 [−0.013, −0.002] |
| false-Unknown on known test flows | 0.077 | 0.060 | −0.018 [−0.026, −0.010] |
| zero-day AUROC / PR-AUC | 0.991 / 0.116 | 0.990 / 0.132 | −0.001 / +0.016 |
| open-set macro F1 (rejection = miss) | 0.726 | 0.774 | +0.048 |
| false-Unknown: Slowhttptest / Slowloris / SSH-Patator | 1.00 / 0.76 / 0.60 | 0.91 / 0.58 / 0.56 | −0.09 / −0.18 / −0.04 (intervals include 0) |
| false-Unknown: GoldenEye / Normal | 0.36 / 0.086 | 0.12 / 0.058 | −0.24 / −0.028 |
| false-Unknown: DDoS / Hulk / Portscan | 0.028 / 0.019 / 0.025 | 0.052 / 0.053 / 0.047 | +0.025 / +0.034 / +0.022 |

Criteria: (1) false-Unknown down by >= 0.20 for two of the three rare classes **not met**; (2) detection loss <= 0.05 met; (3) overall false-Unknown rise <= 0.02 met; (4) AUROC loss <= 0.02 met. **Findings:** (i) B equalises the rejection rate across classes (about 5% each): fewer rejections for GoldenEye, FTP-Patator and Normal, more for the large classes, and a lower detection of the 36 Infiltration flows (0.89 → 0.76, seed-sensitive under both rules). (ii) The rare classes' class-specific thresholds rest on 47-120 validation flows (the 50-flow minimum was met in 1-3 of 5 seeds) and on validation flows that are easier than the test period. (iii) **A and B lie on the same trade-off curve** (`figures/tradeoff_curves.png`): with a threshold on the maximum probability, the three rare classes keep a false-Unknown rate of at least about 0.27 wherever zero-day detection is still above 0.75. Their late-phase test flows look as uncertain to the model as novel attacks. (iv) Exploratory, on the test split: lowering the global target from 5% to 2% halves the overall false-Unknown rate (0.077 → 0.042) and cuts the rare classes' from 0.78 to 0.42 for 1.3 points of zero-day detection (0.996 → 0.983); this was seen on test data and must not be adopted as a tuned value; the valid way to choose it is on validation data with pseudo-unknown classes (not run). (v) Base rate: zero-days are 0.2% of the traffic, so only about 2.5% (A) / 3.2% (B) of the flows flagged Unknown are real zero-days. Full tables, per-class precision / recall / F1 (closed-set and with rejection), per-family detection and all sensitivity rows: `RESULTS.md`; reading and limitations: `ANALYSIS.md`.

## 12. Novelty 2: are the explanations faithful, consistent and useful? (Phase 4; `results/experiments/phase4/`, reference model, seeds 42-46)
**Scope and honesty.** Everything below is automated and quantitative; **no human has rated the narratives**, so no claim is made about how understandable or useful they are to an analyst, and the quality of a narrative is never inferred from how convincing it reads. What is measured: whether the SHAP values explain the model (faithfulness), whether the text says what the model and the data say (audit), whether the remediation advice is backed by the features the model used (coherence), and how explanations of false positives behave. Studies: `pipelines/run_xai_study.py --reference` (faithfulness, audit) and `run_narrative_study.py --reference` (narrative styles, false positives), summarised by `scripts/xai_summary.py`, `narrative_summary.py`, `remediation_consistency.py`; tables in `phase4/metrics/xgboost/*.md`, figures in `phase4/figures/`.

**12.1 SHAP faithfulness** (`xai_faithfulness_58f.md`; 300 flows per predicted class plus 200 flagged-Unknown flows per seed and source).
- *Additivity:* SHAP values plus the expected value reproduce the model's raw margin to **1.8e-5** (tolerance 1e-3) on 65,692 explained flows; none over tolerance.
- *Deletion:* replacing the top-5 SHAP features by the training median drops the predicted-class probability by **0.800** against 0.151 for 5 random features and 0.004 for the 5 least important; the predicted class flips in 82% of flows against 14% (random baseline row: 0.749 / 0.162 / 0.014). The declared primary metric (top minus random, k = 5) is **0.753 ± 0.020** (58 features), 0.735 ± 0.003 (30) and 0.460 ± 0.016 (15), with the interval above 0 in all 5 seeds at every tier (declared reading "faithful": yes). Sufficiency: the top-5 features alone restore the prediction (remaining probability drop 0.17, against 0.74 for random features).
- *Under the shift:* test minus validation flows +0.008 [−0.001, +0.017] at 58 features: not lost (the 15-feature model differs by −0.017, small).
- ***Where it is weak:*** per predicted class (`figures/faithfulness_per_class.png`) the metric is 0.87 DDoS, 0.82 Portscan / Hulk, 0.80 FTP-Patator, 0.74 GoldenEye, 0.70 Slowloris, 0.67 SSH-Patator, 0.46 Slowhttptest (45 flows per seed), **0.275 for flows flagged Unknown and 0.047 for Normal predictions (below the declared 0.05 minimum)**: for confident Normal flows many features carry the same evidence, so removing five barely changes the probability; the SHAP explanation of "why Normal" is therefore only weakly faithful by deletion.

**12.2 Narrative audit through the dashboard path** (`xai_audit_58f.md`; the dashboard service produces the narratives, which are checked against independent computations; 5 seeds, about 1,250 narratives).
- Passed at **1.000**: the quoted probability equals the model's (all flows), every cited feature is a positive top-5 SHAP feature (a), every cue word matches the flow's training z-score (b), the action text equals the configured text for the label (d), and no false statement about the label (e), including the new wording for rejected flows.
- **Directional consistency (f) is 0.823 ± 0.027, not 1.000:** in 17.7% of the determined cases the cue ("elevated", "reduced") contradicts the direction of the feature's SHAP-vs-value relation on the training flows (664 failures, all of this one kind). Per predicted class (`figures/narrative_audit.png`): SSH-Patator, Hulk and Portscan 1.00, Normal 0.97, Slowloris 0.91, Unknown 0.88, DDoS 0.75, **GoldenEye 0.48, FTP-Patator 0.43**. Example: a GoldenEye narrative says "elevated variation in the gap between destination packets" while, across GoldenEye training flows, the SHAP value of that feature falls as the value rises. The cue describes where the flow lies among all flows; the explanation says what the feature does for the class; for these classes the two can disagree, so the direction words of the narratives should not be trusted for them.
- 34% of cited numeric features read "typical" in the classic style. **The class-relative style** (clauses "higher than 97% of all flows; higher than 93% of DoS flows", a calibrated probability) removes them (0%), cites 3.1 instead of 4.7 features per narrative, every clause equals an independent computation (g: 1.000) and the calibrated number equals the temperature-scaled probability (1.000; temperature 1.09 ± 0.33, ECE raw 0.005 → 0.004); it does not change check (f), which is a property of the underlying features.
- An early version of the narrative run showed 1 quoted-probability failure per style: a bug in the AUDIT (a 3-decimal quote compared at one decimal), not in the narrative; fixed (`quoted_probability_ok`, with a test) and the narrative study re-run.

**12.3 Is the remediation advice consistent with the features that drove the decision?** (`remediation_consistency_58f.csv`, `figures/remediation_coherence.png`). The remediation texts claim a mechanism (Hulk floods with requests, Slowloris holds connections open, the Patator tools cause login failures, DDoS comes from many sources, a scan is reconnaissance). `scripts/remediation_consistency.py` maps each class to the feature families (`shift.feature_groups`) where its claim would show up (**a domain assumption of the author, declared and committed before any audit result was read**) and counts the narratives that cite such features. *Declared measure* (at least one cited feature in a justifying family): **100% of the narratives of every class, but chance is already 86-96%** (the families are large and 5 features are cited), so this measure is satisfied and nearly uninformative. *Exploratory stricter measures, added after seeing this:* the first-cited (top) reason lies in a justifying family in **100% of the narratives (97.6% Hulk) against a chance of 31-47%** for every class except **Portscan: 55% against 47%**; a majority of the cited features does so in 100% against 17-44% chance, except GoldenEye 74% against 42%. Reading: the advice for the DoS, DDoS and Patator classes is backed by the model's own reasons; the "reconnaissance" advice for Portscan is only weakly backed by its top reason. This shows internal coherence, not that the advice is operationally right.

**12.4 Explanations of false positives** (`narrative_falsepos_58f.md`; the Normal flows predicted as Portscan, the model's main false-positive sink, 1,930 flows per seed).
- *Faithful:* removing their top-5 SHAP features drops the (wrong) Portscan probability by 0.86 against 0.04 for random features (difference 0.82, 5 of 5 seeds), as for true Portscan flows (0.95); explanations of correct Normal flows are weak (0.064, 4 of 5 seeds), as in 12.1.
- ***Not confidently wrong:*** raw confidence of the false positives is 0.87 against 1.00 for true Portscan flows, and **1 − confidence separates them from true Portscan detections with AUROC 0.994** (from correct Normal flows: 0.983); **97% of them are already flagged Unknown** by the open-set rule. This reverses the earlier UNSW finding (false alarms were confidently wrong). The class-atypicality of the cited features does not separate them (AUROC 0.24-0.40).
- *What the narrative shows:* false positives and true Portscan flows cite the same top features (flow_bytes_s, dst_port, packet_length_std, fwd_packet_length_max), but the cue `total_tcp_flow_time` is cited in 99% of true Portscan narratives and 32% of the false positives: the one visible difference.
- Caution: this is one class of false positive on one test period; 43% of these flows are the dataset's "Attempted" flows (`ERROR_ANALYSIS.md`).

**12.5 Limits.** No human evaluation; the cue wording is not reliable for some classes (12.2); the remediation mapping is an assumption; Normal and Unknown explanations are the least faithful; the studies use the reference model only (RF, LR, MLP are not covered); faithfulness by deletion depends on the replacement baseline (reported for two baselines).

## 13. Open-set rotation (Phase 4; `results/experiments/phase4/metrics/xgboost/open_set_step2_83f.md`, `figures/open_set_rotation.png`)
The corrected rotation (each known attack class held out of training in turn, the other zero-day families excluded from the run, 83-feature pool, max-softmax at the 5% validation threshold, 5 seeds; the earlier run crashed because rare zero-day families became "known" classes without training rows). Detection / AUROC of the held-out class: Hulk, GoldenEye, Slowloris, Slowhttptest, DDoS, FTP-Patator **1.00 / 0.99-1.00**; the whole slow-DoS family held out as a unit 0.998 / 0.986; **SSH-Patator 0.84 ± 0.36 / 0.957; Portscan 0.51 ± 0.27 / 0.928** (the two classes the model confuses with remaining classes); mean over the eight single classes 0.918 / 0.982 (margin score 0.915 / 0.981, the pseudo-unknown-selected best). The false-Unknown rate on known test flows stays 6-9%. Reading: a never-seen volumetric or slow DoS class is detected reliably; a never-seen scan or brute-force class is often accepted as a known class. Caveats: the held-out class is evaluated on all of its flows; five seeds; the SSH-Patator and Portscan detection varies strongly with the seed. The summary scripts (`open_set_summary.py`, `open_set_boost_summary.py`) now take every class name from the config; their by-hand tests use the CIC classes.

## 14. Choosing the open-set target with pseudo-unknown validation (`results/experiments/open_set_pseudo_unknown_v1/`, protocol `PREREGISTRATION.md` committed before any run)
**Question:** can the target rate q be chosen on validation data alone, using pseudo-unknown classes (known attack classes withheld from an inner model: Portscan, DDoS, DoS Hulk, FTP-Patator), and is the result better than the frozen reference threshold (global, q = 5%, about 0.99995)? Thresholds from one validation half, scoring on the other (swapped, averaged); selection by `J = pseudo-unknown detection - macro false-Unknown of the known classes`; the test split and the zero-day flows were used once, after `selection.json` was written. Nothing is adopted automatically.

**Selection (validation only):** global rule **q\* = 2%**; class-aware rule **q\* = 20%**, "supported by validation evidence" (better than the global rule in 5 of 5 seeds, mean gain 0.069). **Weak evidence:** J is nearly flat for the global rule between 0.5% and 5% (0.693-0.703); the choice moves to 20% / 20% when the false-Unknown term is weighted 0.5 and to 0.5% / 1% when it is weighted 2; the held-out Portscan class is detected only 1.4% of the time at q = 2%, so the validation evidence says nothing about scans; two seeds had no FTP-Patator validation flows and skipped that pseudo class.

**Final evaluation (mean over 5 seeds, difference to the frozen reference with 95% interval):**

| | frozen (A, 5%) | A pseudo-unknown (2%) | B class-aware (20%) |
|---|---|---|---|
| false-Unknown on known test flows | 0.077 | **0.042** (-0.035 [-0.045, -0.026]) | 0.209 (+0.132) |
| zero-day detection | 0.996 | 0.983 (-0.013 [-0.022, -0.003]) | 1.000 (+0.004, n.s.) |
| false-Unknown: SSH-Patator / Slowloris / Slowhttptest | 0.60 / 0.76 / 1.00 | **0.05 / 0.40 / 0.82** | 0.85 / 0.67 / 0.93 |
| false-Unknown: GoldenEye / FTP-Patator / Normal | 0.36 / 0.14 / 0.086 | 0.13 / 0.011 / 0.049 | 0.33 / 0.53 / 0.21 |
| detection of the 36 Infiltration flows | 0.89 | 0.63 (seed-sensitive) | 1.00 |
| ROC-AUC / PR-AUC of zero-day vs known | 0.991 / 0.116 | 0.991 / 0.116 (a global score does not depend on q) | 0.990 / 0.132 |
| precision of Unknown (base rate 0.2%) | 0.025 | 0.045 | 0.009 |
| open-set macro F1 (rejection counted as a miss) | 0.726 | 0.878 | 0.609 |

**Reading (pre-registered criteria: detection loss <= 0.03 and no rise of the overall false-Unknown):** the pseudo-unknown-calibrated global threshold at 2% is **a candidate for the owner's decision**; the class-aware rule at 20% is not (it would send about 21% of all known traffic to a human, although validation "supported" it: an equal-weight utility can favour excessive rejection). The 2% result agrees with what the earlier test-based sensitivity analysis had suggested (section 11); that observation motivated this experiment, so it is not fully independent evidence, although the value itself was selected from validation data under a rule fixed in advance. Limits: pseudo-unknown validation cannot guarantee performance on genuinely unseen attacks (same lab, period and families; inner model differs from the reference model; four pseudo classes; no view of the late-phase drift of known classes); five seeds; 879 zero-day flows, 83% Botnet; the Infiltration detection (36 flows) is seed-sensitive. **The frozen threshold remains the reference and the default; no threshold is adopted.**


## 15. Closed-set classification vs deployed (open-set) behaviour: the open-set confusion matrix (`results/experiments/open_set_confusion_v1/`, `scripts/open_set_confusion.py`)
**Two different questions, never to be mixed:**
- **Closed-set classification performance** (accuracy 0.992, macro F1 0.909, the confusion matrices in `results/plots/` and the per-class tables of the model card): every known test flow is forced into one of the 9 known classes. No Unknown, no zero-day flow. It measures how well the classes can be told apart.
- **Deployed (open-set) performance**: a flow whose largest probability is below the frozen threshold (0.999951, seed 42) is called **Unknown**. A known flow called Unknown is not a missed attack (the alert is raised) but is not classified either; a Normal flow called Unknown is a false alarm; for a zero-day family Unknown is the **correct** answer. It measures what an operator sees.

**What was built (no retraining, no threshold change, nothing existing modified):** `open_set_confusion_tables` in `src/evaluation/metrics.py` (9 known rows x 9 known columns + a last `Unknown` column; the same table for the zero-day families as rows), `plot_open_set_confusion` in `src/evaluation/plots.py` (counts above row shares, class size and rejection rate in each row label, zero-day families in a separate panel), `scripts/open_set_confusion.py` (the committed checkpoint, SHA-256 checked, scored on the 440,580 test flows and the 879 zero-day flows), `tests/test_open_set_confusion.py`. The closed-set matrix is unchanged and still produced by `confusion_matrix_tables`.

**Reference model (seed 42), known test flows:**

| class | n | closed-set recall | deployed: correct class | called Unknown (rejection rate) | called another known class |
|---|---|---|---|---|---|
| DDoS | 22,835 | 0.998 | 0.965 | 0.035 | 0 |
| DoS GoldenEye | 1,817 | 0.997 | 0.600 | 0.400 | 0 |
| DoS Hulk | 38,033 | 1.000 | 0.972 | 0.028 | 0 |
| DoS Slowhttptest | 418 | 0.500 | **0.000** | **1.000** | 0 |
| DoS Slowloris | 927 | 0.695 | 0.135 | 0.865 | 0 |
| FTP-Patator | 954 | 1.000 | 0.798 | 0.202 | 0 |
| Normal | 344,301 | 0.992 | 0.897 | 0.103 | 1 flow |
| Portscan | 30,584 | 0.998 | 0.984 | 0.016 | 0 |
| SSH-Patator | 711 | 0.965 | **0.000** | **1.000** | 0 |

**Zero-day families (separate view, seed 42):** 879 of 879 called Unknown (Botnet 729, Web Attack 103, Infiltration 36, Heartbleed 11), none assigned to a known class. **Reading:** (1) the deployed system almost never names a wrong class (1 of 440,580 known flows, a Normal flow called Portscan); its errors are rejections, so the closed-set Normal -> Portscan false positives (2,815 flows) become mostly Unknown alerts. (2) Rejection is concentrated in a few classes; for Slowhttptest and SSH-Patator no flow of the reference model keeps its class name (the 5-seed mean rejection of SSH-Patator is 0.60, so seed 42 is the unfavourable end; Slowhttptest is 1.00 in every seed). (3) Of the 41,631 Unknown calls, 40,752 (97.9%) are known test flows: precision of Unknown 0.021, as in `open_set_thresholds_v1`. **Limits:** one seed (the reference checkpoint); the 100% zero-day detection of this seed is the favourable end (5-seed mean 0.996, Infiltration seed-sensitive); same-lab zero-day families; Unknown means "unlike the 9 known classes", not "confirmed malicious".

**Reconciliation (`checks.csv`, 19 of 19 PASS, run by `scripts/open_set_confusion.py`):** counts sum to 440,580 and 879; row sums = class support of the test frame; column sums recomputed separately; the open-set matrix plus the rejected flows put back in their argmax class equals the closed-set matrix (0 of 81 cells differ) and the pilot's stored matrix (`feature_reduction_v1/confusion_long.csv`, 0 of 81); the stored per-flow predictions of the pilot refit agree (0 flows differ in argmax or in the open-set decision); threshold, per-class rejection rates, overall false-Unknown 0.092496, open-set accuracy 0.907501, zero-day detection and precision of Unknown 0.021114 equal `reference_model.json` and `open_set_thresholds_v1`.

## 16. Second reporting view: slow DoS as one alert class (`results/experiments/slow_dos_view_v1/`, `scripts/slow_dos_view.py`)
The 9-class result stays the main result. Slowhttptest and Slowloris are confused with each other (92% of their flows are called one of the two, `ERROR_ANALYSIS.md`), so as an **alert** they are one class. This view merges the two labels **after the fact** on the stored test predictions of the reference configuration (58 features, seeds 42-46); it is a reporting view, **not a retrained model**, and the other classes (DDoS, GoldenEye, Hulk, FTP-Patator, Normal, Portscan, SSH-Patator) were deliberately not merged (recall 0.997 or higher; merging them would only hide which attack it is and the class-specific actions).

| (mean +- std over 5 seeds) | 9 classes (main result) | slow DoS merged (8 classes) |
|---|---|---|
| accuracy | 0.9943 +- 0.0016 | 0.9950 +- 0.0016 |
| macro F1 | 0.9208 +- 0.0105 | 0.9866 +- 0.0035 |
| lowest class recall | 0.606 +- 0.091 (Slowhttptest) | 0.918 +- 0.040 |
| slow DoS recall / precision | - | 0.922 +- 0.045 / 0.987 +- 0.003 |
| attack called Normal (flows) | 205.6 +- 51.0 | 205.6 +- 51.0 (unchanged) |

**Reading:** accuracy moves by 0.0007; the macro-F1 gain (+0.066) comes from removing the distinction the data cannot support, not from detecting more attacks. **Attack -> Normal misses do not change**, and they are the security-relevant error. Quote the gain as "the two slow-DoS classes are indistinguishable in this data", never as a better classifier. The 9-class row reproduces the pilot (accuracy 0.9943, macro F1 0.9208). Confusion matrices of both views (seed 42, counts and row shares, new renderer): `results/experiments/slow_dos_view_v1/figures/confusion_9_classes_seed42.png` and `confusion_slow_dos_merged_seed42.png` (Slow DoS row: 1,175 of 1,345 correct, 149 called Normal, 21 called Hulk).

### 16b. The slow-DoS class as a real model: label scheme `slow_dos`, reproducible with the pipeline
The post-hoc view above is now also a **trained model**, selectable by configuration, and the default 9-class model, its frozen results and checkpoint are unchanged. The scheme is `data.label_scheme: slow_dos` in `configs/config.yaml` (`merge_groups: {"Slow DoS": [Slowhttptest, Slowloris]}`, plus a remediation text for the class); every artifact and output of a non-default scheme carries the suffix `_slow_dos`, so nothing is overwritten, and `scripts/make_scheme_config.py slow_dos` writes `configs/slow_dos.yaml` (results go to `results/experiments/slow_dos_model_v1/`, never into the frozen folders).

```
python scripts/make_scheme_config.py slow_dos                                          # once (regenerate after changing configs/config.yaml)
XAI_IDS_CONFIG=configs/slow_dos.yaml python scripts/make_reference_checkpoint.py        # train the 58-feature reference model with the merged class, save, verify (pickle = json), write the record
XAI_IDS_CONFIG=configs/slow_dos.yaml python scripts/open_set_confusion.py               # closed-set and deployed (open-set) confusion matrices -> results/experiments/open_set_confusion_v1_slow_dos/
XAI_IDS_CONFIG=configs/slow_dos.yaml python pipelines/run_tier_study.py --model xgboost --parts plots    # the 83/40/30/20/15-feature confusion-matrix and ROC plots
XAI_IDS_CONFIG=configs/slow_dos.yaml uvicorn dashboard.backend.main:app --port 8000     # the dashboard serves the merged model (after copying handoff/checkpoints/reference_slow_dos/* to models_saved/xgboost/)
```
The committed checkpoint is `handoff/checkpoints/reference_slow_dos/` with its record `reference_model_slow_dos.json` (SHA-256 of every file; `make_reference_checkpoint.py --check` verifies it against that record, there is no pilot for a new model). `tests/test_slow_dos_checkpoint.py` checks the config, the file names, the hashes and that the dashboard service serves it. The dashboard API vs an independent computation on the 60 sample flows: all five checks 1.0 (`results/experiments/slow_dos_model_v1/dashboard_end_to_end_58f.csv`).

The main-pipeline plots of the merged scheme (confusion matrix and ROC of the 83/58/40/30/20-feature models, seed 42, new renderer, grouped layout Normal | Slow DoS | other attacks; the 58f entry is the default model itself, written by `scripts/open_set_confusion.py`, the others are tier-study models; the 15f plots were dropped) are in `results/plots/xgboost/` (`confusion_matrix_<T>f_slow_dos.png`, `roc_curve_<T>f_slow_dos.png`; the plots of the default scheme, since 2026-12-01); the tier-study models (83, 40, 30, 20) are a different design from the 58-feature default model (block-grouped validation, mutual-information ranking), so their numbers differ (83 features: Slow DoS recall 0.736, 333 of 1,345 flows called Normal; reference model: 0.867). The 9-class tier plots they replaced (the original frozen set, old renderer) are kept in `results/experiments/baseline_9class_plots/`. `explanation_stability.png`, `feature_set_metrics.png`, `open_set_detection.png` and `open_set_tradeoff_40f.png` in `results/plots/xgboost/` come from the 9-class tier study and have not been regenerated for the merged scheme.

**Result (reference model, seed 42, retrained; one seed, not the 5-seed mean):**

| | 9 classes (reference) | `slow_dos` (retrained) |
|---|---|---|
| accuracy / macro F1 | 0.9921 / 0.9089 | 0.9926 / 0.9804 |
| Normal false-positive rate | 0.0082 | 0.0085 |
| zero-day detection (879 flows) | 1.000 | 1.000 |
| open-set threshold (5% rule on validation) | 0.999951 | 0.999955 |
| known test flows called Unknown | 9.25% | 9.00% |
| slow DoS: closed-set recall | 0.50 / 0.69 (Slowhttptest / Slowloris) | 0.867 |
| slow DoS: **deployed** (called Unknown) | 100% / 86.5% (90.7% of the 1,345 flows) | **70.8%** (952 of 1,345); deployed recall 0.29 |

**Reading:** the merge raises the closed-set numbers, and the retrained model agrees with the post-hoc view (macro F1 0.980 vs 0.982). **It does not solve the deployed problem:** 70.8% of slow-DoS flows are still rejected as Unknown (better than 90.7%, not good), many of them just below the threshold (99.988-99.994% against 99.9955%), and SSH-Patator is still 100% rejected at this seed (its 9-class 5-seed mean is 0.60; the merged model was not re-run over 5 seeds). Attack -> Normal misses are not addressed by the merge. Report the closed-set and the deployed numbers together.
