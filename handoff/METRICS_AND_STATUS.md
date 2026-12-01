# Metrics, issues and what is left

One page for the project review. Every number is on the **test split of the corrected CIC-IDS2017** (440,580 known flows, 879 zero-day flows) with the **seed-42 reference model**, unless the row says 5-seed or seed 44. Sources: `MODEL_CARD.md`, `EXPERIMENTS.md`, `results/experiments/open_set_confusion_v1*/`, `results/metrics/`. Figures: `results/confusion_matrices/`.

Verdict key: **Best** = the strongest result we have for that metric; **Good** = fine as is; **Weak** = below what we would like; **Bad** = a real problem.

## 1. Model metrics that do not depend on the threshold (identical in all four variants)
| Metric | Value | Verdict | Can it be better? |
|---|---|---|---|
| Accuracy | 0.9921 (5-seed 0.9943 +/- 0.0016) | Good | Ceiling is close; the errors are Slow DoS and Normal/Portscan |
| Macro F1 | 0.9089 (5-seed 0.9208 +/- 0.0105) | Weak | Held down by Slowhttptest (0.46) and Slowloris (0.79). Merged `slow_dos` view: 0.9804 (5-seed post-hoc 0.9866) |
| Macro ROC-AUC / PR-AUC | 0.9999 / 0.9645 | Best / Good | - |
| Attack-vs-Normal ROC-AUC | 0.9999 | Best | - |
| Attack detection rate / Normal false-positive rate | 0.9973 / 0.0082 | Good | - |
| FPR at 90 / 95 / 99% detection | 0 / 0 / 0.0019 | Best | - |
| Calibration ECE / Brier | 0.0071 / 0.0142 | Good | - |
| Attack called Normal (closed set) | 264 flows (0.27% of attacks) | Weak | Mostly Slow DoS; would need more Slow-DoS training data |
| Normal called Portscan (closed set) | 2,815 flows (0.82% of Normal), 34% are "Attempted" flows | Bad | Attempted-flow policy (D2) removes about 43% of them with no model change |
| Zero-day AUROC (score 1 - max prob) | 0.9944 (5-seed about 0.991) | Good | - |
| Zero-day PR-AUC | 0.1838 (base rate 0.2%) | Weak | Rare positives; precision cannot be high at this base rate |

## 2. Threshold-dependent metrics, four deployed variants (seed 42)
`original` = threshold at the 5% quantile of all validation flows (the frozen reference). `normal5` = threshold at the 5% quantile of Normal validation flows.

| Metric | 9-class original | 9-class normal5 | slow_dos original | **slow_dos normal5** |
|---|---|---|---|---|
| Closed accuracy / macro F1 | 0.9921 / 0.9089 | same | 0.9926 / **0.9804** | 0.9926 / **0.9804** |
| Normal flagged Unknown (false alarm) | 10.3% | 6.2% | 10.0% | **5.9%** |
| All known flows flagged Unknown | 9.25% | 5.24% | 9.0% | **5.06%** |
| Zero-day detected | **1.000** | 0.998 | **1.000** | 0.999 (878 of 879) |
| Precision of Unknown | 0.021 | 0.037 | not computed | 0.038 |
| Open-set macro F1 | 0.642 | **0.861** | not computed | not computed |
| Open-set macro recall (mean over classes) | 0.595 | 0.812 | 0.694 | **0.885** (8 classes, not strictly comparable with 9) |
| SSH-Patator open recall | 0.000 | 0.954 | 0.000 | **0.954** |
| FTP-Patator open recall | 0.798 | **0.987** | 0.837 | **0.987** |
| GoldenEye open recall | 0.600 | **0.804** | 0.613 | 0.796 |
| Slow DoS rejected as Unknown | 90.7% (two classes) | Slowhttptest 84%, Slowloris 51% | 70.8% | **57.6%** |

Reading: lowering the threshold on Normal flows (`normal5`) fixes most false alarms and the SSH-Patator / FTP-Patator rejection. It costs at most 1-2 zero-day flows on seed 42 and 10 on seed 44 (detection 0.989). The merge helps the closed-set F1 and the Slow-DoS row, but most of the deployed gain comes from the threshold, not the merge.

