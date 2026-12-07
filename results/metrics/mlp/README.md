# MLP Metrics (`results/metrics/mlp/`)

Numerical evaluation tables, confusion matrices, KernelSHAP rankings, and open-set routing outputs for the **MLP** (`mlp`) model evaluated under the official **`slow_dos_normal5`** protocol on the corrected CIC-IDS2017 dataset.

---

## 1. Methodology & Experimental Protocol

- **Dataset & Temporal Split:** Corrected CIC-IDS2017 (`data/raw/cic2017_improved/`, deduplicated), using the repository's deterministic per-class temporal split (`75%` earliest flows for train/val, `1%` gap, `24%` latest flows for test; `"Attempted"` flows mapped to `Normal`).
  - Split sizes across every fit: `n_train = 305,404`, `n_val = 37,400`, `n_test = 440,580`, `n_unknown = 879` (`test_hash = c9ccfaf422426e57`, `unknown_hash = 2463d478d1f3130b`).
- **Label Scheme (`data.label_scheme = "slow_dos"`):** 8 known classes (`DDoS`, `DoS GoldenEye`, `DoS Hulk`, `FTP-Patator`, `Normal`, `Portscan`, `SSH-Patator`, `Slow DoS`), where `DoS Slowloris` and `DoS Slowhttptest` are merged into `Slow DoS` and monitored individually via `fine_recall_*`. Four attack families are held out exclusively as zero-day evaluation flows: `Botnet` (`729`), `Web Attack` (`103`), `Infiltration` (`36`), `Heartbleed` (`11`).
- **Model Architecture & Hyperparameters (`model.type = "mlp"`):** Multi-Layer Perceptron (`hidden_layer_sizes = [256, 128, 64]`, `activation = "relu"`, `solver = "adam"`, `alpha = 0.0001`, `batch_size = 256`, `learning_rate_init = 0.001`, `max_iter = 200`, `early_stopping = false`, `random_state` set to fit seed; fit inside the pipeline's preprocessing wrapper with zero leakage).
- **Open-Set Calibration (`open_set.calibration = "normal"`, `target_false_unknown_rate = 0.05`):** For each `(tier, seed)` fit, the confidence threshold `open_set_threshold` is frozen strictly from the `5%` quantile of `max P(y|x)` over **known `Normal` validation flows** (`calibration_false_unknown_alarm_rate_val` ≈ `0.0499–0.0501`, `val_false_unknown_ok = True` across all 18 fits). Validation, test, and zero-day splits are never used for feature ranking or model fitting.
- **Provenance:** All tables here were copied or deterministically aggregated from the completed study in `results/experiments/feature_reduction_v1_mlp_new_protocol/` (`run_manifest.json`) without retraining, approximating, or modifying any source experiment artifact.

---

## 2. Seeds & Statistical Reporting

- **Evaluated Seeds:** `[42, 43, 44]` (`n_seeds = 3`, `18` total fits = 6 feature tiers × 3 seeds).
- **Project Seed Standard:** Using **exactly three seeds (`42, 43, 44`)** is an agreed project requirement for this experiment. Note that legacy repository documentation and default config metadata (`configs/config.yaml` / `ONBOARDING.md`) mention 5 pilot seeds (`42–46`); this experiment intentionally ran the agreed 3-seed protocol via `--seeds 42 43 44`.
- **Aggregation:** All summary CSVs (`tier_summary.csv`, `per_class_metrics.csv`, `shap_importance_summary.csv`, `zero_day_summary.csv`, and `confusion_matrix_*_mean3seeds_*.csv`) report **mean ± sample standard deviation (`ddof=1`)** over seeds `42, 43, 44`.
- **Single-Seed Artifact Scope:** Detailed downsampled ROC/PR curve coordinates (`curves_seed42.npz` in the source experiment folder) are saved only for **seed `42`**; multi-seed curve coordinates do not exist.

---

## 3. Feature-Tier Coverage (`58, 40, 30, 25, 20, 15` — Why `83` Is Absent)

- **Decorrelated Pool (`arm = "A_decorr"`, `method = "ranked"`):** Starting from the `83` raw CICFlowMeter features (`ranking_meta.json`), greedy correlation pruning removes `25` redundant features at `|Pearson r| > 0.95`, yielding the **58-feature decorrelated pool** (`A_decorr_balanced.csv`), ranked once using balanced class-sampled Mutual Information (`ranking_seed = 42`, `2,000` training rows per class).
- **Evaluated Tiers:** Whole decorrelated pool (`58`) followed by top-`40`, `30`, `25`, `20`, and `15` features.
- **Why `83` Is Absent:** Unlike `pipelines/make_model_plots.py` (which uses tiers `83, 58, 40, 30, 20` on the undecorrelated pool), the `A_decorr` controlled feature-reduction protocol defines `58` (not `83`) as its full-pool baseline (`pool_size_after_A = 58`) and adds tier `15` to probe collapse behavior (`--parts ranked`). Therefore, an `83`-feature MLP model was never trained in this experiment.

---

## 4. Separation of Closed-Set vs. Open-Set Metrics

Closed-set and open-set evaluations answer distinct operational questions and must never be conflated:

### Closed-Set Metrics (Known Test Flows Only, `n = 440,580`, No Rejection)
Every known test flow is forced into one of the 8 known classes (`argmax P(y|x)`):
- `accuracy`, `precision`, `recall`, `f1` (macro-averaged over the 8 known classes)
- `detection_rate` (fraction of attack test flows predicted as any attack) and `false_positive_rate` (fraction of `Normal` test flows predicted as any attack)
- `fpr_at_{90,95,99}_detection` (attack-vs-Normal FPR at fixed detection targets)
- `roc_auc_macro`, `pr_auc_macro`, `roc_auc_attack_vs_normal`, and per-class `precision_<cls>`, `recall_<cls>`, `f1_<cls>`, `roc_auc_<cls>`, `pr_auc_<cls>`
- Calibration: `ece` (15 equal-width bins), `brier`
- Fine-grained slow-DoS visibility: `recall_DoS Slowhttptest_as_Slow DoS`, `recall_DoS Slowloris_as_Slow DoS`, `fine_recall_macro`
- Confusion matrices (`confusion_matrix_<T>_*`)

### Open-Set / Zero-Day Metrics (Thresholded `max P(y|x) < open_set_threshold` -> `"Unknown"`)
Evaluated on both known test flows (`440,580`) and held-out zero-day flows (`879`):
- `open_set_threshold` / `threshold_exact` and validation check (`false_unknown_alarm_rate_val`, `calibration_false_unknown_alarm_rate_val`, `val_false_unknown_ok`)
- `unknown_detection_rate`: fraction of all `879` zero-day flows flagged `"Unknown"` (correct rejection)
- `detect_{Botnet,Heartbleed,Infiltration,Web Attack}`: per-family zero-day detection rates (also in `zero_day_summary.csv`)
- `false_unknown_alarm_rate` and per-class `false_unknown_<cls>`: fraction of **known** test flows falsely rejected as `"Unknown"` due to train-to-test shift (note in `per_class_metrics.csv`, `false_unknown_{mean,std}` is an **open-set rejection metric** reported alongside closed-set class metrics for per-class reference)
- `unknown_auroc`: threshold-free AUROC of `1 - max P(y|x)` separating zero-day flows from known test flows
- `known_conf_q05`, `unknown_conf_median`, `unknown_conf_median_<family>`, and `unknown_routing.csv` (how each zero-day family routes before and after thresholding)

---

## 5. File Inventory

### Verbatim Source Tables & Metadata
- `fits.csv` — Complete `18 × 112` per-fit closed-set and open-set results table (`6 tiers × 3 seeds`).
- `confusion_long.csv` — Raw non-zero `(true, pred, count)` closed-set test confusion records (`425` rows).
- `shap_importance.csv` — Raw KernelSHAP feature importance across all 18 fits (`564` rows; `shap_rows = 1000`).
- `unknown_routing.csv` — Per-fit zero-day family routing breakdown (`95` rows).
- `class_mapping.json` — Alphabetical 8 known class indices and 4 held-out unknown families.
- `ranking_meta.json` — Feature correlation pruning and training-only MI ranking metadata.
- `A_decorr_balanced.csv` — Ordered list of the `58` decorrelated features used to slice all tiers.

### Aggregated Summary & Per-Tier Confusion CSVs
- `tier_summary.csv` — 3-seed `mean ± std` (`ddof=1`) across tiers `58, 40, 30, 25, 20, 15`.
- `per_class_metrics.csv` — 3-seed `mean ± std` per `(tier, class)` (`48` rows). Note `false_unknown_*` columns track open-set rejection; all other metric columns are closed-set.
- `shap_importance_summary.csv` — 3-seed `mean ± std` KernelSHAP importance & rank per `(tier, feature)` (`188` rows).
- `zero_day_summary.csv` — 3-seed `mean ± std` per-family open-set detection, confidence median, and primary routed known class (`24` rows).
- `confusion_matrix_<T>_official_slow_dos_normal5.csv` (`T` ∈ `58,40,30,25,20,15`) — Seed-42 closed-set integer test counts (`8 × 8`).
- `confusion_matrix_<T>_official_rownorm_slow_dos_normal5.csv` — Seed-42 row-normalized closed-set proportions (`4` decimals).
- `confusion_matrix_<T>_mean3seeds_slow_dos_normal5.csv` — 3-seed mean closed-set test counts.
- `confusion_matrix_<T>_mean3seeds_rownorm_slow_dos_normal5.csv` — Row-normalized 3-seed mean proportions.
- `README.md` — This file.

---

## 6. Key Summary Metrics (3-Seed Mean ± Std, Seeds `42, 43, 44`)

| Tier | Closed-Set Accuracy | Closed-Set Macro F1 | Closed-Set Normal FPR | Closed-Set Macro ROC-AUC | Open-Set Unknown Detection | Open-Set False Unknown (Known) | Open-Set Unknown AUROC |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 58 | 0.9924 ± 0.0006 | 0.9674 ± 0.0012 | 0.0082 ± 0.0007 | 0.9939 ± 0.0042 | 0.2393 ± 0.3878 | 0.0549 ± 0.0141 | 0.7593 ± 0.0740 |
| 40 | 0.9923 ± 0.0007 | 0.9655 ± 0.0068 | 0.0084 ± 0.0009 | 0.9937 ± 0.0055 | 0.5074 ± 0.4345 | 0.0390 ± 0.0035 | 0.7917 ± 0.0195 |
| 30 | 0.9933 ± 0.0018 | 0.9682 ± 0.0010 | 0.0071 ± 0.0024 | 0.9967 ± 0.0019 | 0.2602 ± 0.4309 | 0.0408 ± 0.0052 | 0.6674 ± 0.1254 |
| 25 | 0.9917 ± 0.0003 | 0.9594 ± 0.0015 | 0.0093 ± 0.0007 | 0.9915 ± 0.0055 | 0.0421 ± 0.0473 | 0.0540 ± 0.0053 | 0.4819 ± 0.2862 |
| 20 | 0.9915 ± 0.0004 | 0.9564 ± 0.0074 | 0.0093 ± 0.0005 | 0.9962 ± 0.0018 | 0.2643 ± 0.4332 | 0.0483 ± 0.0108 | 0.6891 ± 0.1132 |
| 15 | 0.9917 ± 0.0001 | 0.9599 ± 0.0031 | 0.0091 ± 0.0001 | 0.9884 ± 0.0032 | 0.0121 ± 0.0006 | 0.0441 ± 0.0070 | 0.4837 ± 0.2158 |

---

## 7. Known Limitations & Missing Artifacts

1. **No `83`-feature tier CSVs (`confusion_matrix_83_official*.csv`):** Not part of the `58`-feature `A_decorr` protocol.
2. **No `open_set_sweep_40_slow_dos_normal5.csv`:** Per-flow softmax probability sweeps across thresholds were not saved by `run_feature_reduction_study.py` and cannot be reconstructed without retraining.
3. **No saved checkpoints or per-flow predictions:** By design, `models_saved/` and `results/metrics/mlp/` contain no model weights, datasets, or per-flow prediction files (`*.pkl`, `*.joblib`, `*.pt`, etc.).
4. **Deployed-model confusion pair cannot be generated post-hoc without retraining:** `results/confusion_matrices/slow_dos_normal5/mlp/closed_set.png` and `open_set.png` (specifically `open_set.png`) require exact joint counts of `(true_known_class, accepted_predicted_class)` at `max P(y|x) >= open_set_threshold` alongside rejected counts; these cannot be inferred from closed-set `confusion_long.csv` plus row-wise `false_unknown_<cls>` scalars alone without saved per-flow probabilities `y_proba` or model weights.
5. **High variance in MLP open-set zero-day detection across seeds:** While closed-set performance stays stable (`0.9915–0.9933` accuracy), MLP max-softmax probabilities on unseen attacks remain overconfident (`unknown_conf_median` frequently `~0.9999+`, matching the frozen `5%`-Normal validation threshold `~0.999–1.000`), causing wide cross-seed swings in `unknown_detection_rate` (e.g., `0.014–0.687` at tier `58`, `0.006–0.761` at tier `40`).
6. **Zero-day sample composition:** Results on unknown attacks reflect `879` flows dominated by `Botnet` (`83%`), with very small sample sizes for `Heartbleed` (`11`), `Infiltration` (`36`), and `Web Attack` (`103`).
