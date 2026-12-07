# MLP Plots (`results/plots/mlp/`)

Visualizations for the **MLP** (`mlp`) model under the **`slow_dos_normal5`** protocol (8 known classes with `Slow DoS` merged from `DoS Slowloris` + `DoS Slowhttptest`, `5%` Normal validation open-set calibration), rendered using the repository's plotting module (`src/evaluation/plots.py`) directly from the completed results in `results/experiments/feature_reduction_v1_mlp_new_protocol/` and `results/metrics/mlp/`. No models were retrained and `pipelines/make_model_plots.py` was not executed.

---

## 1. Methodology, Seeds & Feature-Tier Scope

- **Protocol:** Temporal CIC-IDS2017 split (`n_train = 305,404`, `n_val = 37,400`, `n_test = 440,580`, `n_unknown = 879`), MLP (`hidden_layer_sizes = [256, 128, 64]`, `relu`, `adam`).
- **Agreed Project Seed Set (`[42, 43, 44]`):** Three-seed evaluation (`n_seeds = 3`) is an intentional, agreed project requirement for this experiment; summary charts plot **mean ± sample standard deviation (`ddof=1`)** across seeds `42, 43, 44`.
- **Feature Tiers (`58, 40, 30, 25, 20, 15`) & Absence of `83`:** The study evaluates `arm = "A_decorr"`, which removes `25` collinear features (`|Pearson r| > 0.95`) before training, making `58` (not `83`) the full-pool baseline and adding tier `15` (`6 tiers × 3 seeds = 18 fits`). Therefore `83f` plots do not exist.

---

## 2. Generated Plot Descriptions (15 Figures)

### A. Per-Tier Closed-Set Confusion Matrices (`6` PNGs — Seed `42`)
- `confusion_matrix_58f_slow_dos.png`
- `confusion_matrix_40f_slow_dos.png`
- `confusion_matrix_30f_slow_dos.png`
- `confusion_matrix_25f_slow_dos.png`
- `confusion_matrix_20f_slow_dos.png`
- `confusion_matrix_15f_slow_dos.png`

Each heatmap visualizes the exact **seed-42** closed-set test confusion matrix (`n = 440,580` flows, `Normal | Slow DoS | other attacks` grouped block layout matching `plot_confusion_matrix_grouped`), displaying flow counts and row-normalized shares directly from `results/metrics/mlp/confusion_matrix_<T>_official_slow_dos_normal5.csv`.

### B. Per-Tier Closed-Set One-vs-Rest ROC Curves (`6` PNGs — **Seed `42` Only**)
- `roc_curve_58f_slow_dos.png`
- `roc_curve_40f_slow_dos.png`
- `roc_curve_30f_slow_dos.png`
- `roc_curve_25f_slow_dos.png`
- `roc_curve_20f_slow_dos.png`
- `roc_curve_15f_slow_dos.png`

> [!IMPORTANT]
> **Seed 42 Only & Exact AUC Matching:** Curve coordinates exist only for **seed `42`** in `results/experiments/feature_reduction_v1_mlp_new_protocol/curves_seed42.npz` (keyed as `A_decorr|<tier>|<class>|roc_fpr` and `roc_tpr`). Each legend entry displays the exact one-vs-rest `roc_auc_<class>` recorded in `fits.csv` for seed 42, and each figure title states `roc_auc_macro` and `roc_auc_attack_vs_normal` from `fits.csv` for seed 42 (the downsampled NPZ point arrays match `fits.csv` trapezoid AUCs within `<= 0.00125`). These figures do **not** represent 3-seed averages.

### C. Three-Seed Tier-Study Summary Figures (`3` PNGs — Seeds `42, 43, 44`, Mean ± Std)
Generated via `src.evaluation.plots.plot_tier_study(fits, shap_importance, out_dir)`, keeping closed-set and open-set results strictly separate:
- `feature_set_metrics.png` *(Closed-set)* — Test Accuracy, Macro F1, and `Normal` False-Positive Rate (`mean ± std`, seeds `42, 43, 44`) across tiers `58 -> 40 -> 30 -> 25 -> 20 -> 15`.
- `open_set_detection.png` *(Open-set)* — Held-out Zero-Day Detection Rate (`879` flows), False `"Unknown"` Alarm Rate (`440,580` known test flows), and Unknown AUROC (`mean ± std`, seeds `42, 43, 44`) across tiers `58 -> 15`.
- `explanation_stability.png` *(XAI Stability)* — Spearman rank correlation of KernelSHAP feature importances across seeds (`Same features, different seed`) and vs. the `58`-feature full decorrelated pool (`Tier vs full-pool model (same seed)`).

---

## 3. Known Limitations & Missing Plots

1. **Missing `83f` tier plots (`confusion_matrix_83f_slow_dos.png`, `roc_curve_83f_slow_dos.png`):** Not trained in the `58`-feature decorrelated `A_decorr` protocol.
2. **Missing multi-seed ROC curves & Attack-vs-Normal curve trace:** `curves_seed42.npz` stores per-class ROC/PR curves for seed `42` only; seeds `43` and `44` curve arrays and binary `Attack vs Normal` `(fpr, tpr)` coordinates were not saved.
3. **Missing threshold trade-off plot (`open_set_tradeoff_40f.png` / `open_set_sweep_slow_dos.png`):** Requires per-flow threshold sweep CSV data not emitted by `run_feature_reduction_study.py`.
4. **Missing deployed-model confusion matrix pair (`results/confusion_matrices/slow_dos_normal5/mlp/closed_set.png` and `open_set.png`):** Cannot be generated cleanly without retraining or saved per-flow probabilities (`y_proba`, `zero_proba`), because `open_set.png` requires exact joint `(true_known_class, accepted_predicted_class)` cell counts at `max P(y|x) >= open_set_threshold`, which cannot be recovered from closed-set `confusion_long.csv` plus scalar row-wise `false_unknown_<cls>` values.
5. **`.gitignore` behavior:** `.gitignore` ignores `results/plots/*/confusion_matrix_*f*.png` and `results/plots/*/roc_curve_*f*.png` (exempting only `xgboost`). All 15 PNGs exist on disk; force-adding (`git add -f`) is required if/when committing the 12 per-tier PNGs to a branch.
6. **File cleanup & safety:** No datasets, model weights, checkpoints, or per-flow prediction files exist in this directory, and `results/plots/xgboost/`, `results/plots/random_forest/`, and `results/experiments/feature_reduction_v1_mlp_new_protocol/` remain completely untouched.
