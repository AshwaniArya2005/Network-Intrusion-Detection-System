# Feature-reduction study: experiment record (pilot, seeds 42–46)

Question: how far can the feature set shrink without losing closed-set performance, zero-day detection reliability or explanation stability?
Results are in `RESULTS.md`, `report/` and `figures/`. This file records how the experiment was run and where it deviates from the original pipeline.

## Data and split (identical in every fit)
- Corrected CIC-IDS2017 (Liu et al., CNS 2022): 2,099,976 flows, 1,836,615 after exact-duplicate removal. "Attempted" flows relabelled Normal; `Infiltration - Portscan` merged into Portscan; the three web attacks merged into Web Attack.
- Temporal split per class: first 75% of the flows in time order train, 1% gap, last 24% test. The split does not depend on the seed: **one test-set hash (440,580 flows) and one zero-day hash (879 flows) over all 152 fits** (`report/integrity_checks.csv`).
- Zero-day (open-set) families, never trained on or used for validation: Botnet (729), Web Attack (103), Infiltration (36), Heartbleed (11). Botnet is 83% of them, so zero-day numbers are dominated by Botnet.
- Per-class training cap of 100,000 rows (random, seeded); block-grouped validation split from the training part (`tier_study.block_size` 1000, buffer 200).

## Model and evaluation (unchanged from the original pipeline)
- XGBoost, hyperparameters from `model.params` in `configs/config.yaml`, class weights balanced ** 0.5. Only the seed (`random_state`), the training-cap sample and the validation blocks vary.
- Closed-set metrics: known classes of the test split (accuracy, macro F1, Normal false-positive rate, ECE, per-class precision/recall/F1, PR/ROC-AUC).
- Open-set metrics: a flow is flagged Unknown when its max class probability is below the **5% quantile of the max-probability of the known VALIDATION flows**. Zero-day detection = share of the 879 held-out flows flagged; AUROC; false-Unknown rate on the known test flows. The study asserts for every fit (seeds 43–46, and the seed-42 fits after the run resumed) that the threshold equals that validation quantile recomputed independently; the seed-42 fits that ran before the assertion were re-verified by refitting two of them (`scripts/verify_pilot_thresholds.py`: threshold equal to the validation quantile to 1e-12, metrics reproduced exactly).

## Feature selection (training data only)
1. Ranking sample: the TRAINING part of the seed-42 block-grouped split (305,404 rows); validation, test and zero-day rows are never read. Class-balanced: up to 2,000 rows per class (Slowhttptest has only 635 training rows, all used) = 16,635 rows.
2. Mutual information (kNN estimator, `random_state` 42) of every feature with the class label.
3. Greedy decorrelation: walk the features best-first, drop a feature whose |Pearson r| with an already kept feature exceeds **0.95**. 83 → **58 features** (25 dropped; `rankings/A_dropped_features.csv` lists each dropped feature, the kept feature it duplicates and r). Sensitivity: 49 features at 0.90, 71 at 0.99.
4. Tiers = top-N of the decorrelated ranking: whole pool (58), 40, 30, 25, 20, 15. The ranking is computed once and shared by every seed.

## Arms and methods (28 fits per seed, 140 in the pilot)
| Arm / method | Fits per seed | Features |
|---|---|---|
| A ranked | 6 | decorrelated + class-balanced ranking, tiers 58/40/30/25/20/15 |
| A random | 5 | one random subset per tier from the 58-feature pool, drawn per (seed, tier); recorded in `report/random_subsets_chosen.csv` |
| A worst-N | 5 | the N lowest-ranked features of the same ranking |
| C ranked (no `dst_port`) | 6 | arm A's ranking without `dst_port` (rank 25 in A): 57/40/30/25/20/15 |
| D ranked (original design) | 6 | all 83 features, mutual information on a random 20,000-row sample, no decorrelation: 83/40/30/25/20/15. Reproduces the earlier tier study exactly (see below). |

Pairing: a seed fixes the model seed, the training sample and the validation blocks for every arm and method, so comparisons are paired by seed. The random subset of a seed does not depend on the model seed. One random subset per (seed, tier) is NOT several independent replicates.

