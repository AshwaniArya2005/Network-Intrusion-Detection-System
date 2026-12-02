# Experiment 0: audit before temporal features (2026-12-03)

Code: `scripts/audit_temporal_prereqs.py` (reads data only). Tables: `audit/`. The scrapped detector experiment was read from commit `2ee6fb1`; its files were not restored.

## Verdict
- The earlier detector results hold up. The 0.23 ROC-AUC is not a sign error.
- **The current train/test split cannot be used to evaluate time-window features.** A different evaluation design is needed before Experiment 1.
- In both datasets, source and destination counts can identify the testbed's attacking and victim machines. Good results could come from that, not from attack behaviour.

## A. Score direction
Higher means more unusual in all three: `-score_samples` (Isolation Forest), `-decision_function` (One-Class SVM), mean squared error (autoencoder). The same score set the threshold and the ROC-AUC. On synthetic data with obvious outliers, each reaches ROC-AUC 1.000.

The One-Class SVM on 2018, refitted (seed 42, 200,000 test flows):

| Family | ROC-AUC against Normal |
|---|---|
| DoS Hulk | 0.13 |
| DDoS | 0.19 |
| Botnet | 0.25 |
| DoS GoldenEye | 0.50 |
| Web Attack | 0.80 |
| SSH-Patator | 0.90 |
| NMAP Portscan | 0.93 |
| Infiltration | 0.98 |
| DoS Slowloris | 0.99 |

It really does rank the large floods as more normal than typical Normal traffic. The large families dominate the overall 0.23. Flipping the score would need attack labels.

## B. False-alarm budget
- Thresholds were the score quantile of held-out **Normal** flows from the training period. No attack labels entered.
- False alarms were measured on later, separate Normal test flows. Within a network they came out at 5.3–6.2% (mean of 3 seeds; single seeds 4.5–6.4%). The excess over 5% is consistent with traffic changing over time.
- The large figures (up to 62% mean) are cross-network runs using the **training network's** threshold. With the threshold reset on the target's Normal traffic they were 4.8–6.0%.
- Minor inconsistency in the old report: the quoted ranges (9–62%, 10–47%) are detector means. Single seeds reached 66% and 51%.

## C. Data and split integrity

**Timestamps.** All rows of both datasets parse (0 failures), with microsecond precision. 2017 is 5 consecutive weekdays in July, 2018 is 10 days from 14 February to 2 March. Hours suggest UTC (an inference). The periods are not comparable, so clock time and day must not be features. The "Friday 23-02" file holds 2,609 rows dated 21–22 February (0.04%); none duplicate the 21 February file.

**Duplicates and sampling.** The loader removes exact feature duplicates: about 45% of raw 2017 Portscan flows and about 10% of Normal. The 2018 sample keeps 200,000 of 1.37 million DDoS flows, 200,000 of 1.80 million Hulk flows and 2.7% of Normal. **Window counts must be computed on all raw rows first**, then joined to the kept flows. The 2018 sample has no addresses or flow IDs, so it must be rebuilt.

**Split leakage.** The split is per class: first 75% of each class's flows in time, 1% gap, last 24%. Each attack is one short episode, so train and test are two halves of it.

| 2017 family | Gap, last train to first test flow | Test flows whose 60 s network-wide window holds training flows |
|---|---|---|
| DoS GoldenEye | 0.06 s | 100% |
| DoS Slowhttptest | 0.09 s | 100% |
| DoS Hulk | 1.4 s | 100% |
| DDoS | 11.5 s | 18% |
| DoS Slowloris | 21.9 s | 100% |
| Normal | 29 min | 26% |

On 2018 the 60 s figure is 100% for DDoS, Hulk, GoldenEye and Slowloris (from the sample, so a lower bound). Even 1 s windows mix heavily (`audit/split_window_mixing.csv`). A model could learn "this busy minute is an attack" and be tested on the same minute.

The same adjacency affects the **existing** within-dataset scores to a degree not measured here.

**Test episodes are tiny.** 2017 test flows for DoS Hulk and DDoS cover 6 distinct minutes each, GoldenEye 2.

**Addresses.**
- 2017: one address sends 86% of all attack flows, and 98% of that address's flows are attacks.
- 2018: DoS Hulk comes from one address that sent 1,803,160 attack flows and 86 Normal ones. About 90% of DDoS flows come from addresses that never send Normal traffic.
- Each flood has one victim address.

**Causality.** The timestamp is taken to be the flow's start. A flow's packet and byte totals are only known when it ends, and the median slow-DoS flow lasts over 100 s. A window may count flows that have started, but may use totals only from flows that have finished.

## Corrections to the experiment brief
- There is no "Fuzzers" class; that was UNSW-NB15. The default model's false positives on 2017 Normal test flows are 5.9% "Unknown" and 0.3% Portscan.
- The corrected 2018 data has no SlowHTTPTest class.
- No per-flow predictions are tracked in git, only aggregate tables. Comparisons need the baseline re-scored from its checkpoint.
- A classifier trained on 2018 labels already separated 2018's floods with flow features (earlier study, same split caveat). The open question for time windows is **transfer**, not whether floods can be separated at all.

## Proposed rules for Experiments 1–3 (not yet agreed)
1. **Primary test: across datasets** (train on one year, test on the other). No window or episode is shared.
2. **Secondary: hold out whole days within 2018**, possible for DDoS (20 and 21 February, different tools), web attacks (22 and 23) and infiltration (28 February and 1 March). DoS Hulk, GoldenEye, Slowloris, SSH and Botnet occur on one day only.
3. The current split only as a labelled, optimistic comparison.
4. Addresses are never features. Report source-based results as likely optimistic.
5. Trailing windows only, computed from all raw rows, respecting the causality rule above.
6. Choose window sizes on 2017 alone. 2018 results have already been seen, so it is no longer a fully unseen test.

## Not done
The brief was cut off in Experiment 3, so its evaluation rules and success criteria are unknown. No features were built and no model was trained, apart from the one detector refit in section A.
