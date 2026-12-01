# Metrics, causes, issues and what is left

One page for the project review. **Model: the default** (`configs/config.yaml`): merged `slow_dos` scheme (8 classes: Slowhttptest and Slowloris are one "Slow DoS" class), XGBoost, 58 decorrelated features, seed 42, open-set threshold calibrated on Normal validation flows with a 5% budget (threshold 0.999895). Test split of the corrected CIC-IDS2017: 440,580 known flows (344,301 Normal) and 879 zero-day flows (Botnet 729, Web Attack 103, Infiltration 36, Heartbleed 11). All numbers are one seed (42) unless a row says otherwise; the new default has not been run on 5 seeds. Sources: `results/confusion_matrices/slow_dos_normal5/xgboost/`, `results/experiments/open_set_confusion_v1_slow_dos_normal5/`, `MODEL_CARD.md`. Recompute: `python scripts/open_set_confusion.py`.

Verdict key: **Best** = as good as it can reasonably get; **Good** = fine as is; **Weak** = below what we want; **Bad** = a real problem.

## 1. Closed-set quality (every flow forced into a known class; the threshold plays no part)
| Metric | Value | vs frozen 9-class | Verdict | Cause / why | Room for improvement |
|---|---|---|---|---|---|
| Accuracy | 0.9926 | 0.9921, about the same | Good | 78% of the test flows are Normal and almost all are right | Little left; the errors are Slow DoS and Normal vs Portscan |
| Macro precision / recall / F1 | 0.9869 / 0.9756 / **0.9804** | F1 0.9089, **improved, but not comparable** | Good | The merge removed the Slowhttptest/Slowloris confusion by redefining the task (8 classes, not 9). The 9-class post-hoc merged F1 was already 0.9866 (5-seed) | Slow DoS recall (0.867) is what holds it down |
| Weighted F1 | 0.9927 | 0.9923 | Good | Dominated by Normal | - |
| ROC-AUC macro / PR-AUC macro | 1.0000 / 0.9972 | 0.9999 / 0.9645, improved | Best | Classes are well separated by the 58 features | - |
| Attack-vs-Normal ROC-AUC | 0.9999 | same | Best | - | - |
| Attack detection rate / Normal false-positive rate | 0.9971 / 0.0085 | 0.9973 / 0.0082, marginally worse | Good | - | - |
| FPR at 90 / 95 / 99% detection | 0 / 0 / 0.0026 | 0 / 0 / 0.0019 | Good | Only the last 1% of attacks needs any false alarms | - |
| Calibration ECE / Brier | 0.0070 / 0.0145 | 0.0071 / 0.0142 | Good | Temperature calibration saved with the model | - |
| **Attacks called Normal** | **282 flows (0.29% of attacks)** | 264, slightly worse | Weak | Slow DoS 160, Portscan 71, SSH-Patator 33, DDoS 17, Hulk 1. Slow attacks mimic legitimate slow connections; SSH-Patator has no validation flows | More Slow-DoS and SSH training/validation data; a Normal-vs-attack discriminator (exploratory, see section 6) |
| **Normal called Portscan** | **2,904 flows (0.84% of Normal)** | 2,815, slightly worse | **Bad** | Tiny-packet probe-like Normal flows. In the error analysis 43% of this error type are "Attempted" flows (Botnet connection attempts to closed ports) that the dataset authors flag and the pipeline relabels Normal (`ERROR_ANALYSIS.md`) | Decide the Attempted-flow policy (D2): relabel / drop / ignore. No model change needed |
| Zero-day AUROC / PR-AUC (score 1 - max probability) | 0.9955 / 0.2268 | 0.9944 / 0.1838, improved | AUROC Good, PR-AUC Weak | Zero-day is 0.2% of the test flows, so precision cannot be high at any threshold | Only a better Normality score helps (section 6) |

