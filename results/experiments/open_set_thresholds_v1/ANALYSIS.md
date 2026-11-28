# Global vs class-aware open-set thresholds: reading of the results

Numbers: `RESULTS.md` (generated), figures in `figures/`, raw rows `per_class.csv`, `overall.csv`, `thresholds.csv`, `integrity.csv`. Protocol and decision criteria: `PREREGISTRATION.md`, committed before the run. Five paired seeds (42-46) of the reference model; every refit equals the pilot's fit (accuracy, macro F1, global threshold, test and zero-day hashes). All thresholds were computed from validation data only; the sensitivity analysis (section 6 of `RESULTS.md`) is reported on the test split and is exploratory.

## 1. Answer to the question
*Can the open-set rule stop rejecting legitimate Slowhttptest, SSH-Patator and Slowloris flows without substantially sacrificing zero-day detection?*

**Not with a threshold on the maximum probability, global or class-aware.** The class-aware rule B (pre-registered: 5% quantile per predicted class, fallback to the global threshold under 50 validation flows) does **not** meet the pre-registered recommendation criteria. Its trade-off curve coincides with the global rule's (`figures/tradeoff_curves.png`), and on both rules the three rare classes keep a false-Unknown rate of at least about 0.27 at every setting where zero-day detection is still above 0.75. The global rule stays the default; the frozen baseline is unchanged.

## 2. What B does at the pre-registered setting (mean over 5 seeds, B − A, 95% interval)

| | A global | B class-aware | B − A |
|---|---|---|---|
| zero-day detection | 0.996 | 0.988 | −0.007 [−0.013, −0.002] |
| false-Unknown on known test flows | 0.077 | 0.060 | −0.018 [−0.026, −0.010] |
| zero-day AUROC | 0.991 | 0.990 | −0.001 |
| open-set macro F1 (rejection counted as a miss) | 0.726 | 0.774 | +0.048 [+0.034, +0.061] |

Per class false-Unknown (A → B): Slowhttptest 1.00 → 0.91, Slowloris 0.76 → 0.58, SSH-Patator 0.60 → 0.56, GoldenEye 0.36 → 0.12, FTP-Patator 0.14 → 0.09, Normal 0.086 → 0.058, and in the other direction DDoS 0.028 → 0.052, Hulk 0.019 → 0.053, Portscan 0.025 → 0.047. B equalises the rejection rate across classes (about 5% each): the rare classes get fewer rejections, the large classes more.

Pre-registered criteria: (1) false-Unknown down by at least 0.20 for two of the three rare classes: **not met** (Slowhttptest −0.09, SSH-Patator −0.04, Slowloris −0.18); (2) zero-day detection loss at most 0.05: met (−0.007); (3) overall false-Unknown rise at most 0.02: met (it falls); (4) zero-day AUROC loss at most 0.02: met. Only the first, the one that mattered for the question, fails; the intervals of the three rare-class differences include zero (each class has only 418-927 test flows and the seeds differ strongly: SSH-Patator ranges from 0.29 to 1.00 across seeds under A).

**Costs of B that a recall-only view hides:** zero-day detection of the 36 Infiltration flows falls from 0.89 to 0.76 (interval includes zero; under A seeds 42-45 detect all 36 and seed 46 only 47%, so this family is seed-sensitive under both rules); Hulk, DDoS and Portscan lose 2-3 points of recall to rejection. Gains: GoldenEye, FTP-Patator and Normal.

## 3. Why thresholds cannot fix the rare classes
- **Too few validation flows.** The class-aware threshold for Slowhttptest rests on 47 validation flows on average (only 1 of 5 seeds reached the 50 needed, otherwise the global threshold was used); SSH-Patator 120 (1 of 5 seeds), Slowloris 100 (3 of 5). A 5% quantile of so few values is noisy.
- **Validation is easier than test.** The thresholds are learned on block-grouped validation flows from the training period, where these classes score near 1; their late-phase test flows (the diagnosed cause of the slow-DoS errors, `ERROR_ANALYSIS.md`) score far lower. The class-specific thresholds (0.9995-0.9999) are therefore still far above what the test flows reach.
- **Their confidence is as low as that of zero-day flows.** With any single absolute threshold, once it is lenient enough to stop rejecting 70% of the rare-class flows (false-Unknown below 0.3, around 0.99), zero-day detection has already fallen to 0.75 (`RESULTS.md` 6b). Maximum probability cannot separate "a slow-DoS or SSH flow from an unseen part of its session" from "a new attack".

## 4. The operating point matters more than the rule (exploratory, test-based)
Moving the global target from 5% to 2% (rule A, no class awareness) gives: overall false-Unknown 0.077 → 0.042, rare-class false-Unknown 0.78 → 0.42, zero-day detection 0.996 → 0.983 (section 6a). At 1%: 0.024, 0.37, 0.95. The 5% target is therefore not a good operating point for this data, and it is not the class-awareness but the stricter acceptance that helps. **This was seen on the test split and must not be adopted as a tuned value.** A valid way to choose it is on validation data with pseudo-unknown classes (the open-set study holds Portscan and DDoS out of an inner model for exactly this); that experiment, optionally with other scores (entropy, margin, ensembles), is the recommended next step and has not been run.

## 5. Base-rate caveat (applies to both rules)
Zero-day flows are 0.2% of the evaluated traffic (879 of 441,459). Even at 0.99 detection, only about 2.5% (A) to 3.2% (B) of the flows flagged Unknown are real zero-day flows (`precision of Unknown`; zero-day PR-AUC 0.12-0.13). The AUROC of 0.99 is real but says little about how many analyst reviews are wasted: in this data almost all Unknown flags are known traffic.

## 6. Limitations
Five seeds; one temporal split; 879 zero-day flows of which 83% are Botnet and only 11 are Heartbleed; the held-out families are chosen by the project (a different set could behave differently); rare-class test sizes are small; the rejection score is the probability of an XGBoost model trained with class weights (class_weight_power 0.5), whose calibration for rare classes is itself uncertain (calibration ECE 0.005 overall); the false-Unknown rate of a class depends on the seed (SSH-Patator 0.29-1.00 under A). The sensitivity curves use the test split and are descriptive.