## Statistics
Unit of replication = seed (5 in the pilot). Mean, sample std (ddof 1), median, min–max per cell. Paired comparisons report the mean difference, its 95% t-interval, Cohen's d_z and the share of seeds where the first is larger, plus a Wilcoxon signed-rank p, Holm-corrected within each family. With 5 seeds the smallest attainable two-sided Wilcoxon p is 0.0625, so p < 0.05 is unreachable: effect sizes and intervals are the evidence. The verdicts in `report/ranked_vs_baselines_verdict.csv` use the 95% interval.

## Integrity and reproducibility checks
- Baseline (original 83/40/30/20/15 study, headline run, open-set scores, rankings, figures): 32 files, SHA-256 manifest `baseline_manifest.sha256`, tag `baseline-tiers-83f`; `scripts/baseline_manifest.py verify` = 0 changed / 0 missing / 0 new after the pilot.
- Arm D reproduces the preserved original tier study **exactly** (max absolute difference 0.0 over 35 tier × metric rows × 5 seeds, `report/reproducibility_vs_original.csv`); arm A and arm C coincide exactly at 20 and 15 features, where they use the same features.
- Per fit (raising an error otherwise): class order = sorted known classes (`class_mapping.json`); probabilities sum to 1 and agree with the predicted class; the confusion matrix reproduces the reported accuracy and test size; ROC curves reproduce the reported macro AUC; the test and zero-day hashes match the first seed's.
- Validation false-Unknown rate within 2–6% of the 5% target for every fit except the 6 degenerate models (worst-N at 15 features on 5 seeds, and the `dst_port`-only reference model of seed 42): their probabilities are nearly constant, so the quantile ties and nothing is flagged on validation. They are flagged in `fits.csv` (`val_false_unknown_ok`).

## Deviations from the original pipeline, and from the plan
1. **Pool size 58, not ~53.** The ~53 estimate came from the natural class mix; the specified threshold 0.95 on the class-balanced sample gives 58.
2. **Ranking shared across seeds** (computed once on the seed-42 split), as in the original tier study; the ranking's own variability is not part of the seed spread.
3. **Pilot scope changed during the run.** It started under a 59-fit design (3 random draws per tier, a `dst_port`-only model, a 20-fit mechanism probe), was stopped after 40 seed-42 fits, and resumed under the approved 28-fit design (1 random draw, no probe, no `dst_port`-only model). Only which jobs run changed. The 12 seed-42 fits outside the new scope (2 extra random draws × 5 tiers, the `dst_port`-only model, 1 probe fit) are kept in `fits.csv` and `report/fits_outside_pilot_scope.csv` and **excluded from every pilot table** (`--include-extra` analyses them).
4. **Dataset loaded once per seed** instead of twice (`load_split_data` / `ordered_training_rows` accept the loaded frame): result-identical, as the exact reproduction of the original study shows.
5. **Per-fit validation-threshold assertion** added when the pilot resumed (see above).
6. **Zero-day families** are the four held out in the pipeline configuration; their flows from the whole capture, not only the test period, are scored.
7. Stored ROC/PR curves (seed 42) are thinned for plotting; the AUCs in `fits.csv` are exact. The original tier-study ROC figures colour 9 classes with an 8-colour palette (two classes share a colour); the new figures use 12 distinct colours. The original figures are left unchanged (baseline).
8. The 5-seed pilot has too few seeds for significance tests (see Statistics); the open-set rotation study (a separate analysis) failed once and was fixed by excluding the other zero-day families from every split (`data.excluded_attack_categories`); it has not been re-run yet.

## Reproduce
```
python pipelines/run_feature_reduction_study.py --step rank
python pipelines/run_feature_reduction_study.py --step run --seeds 42 43 44 45 46      # ~16 min per seed, resumable
python scripts/feature_reduction_report.py
python scripts/baseline_manifest.py verify
```
`run_manifest.json` records every invocation (time, seeds, parts, git commit, library versions, ranking file hashes, configuration).