## 3. Per class (9-class model, closed set, then deployed under `normal5`)
| Class | Precision / recall / F1 | Verdict | Rejected under normal5 |
|---|---|---|---|
| DDoS, DoS Hulk, FTP-Patator | 0.999-1.000 | Best | 0.5%, 0.5%, 1.3% |
| DoS GoldenEye | 0.997 / 0.997 / 0.997 | Good | 19.6% (weak: only a handful of validation flows) |
| Normal | 0.999 / 0.992 / 0.996 | Good | 6.2% |
| SSH-Patator | 1.000 / 0.965 / 0.982 | Good | 4.6% (was 100% under the original threshold) |
| Portscan | 0.916 / 0.998 / 0.955 | Weak (precision) | 0.9% |
| Slowloris | 0.921 / 0.695 / 0.792 | Weak | 50.9% |
| Slowhttptest | 0.427 / 0.500 / 0.461 | **Bad** | 84.2% |

## 4. Explainability metrics (not recomputed for the variants; they do not depend on the threshold)
| Metric | Value | Verdict | Can it be better? |
|---|---|---|---|
| SHAP additivity error | 1.8e-5 | Best | - |
| Deletion test (drop in the predicted probability when the top features are removed) | 0.753 +/- 0.020 (Normal 0.047, Unknown 0.275) | Good for attacks, Weak for Normal/Unknown | Normal and Unknown explanations barely change the prediction |
| Narrative audit checks (a)-(e) | 1.000 | Best | - |
| Narrative cue-direction consistency (check f) | 0.823 (GoldenEye 0.48, FTP-Patator 0.43, DDoS 0.75) | Weak | Diagnosed as mostly an audit-criterion artefact (`narrative_direction_v1/`); fix waits for the owner |
| Human evaluation of the explanations | none | Bad (missing) | Needs a small analyst study |

## 5. Current issues, in order of importance
1. **Slow DoS is still the weakest class.** Slowhttptest F1 0.46; 58% of the merged class is still rejected as Unknown under `slow_dos_normal5` (open recall 0.42). Rare class, few validation flows.
2. **Precision of Unknown is about 4%.** 878 zero-day flows among about 23,200 Unknown calls. Most Unknown alarms are known flows (Normal or rare attacks). The base rate (0.2% zero-day) limits this on any threshold.
3. **All 879 zero-day flows are called Normal by the closed-set model.** They are caught only because their Normal confidence is low. Infiltration and Web Attack look like Normal; Infiltration detection is seed-sensitive (27/36 on seed 44 under `normal5`).
4. **Normal flows called Portscan: 2,815.** A third are "Attempted" flows (labelling policy, decision D2).
5. **Calibration mismatch.** The validation set has 28% Normal, the test set 78%; this is mostly class mix, not drift (Normal rejected 9.7% on validation vs 10.3% on test). Normal-only calibration removes the dependence on the mix.
6. **Seed sensitivity.** Seed 42 is the weakest seed; macro F1 varies +/- 0.01 and rare-class rejection varies a lot. The Normal-5% calibration was verified on 2 seeds only, not 5.
7. **Validation has no GoldenEye, Slowloris, FTP-Patator or SSH-Patator flows** (block-grouped split of the training period), so no threshold can be tuned for them.
8. **Data scope.** One lab, one week; no cross-dataset result (CIC-IDS2018 is on hold). 83% of the zero-day flows are Botnet.
9. **No human evaluation** of narratives or remediation suggestions.

## 6. What is left to implement
Owner decisions are in `TODO.md`. Not started, each needs a go:
- Make `normal5` (or `slow_dos_normal5`) the default checkpoint and dashboard model (D6); today the frozen original is the default.
- 5-seed evaluation of the Normal-5% calibration (closes issue 6).
- Per-class validation blocks for the rare classes (issue 7).
- Attempted-flow policy (D2) and the narrative cue-direction fix (issue in section 4).
- Random Forest Normal-vs-attack discriminator: promising on 2 seeds (Normal alarms about 3% at detection 0.99) but exploratory, not in the pipeline, and needs the pickle decision (D3) plus a pre-registered 5-seed run.
- Cross-dataset study on CIC-IDS2018 (on hold), keep or remove the dormant 2018 code (D5), disk cleanup (D4).

## 7. Tried and not adopted
Hard-negative mining, a two-stage (attack vs Normal, then type) model, Normal-gating rules and alternative rejection scores (energy, logit gap, distances): none beat simply lowering the threshold. See `EXPERIMENTS.md`.
