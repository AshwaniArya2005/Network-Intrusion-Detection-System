# Error-fix experiments: pre-registration (written before any candidate was run)

Date: 2026-11-28. Branch `dataset/corrected-cicids2017`. The baseline (pilot, tag `baseline-tiers-83f` + commit `63e908f`) is untouched; this folder only adds.

## What the diagnosis showed (results/experiments/error_analysis_v1/diagnosis/, refit of arm A, 58 features, seeds 42-46)
| error | size | what the data say |
|---|---|---|
| E1 Normal -> Portscan | 0.56% of Normal (1,930 flows/seed) | **43% of these flows carry the dataset's "Attempted" marker** (1,198 Botnet-Attempted + 27 Infiltration-Attempted test flows: failed connections to a closed port, which the pipeline relabels Normal following the dataset authors' advice; 67% are called Portscan). 95% of the errors that repeat in all 5 seeds are Attempted flows. On clean Normal flows the rate is 0.32% and varies strongly with the seed (0.01%–0.54%). Error flows are far from every training flow (median nearest-neighbour distance 2.6 vs 0.02 for correct Normal) and look like Portscan on every size feature; only `dst_port` separates them from real scans (AUC 0.87). |
| E2 Slowhttptest -> Normal | 15.5% ± 16% of Slowhttptest (A58), 37% (A20) | low-confidence errors (the model gives Normal only 0.55-0.85), seed-dependent (8 of 153 error flows repeat in all seeds), concentrated in the last ~75 s of the class's test window; the features that separate them (`down_up_ratio` rank 23, `subflow_fwd_bytes` 21, `bwd_iat_min` 27) are outside the 20-feature tier. |
| E3a Slowloris -> Slowhttptest | 28% ± 3% of Slowloris | **structural**: 207 of 276 flows are wrong in all 5 seeds (1.6 expected if independent); confident (median p 0.988) and not separable by probability (AUC 0.60); the flows come from the last minutes of the Slowloris window; the discriminating feature `packet_length_std` separates the classes perfectly in train but drifts between the early and late part of each class (KS 0.31-0.35). |
| E3b Slowhttptest -> Slowloris | 15% | partly persistent (46 of 131 flows), separable by probability (AUC 0.96). |
| imbalance | Slowhttptest 635 training flows (0.2%), 1.9% of the total training weight at class_weight_power 0.5 | Normal / Hulk / Portscan / DDoS carry 20-21% of the weight each. |

Consequences for the design: (1) a share of E1 is a label-policy artifact that no model change can remove; it is therefore also reported on clean Normal flows (no label is modified); (2) E3a looks like within-class drift of the late attack phase, so large gains are not expected; (3) E2 is the most plausible target for class weighting, a decision rule and drift-stable features.

## Protocol
- **Selection split**: the TRAINING PERIOD only (training + validation parts of the baseline split, by time). Per class, the first 80% of the flows by capture time = FIT part, 1% gap, last 19% = TEMPORAL VALIDATION part. The baseline's own validation split is block-grouped within the same time range and scores 0.9999, so it cannot show these errors; `validation_realism.csv` checks that the temporal part does.
- Every candidate is trained once per seed (42-46) on the FIT part with the baseline's hyperparameters, preprocessing and `class_weight_power` 0.5 unless the candidate changes it, and scored on the temporal validation part (selection), the test split and the held-out zero-day flows (both reported only after selection). The open-set threshold is the 5% quantile of the validation max-probability (temporal validation part). `base` = the baseline trained on the FIT part. The unchanged baseline pilot results remain the reference.
- No test label and no baseline file is modified. The training path is first checked to reproduce the baseline probabilities exactly (`--step check`).

## Candidates (each a separate experiment against `base`, paired by seed)
| name | change | motivation |
|---|---|---|
| attempted_drop | Attempted-marked flows removed from the FIT part (the test labels are unchanged) | the dataset authors call them intended attacks that show no malicious behaviour; relabelling them Normal may teach a contradictory signal |
| cw075, cw100 | class_weight_power 0.75 / 1.0 | Slowhttptest carries 1.9% of the training weight |
| slow_x3 | weight x3 on Slowhttptest and Slowloris flows | same, targeted |
| oversample_slow | duplicate Slowhttptest / Slowloris flows (with replacement) up to 5,000 each | resampling |
| undersample_big | cap Normal, Hulk, DDoS, Portscan at 30,000 flows each | prior shift / dominance of the big classes |
| feat_top30 | top 30 features of the ranking | the pilot's 30-feature tier had the best Slowhttptest recall (0.74) |
| feat_stable | the 40 features that drift least within Slowhttptest and Slowloris over the capture time of the FIT part (fit data only) | drift-robust feature selection against E2/E3 |
| hierarchical | existing two-stage model (attack vs Normal, then attack family) | Normal -> attack errors |
| rule_portscan | Portscan predicted only if p(Portscan) >= tau, else the next-best class; tau tuned on the temporal validation part | E1 errors are not all confident |
| rule_slow_bias | probability multipliers on Slowhttptest / Slowloris, tuned on the temporal validation part | E2 errors are low-confidence |
| rule_both | both rules | |
Decision rules post-process the probabilities of `base` and are tuned on the temporal validation part only (constraints inside the grid search: Portscan recall, Normal false-positive rate and the other classes' macro F1 must not fall below the baseline's validation values by more than 0.005 / rise by more than 0.001).
Combinations of qualifying candidates are run only afterwards and declared as such.

## Selection rule (VALIDATION metrics only, mean over the 5 seeds, paired against `base`)
- **Track S (slow DoS)**: qualifies if the mean F1 of Slowhttptest and Slowloris rises by >= 0.02 and is higher in >= 4 of 5 seeds, the Normal false-positive rate does not rise by more than 0.001, and the macro F1 of the other seven classes does not fall by more than 0.005.
- **Track P (Normal -> Portscan)**: qualifies if the Normal -> Portscan rate falls by >= 20% (relative) and is lower in >= 4 of 5 seeds, Portscan recall does not fall by more than 0.005, and the macro F1 of the other seven classes does not fall by more than 0.005.
- **Zero-day guard** (reject-only): a candidate whose mean zero-day detection on the test split falls by more than 0.05 (absolute) against `base` is rejected. This looks at the held-out zero-day flows and is disclosed as such; zero-day detection is never optimised.
- If no candidate qualifies, the baseline is retained and the error stays documented. Nothing is selected on the test split.

## Reporting
Test-split results of every candidate are reported afterwards and labelled as not used for selection. The primary false-positive view is all Normal flows (as in the baseline); the secondary view excludes the Normal flows that carry the "Attempted" marker (reported, never used to change a label). Statistics: paired by seed, mean difference, 95% t-interval, Cohen's d_z, number of seeds improved; five seeds cannot reach p < 0.05 with a Wilcoxon test, so effect sizes and intervals are the evidence.

## Declared expectations (to be judged against the outcome)
E3a will not be fixed by any candidate (structural, drift). E1 on Attempted flows will not be fixed by a model change. A modest improvement of E2 and of the clean-Normal part of E1 is plausible via the decision rules or class weights; a feature-selection gain is possible but uncertain.