## 2. Deployed (open-set) metrics: low confidence = Unknown, with the Normal-5% threshold
| Metric | Value | vs frozen 9-class (original rule) | Verdict | Cause / why | Room for improvement |
|---|---|---|---|---|---|
| Normal flows flagged Unknown (false alarms) | **5.93%** (validation 5.01%) | 10.33%, **improved** | Good | The threshold is calibrated on Normal flows, so the target (5%) lands at 5.9% on the test period | The remaining gap is a small shift between periods; rolling recalibration would close it |
| Known flows flagged Unknown | 5.06% (22,310 flows) | 9.25%, **improved** | Good | Same | - |
| Known attacks flagged Unknown | 1.98% | 5.38%, **improved** | Good | Same | - |
| Zero-day detected | **0.9989** (878 of 879) | 1.000, **downgraded** by 1 flow | Best | The missed flow is an Infiltration flow that looks like Normal (35 of 36 found) | At most 1 flow of room |
| Zero-day per family | Botnet 1.000, Heartbleed 1.000, Web Attack 1.000, Infiltration 0.972 | all 1.000 | Good | - | Infiltration is seed-sensitive (27 of 36 on seed 44 with the 9-class model) |
| **Precision of Unknown** | **0.038** | 0.021, **improved** | **Bad** | **88% of the Unknown alerts are Normal flows** (20,408 Normal flows against 878 zero-day flows); the zero-day base rate is 0.2% | Fewer Normal false alarms (Normality discriminator) or a second-stage check; cannot reach high precision at this base rate |
| F1 of Unknown | 0.073 | 0.041, improved | Bad | Same | Same |
| Open-set accuracy (a rejected known flow counts as wrong) | 0.9473 | 0.9075, **improved** | Good | Fewer rejected known flows | - |
| **Open-set macro F1** | **0.9243** | 0.642, **improved** (8 vs 9 classes) | Good | SSH-Patator no longer rejected; the merged class helps | Slow DoS (0.596) and GoldenEye (0.886) are the low ones |
| Open-set macro recall / macro precision | 0.8846 / 0.9964 | 0.595 / not listed | Good | Rejection is the only error type, so precision is about 1 | - |

## 3. Per class: closed set, then deployed
| Class | Support | Closed P / R / F1 | Flagged Unknown (original rule to Normal-5%) | Deployed recall (to) | Verdict | Cause | Room for improvement |
|---|---|---|---|---|---|---|---|
| DDoS | 22,835 | 1.000 / 0.998 / 0.999 | 2.6% to 0.5% | 0.995 | Best | Large, distinct class | - |
| DoS Hulk | 38,033 | 0.999 / 1.000 / 0.999 | 4.2% to 0.8% | 0.992 | Best | Same | - |
| FTP-Patator | 954 | 0.999 / 1.000 / 1.000 | 16.4% to 1.3% | 0.987 | Best | Distinct; was over-rejected because no FTP flow is in validation | - |
| DoS GoldenEye | 1,817 | 0.998 / 0.997 / 0.997 | 38.7% to 20.4% | 0.796 | Weak (deployed) | Closed-set perfect, but no GoldenEye flows in validation, so its low confidence was never tuned for | Per-class validation blocks |
| Normal | 344,301 | 0.999 / 0.992 / 0.995 | 10.0% to 5.9% | 0.938 | Good | 2,904 called Portscan; 5.9% rejected by design | Attempted-flow policy; the 5% budget is a policy choice |
| Portscan | 30,584 | **0.913** / 0.998 / 0.954 | 2.0% to 1.0% | 0.990 | Weak (precision) | The 2,904 Normal flows called Portscan (above) | Attempted-flow policy |
| SSH-Patator | 711 | 1.000 / 0.954 / 0.976 | **100% to 4.6%** | 0.954 | Good now (was Bad) | No SSH flows in validation: the original rule rejected every one | Per-class validation blocks |
| **Slow DoS** | 1,345 | 0.987 / **0.867** / 0.923 | 70.8% to **57.5%** | **0.425** | **Bad** (deployed) | Only 214 validation flows (0.6%); 160 flows (11.9%) look like Normal and 19 like Hulk; the rest have low confidence | More Slow-DoS data, per-class threshold, or accept Slow DoS as "alert" rather than a named class |

