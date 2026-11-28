# Pre-registration: global vs class-aware open-set thresholds

Written and committed BEFORE the experiment is run (2026-11-28). Question from the owner: *can the open-set rule stop rejecting legitimate Slowhttptest, SSH-Patator and Slowloris flows without substantially sacrificing zero-day detection?* The class-aware rule is an **experimental variant**; the original global-threshold results stay untouched and are not replaced.

## Models and data
The reference recipe of the pilot: XGBoost, the 58 decorrelated features of arm A, seeds **42-46** (paired), the temporal split, block-grouped validation, exactly as `scripts/make_reference_checkpoint.py` / the feature-reduction study (`seed_data` + `train_and_evaluate`). Check: the accuracy, macro F1 and global threshold of every seed's fit must equal the pilot's row in `results/experiments/feature_reduction_v1/fits.csv`, and the test / zero-day set hashes must equal the pilot's. The scoring is max-softmax probability `p` of the predicted class `c = argmax`.

## Approaches
- **A. Global (the pilot's rule).** Reject (flag Unknown) when `p < t`, `t` = the 5% quantile of the max probability over ALL validation flows.
- **B. Class-aware.** Reject when `p < t_c`, `t_c` = the 5% quantile of the max probability over the validation flows **predicted as class c** (what is known at deployment; the true class is not). A class with fewer than **50** validation flows predicted as it falls back to the global `t`. Both numbers (5%, 50) are fixed here, before looking at any test result.
- **C. Sensitivity (reported, never used for selection).** The target rate q in {0.1%, 0.5%, 1%, 2%, 5%, 10%, 20%} for A and B, and absolute global thresholds {0.5, 0.7, 0.9, 0.99, 0.999, 0.9999, 0.99995, 0.99999} as a trade-off curve.

**Data discipline.** Thresholds are computed from the validation flows only. The test split (440,580 known flows) and the 879 zero-day flows are read only after every threshold is fixed, in the final evaluation of each seed; nothing is tuned afterwards. The zero-day flows never influence a threshold.

## Metrics (every approach, every seed)
- Per-class false-Unknown rate: the share of known test flows of true class k that are rejected; and the overall false-Unknown rate on known test flows and on the validation flows (the calibrated target, 5%).
- Zero-day detection (share of the 879 zero-day flows rejected), overall and per family (Botnet 729, Web Attack 103, Infiltration 36, Heartbleed 11).
- Closed-set per-class precision / recall / F1 (argmax, no rejection: identical for every approach) and **open-set** per-class precision / recall / F1 with rejection (a rejected known flow is a miss; an accepted zero-day flow counts against the precision of the class it is accepted as); Unknown-class precision and recall.
- AUROC and PR-AUC of separating zero-day flows (positive) from known test flows: for A the score is `1 - p`, for B `1 - F_c(p)` where `F_c` is the validation empirical CDF of the max probability among flows predicted as c (rejecting below the q-quantile of `F_c` is exactly rule B). Also the closed-set macro one-vs-rest AUROC and PR-AUC of the class probabilities (approach-independent).
- Statistics: mean and std over the five seeds, and for B - A the paired mean difference with a 95% t-interval (n = 5; effect sizes and intervals carry the evidence, as in the other studies).

## How the result will be judged (not an automatic selection)
B is reported as **worth recommending** only if ALL of these hold for the mean over the five seeds, B vs A at the pre-registered settings: (1) the false-Unknown rate drops by at least **0.20 absolute** for at least two of {Slowhttptest, SSH-Patator, Slowloris}; (2) mean zero-day detection falls by at most **0.05 absolute**; (3) the overall false-Unknown rate on known test flows rises by at most **0.02 absolute**; (4) zero-day AUROC falls by at most **0.02**. If any fails, B is reported as a trade-off with the numbers, and the baseline rule stays the default either way. Improving known-class recognition alone is not a reason to adopt B; the cost in zero-day detection, per family and overall, and in the false-Unknown rate of the large classes is reported next to it.

## Known risks written down in advance
The validation part is block-grouped from the training period and is easier than the test period (earlier finding: slow-DoS errors are 0% on validation and 24% on test). Per-class thresholds learned on it may therefore still reject late-phase rare-class test flows; that would be a finding about the data, and the sensitivity curves (C) show how far a threshold would have to move.
