# To do

State of the project: the corrected CIC-IDS2017 system is finished as a baseline (frozen, protected by `scripts/baseline_manifest.py verify`). What is left is below, in priority order. Items marked **decision** wait for the owner; nothing marked so is to be done without a go.

## 1. Decisions waiting for the owner
| # | Decision | Context | Where |
|---|---|---|---|
| D1 | **Global open-set threshold: adopt the 2% candidate, reject it, or defer.** | Halves false-Unknown (0.077 to 0.042, 5-seed mean) and lifts precision of Unknown (0.025 to 0.045), but costs about 1.3 points of zero-day detection (0.996 to 0.983). The frozen 5% threshold (about 0.99995) stays the reference until decided. | `EXPERIMENTS.md` section 14, `results/experiments/open_set_pseudo_unknown_v1/` |
| D2 | **Policy for "Attempted" flows:** relabel as Normal (current), drop, or ignore. | 43% of the closed-set Normal to Portscan false positives are Attempted flows. No model change, no zero-day risk. | `ERROR_ANALYSIS.md` |
| D3 | **Pickle:** switch the dashboard to JSON-only and delete `preprocessor_58.pkl`; implement the scaler without scikit-learn internals. | JSON preprocessor is committed and verified identical. | `PICKLE_REVIEW.md` |
| D4 | **Disk cleanup:** approve a specific list from the inventory. | Nothing is deleted until approved. | `DISK_CLEANUP_INVENTORY.md` |
| D5 | **Keep or remove the dormant 2018 streaming code** (`src/data_streaming.py`, `src/label_harmonisation.py`, `scripts/stream_cic2018.py` and their tests). | Unused while item 5 is on hold. | `data/DATASETS.md` section 2 |
| D6 | **Which checkpoint is the dashboard default:** the seed-42 reference (committed, the weakest of the 5 seeds, fixed in advance) or the seed-44 variant (owner-chosen after seeing the 5-seed table). | Both are committed and verified; switching the default changes the documented reference numbers in `MODEL_CARD.md`. | `MODEL_CARD.md` (seed-44 section) |

## 2. Work to do on the existing CIC-IDS2017 system
| # | Task | Notes |
|---|---|---|
| T1 | **Narrative cue-direction audit (check f): replace the monotone test with a class-band test, keep the old test as an information column.** | Cause identified: the cue wording is accurate (95-100% of the class's flows sit in the cue's band for the main pairs) but check (f) requires a monotone Spearman trend, while the model's SHAP is a strong non-monotone function of the value (correlation ratio 0.75-1.0 against rho 0.11-0.76), and the sign of rho flips with the class mix. 19% of failures are threshold noise (|rho| 0.108-0.114 against a 0.10 cut-off). Evidence: `results/experiments/narrative_direction_v1/pairs.csv`, `scripts/narrative_direction_diagnosis.py`. Narrative / audit layer only; needs a re-run of the 5-seed narrative study (long, run alone). |
| T2 | **Slow-DoS and rare classes: report, do not tune.** **Slow-DoS view done** (`EXPERIMENTS.md` section 16, `scripts/slow_dos_view.py`) **and a trained `slow_dos` scheme model with checkpoint, dashboard and plots** (section 16b; seed 42 only, 5 seeds of the retrained model not run; deployed 70.8% of slow DoS still rejected); the remaining part is to quote the rare-class numbers as 5-seed means everywhere. | Slowhttptest and Slowloris as one "slow DoS" alert class (recall 0.92, precision 0.99; macro F1 0.921 to 0.987, accuracy unchanged); quote rare-class numbers as 5-seed means with intervals, never seed 42 alone (SSH-Patator rejection is 0.60 on average, 1.00 for seed 42). Cause is the missing late attack phase in training; no safe 2017-only model fix (`ERROR_ANALYSIS.md`). |
| T3 | **Explanations of Normal and Unknown flows are weak.** | Deletion drop 0.047 (Normal) and 0.275 (Unknown) against 0.753 overall. A design change (explain rejection by confidence or distance instead of the top class's SHAP). |
| T4 | **Human evaluation of the explanations and the remediation text.** | Needs analysts or groupmates, not code. Portscan remediation support is 55% against 47% by chance. Until done, claim only automated faithfulness and narrative consistency, not analyst usefulness. |
| T5 | **Report seed-sensitive results with intervals** (SSH-Patator rejection, Infiltration detection on 36 flows, rotation Portscan 0.51 +- 0.27). | Data-limited; documentation only. |
| T6 | **Figures index for the results section (later).** | Removed for now. A candidate list of 14 existing plots was drafted (closed-set and deployed confusion matrices, slow-DoS merged view, ROC vs recall, open-set trade-off, false-Unknown per class, pseudo-unknown threshold selection, held-out-class rotation, SHAP faithfulness, narrative audit, remediation coherence, dashboard screenshot); it is in the git history (`git log --all --oneline -- handoff/MODEL_CARD.md`, the commit before its revert). Re-add when the group decides which plots go in. |

## 3. On hold: cross-dataset generalisation on CIC-IDS2018
**Status: completely on hold by the owner's decision. Do not download, process or run any cross-dataset experiment until the owner says go.**

Goal (novelty 4): train on the corrected CIC-IDS2017 and test on the corrected CSE-CIC-IDS2018 (all 83 features are shared), and the reverse direction, to separate same-lab transfer from independent generalisation. Approved design and what exists:
- Label harmonisation decided and tested: FTP/SSH brute force merged with Patator, the three DDoS tools become `DDoS`, Portscan stays 2017-only, 2018 `Infiltration - NMAP Portscan` not auto-mapped, Heartleech never merged into Heartbleed, Slowhttptest 2017-only in practice, Attempted flows become Normal in both datasets and every metric is also reported without them (`src/label_harmonisation.py`, `tests/test_label_harmonisation.py`).
- Streaming test done (small, resumable, strict label check, 83 features available; the server speed varied from 10 KB/s upwards): `results/experiments/streaming_test_2018/report.json`, `data/DATASETS.md` section 2.
- Planned steps after a go: (1) full streaming download and compact processing (needs free disk; 3-4 GB free at last check, see D4); (2) cross-dataset training and evaluation on the shared classes, with the closed-set and deployed (open-set) views kept apart; (3) zero-day families that exist in both datasets; (4) report without and with Attempted flows; (5) pre-register the protocol before any run.
- Expected benefit: the 2018 slow-DoS sessions may cover the late attack phase missing from the 2017 training data (`ERROR_ANALYSIS.md`, conclusion 4).

## 4. Ground rules that still apply
Frozen baseline untouched (`python scripts/baseline_manifest.py verify` must show 0 changed, 0 missing, 0 new); no threshold adopted without D1; no claim of explanation quality from narratives that merely read well; closed-set and deployed (open-set) performance always reported separately (`EXPERIMENTS.md` section 15); at most two heavy jobs at once.