## 4. Explainability (not recomputed for the default model; measured on the 9-class reference, they do not depend on the threshold)
| Metric | Value | Verdict | Cause | Room for improvement |
|---|---|---|---|---|
| SHAP additivity error | 1.8e-5 | Best | - | - |
| Deletion test (probability drop when the top features are removed) | 0.753 +/- 0.020 (Normal 0.047, Unknown 0.275) | Good for attacks, Weak for Normal and Unknown | Normal and Unknown are decided by many small contributions, not a few features | Explain Unknown as "distance from every class" instead |
| Narrative audit checks (a)-(e) | 1.000 | Best | - | - |
| Narrative cue-direction consistency (check f) | 0.823 (GoldenEye 0.48, FTP-Patator 0.43, DDoS 0.75) | Weak | Diagnosed as mostly an audit-criterion artefact (`results/experiments/narrative_direction_v1/`) | The fix waits for the owner's go (explanation layer only) |
| Human evaluation of the explanations | none | Bad (missing) | Not done | A small analyst study |

## 5. Current issues, most important first
1. **Slow DoS is still the weakest class deployed** (open recall 0.425, F1 0.596; 57.5% rejected). Few validation flows, and the attack resembles slow legitimate traffic.
2. **Precision of Unknown is 3.8%.** 88% of the Unknown alerts are Normal flows. The 0.2% zero-day base rate makes high precision impossible with a confidence rule.
3. **All 879 zero-day flows are called Normal by the closed-set model.** They are found only because their Normal confidence is low. Infiltration and Web Attack look like Normal; one Infiltration flow is missed.
4. **Normal called Portscan: 2,904 flows** (Portscan precision 0.913). Mostly a labelling-policy question (decision D2).
5. **Validation has no GoldenEye, FTP-Patator or SSH-Patator flows** (block-grouped split of the training period), so no threshold can be tuned for them. GoldenEye is still 20% rejected.
6. **Seed and evidence.** One seed (42, the weakest of the 5 for the 9-class model). The Normal-5% calibration was checked on 2 seeds and the merged scheme on 1. The merged F1 of 0.9804 is not comparable with the 9-class 0.9089.
7. **Data scope.** One lab, one week, no cross-dataset result (CIC-IDS2018 is on hold). 83% of the zero-day flows are Botnet.
8. **No human evaluation** of narratives or remediation suggestions.
9. **Calibration shift.** Validation is 27.8% Normal against 78% on test; Normal-only calibration removes most of the dependence, leaving 5.9% realised against the 5% target.

## 6. What is left to implement
Owner decisions are in `TODO.md`. Not started, each needs a go:
- **5-seed evaluation of the default model** (closes issue 6).
- **Per-class validation blocks** for the rare classes (issue 5).
- **Attempted-flow policy** (D2) and the **narrative cue-direction fix**.
- **Random Forest Normal-vs-attack discriminator:** promising on 2 seeds (Normal alarms about 3% at detection 0.99, against 5.9% now) but exploratory; it needs a pre-registered 5-seed run and the pickle decision (D3) before it can enter the pipeline.
- **Random forest and logistic regression** matrices and metrics for the new default (`run_model.py --model ...`), not yet run.
- **CIC-IDS2018 cross-dataset study** (on hold), keep or remove the dormant 2018 code (D5), further disk cleanup (D4).

## 7. Tried and not adopted
Hard-negative mining, a two-stage (attack vs Normal, then type) model, Normal-gating rules and alternative rejection scores (energy, logit gap, distances): none beat lowering the threshold. See `EXPERIMENTS.md`.
