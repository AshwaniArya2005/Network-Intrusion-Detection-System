"""Why do narratives fail the cue-direction audit (check f) for some classes? A diagnosis of the narrative / audit layer only: no retraining, no threshold or model change.

    python scripts/narrative_direction_diagnosis.py        # needs the dataset; reference checkpoint (seed 42); ~5 min

Check (f) (src/xai/narrative_audit.directional_consistency) compares the direction of a narrative cue ("elevated", "reduced", ...: the flow's z-score against the GLOBAL training mean / std)
with the sign of rho = Spearman(feature value, SHAP value of the predicted class) over a seeded sample of 3,000 training rows of ALL classes. For every (class, feature) pair with at least
MIN_FAIL failures in the stored narrative study (results/experiments/phase4/metrics/xgboost/narrative_test_58f_failures.csv) this script measures, on the reference model:
  rho_audit   the audit's pooled rho, recomputed here (compared with the rho quoted in the stored failure reasons, seed 42)
  rho_class   the same correlation inside the class's own training rows (class-balanced sample, up to PER_CLASS rows per class)
  rho_other   ... over the rows of the other classes (same balanced sample)
  eta         correlation ratio of SHAP on 10 quantile bins of the value over the balanced sample: 0 = no relation, 1 = SHAP is a function of the bin; eta far above |rho| means a strong but
              NON-MONOTONE relation (a Spearman sign then says little)
  peak_bin    the value bin (1 low ... 10 high) where the class's mean SHAP is highest; an interior bin = the feature supports the class inside a value interval, not above / below a level
  class_z     median z-score of the class's own flows on the feature, i.e. the cue a typical flow of the class would get
  share_in_cue_band  share of the class's own flows whose value falls in the band of the failing cue (z >= 0.3 for high cues, z <= -0.3 for low cues)
Output: results/experiments/narrative_direction_v1/pairs.csv (one row per failing pair) and bins.csv (mean SHAP per value bin).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import shap
from scipy.stats import spearmanr

from pipelines.run_feature_reduction_study import seed_data
from pipelines.run_xai_study import TRAIN_SHAP_ROWS, correlation_matrix
from scripts.make_reference_checkpoint import RECORD, SEED, TIER, artifact_paths, sha256
from src.models.model_factory import create_model
from src.preprocessing import Preprocessor
from src.utils.config_loader import load_config, load_feature_sets, resolve_path

EXP = resolve_path("results/experiments")
OUT = EXP / "narrative_direction_v1"
FAILURES = EXP / "phase4/metrics/xgboost/narrative_test_58f_failures.csv"
MIN_FAIL, PER_CLASS, N_BINS = 10, 1000, 10
HIGH_CUES = {"elevated", "unusually high", "extremely high"}


def rho(x: np.ndarray, s: np.ndarray) -> float:
    return 0.0 if len(x) < 5 or np.std(x) == 0 or np.std(s) == 0 else float(spearmanr(x, s)[0])


def main() -> int:
    config = load_config()
    config["dashboard"]["feature_set"] = str(TIER)
    cfg, _, splits = seed_data(config, load_feature_sets(), SEED)
    cfg["dashboard"]["feature_set"] = str(TIER)
    paths = artifact_paths(cfg)
    expected = json.loads(RECORD.read_text())["artifacts"]
    bad = [k for k, p in paths.items() if p.exists() and sha256(p) != expected[k]["sha256"]]
    if bad:
        raise SystemExit(f"SHA-256 mismatch with {RECORD} for {bad}")
    pre = Preprocessor.load_json(paths["preprocessor_json"])
    model = create_model(cfg["model"]["type"], cfg["model"]["params"])
    model.load(str(paths["model"]))
    classes, features = [str(c) for c in pre.target_encoder.classes_], list(pre.numeric_features)
    train = splits.train

    # ---- the failing pairs of the stored narrative study (classic style = same cues as class-relative)
    f = pd.read_csv(FAILURES)
    f = f[f["style"] == "classic"].join(f["reason"].str.extract(r"^(\w+): cue '([^']+)' but SHAP for (.+?) (?:falls|rises) as the value rises \(rho (-?[\d.]+)").rename(
        columns={0: "feature", 1: "cue", 2: "cls", 3: "rho_quoted"}))
    f["rho_quoted"] = f["rho_quoted"].astype(float)
    pairs = f.groupby(["predicted", "feature", "cue"]).agg(n_failures=("flow", "size"), rho_quoted=("rho_quoted", "mean")).reset_index()
    pairs = pairs[pairs["n_failures"] >= MIN_FAIL].sort_values(["predicted", "n_failures"], ascending=[True, False])
    n_all = len(f)

    # ---- the audit's own correlation (pooled seeded sample), recomputed
    rho_audit = correlation_matrix(model, pre, train, features, TRAIN_SHAP_ROWS, SEED)

    # ---- class-balanced sample for the within-class view
    target = cfg["data"]["target_column"]
    rng = np.random.default_rng(SEED)
    idx = np.concatenate([rng.choice(np.flatnonzero((train[target] == c).to_numpy()), min(PER_CLASS, int((train[target] == c).sum())), replace=False) for c in classes])
    Xb = pre.transform_features(train.iloc[idx])
    yb = train[target].iloc[idx].to_numpy()
    raw = shap.TreeExplainer(model.underlying_model).shap_values(Xb)
    sv = np.stack([raw[:, :, c] for c in range(raw.shape[2])]) if np.ndim(raw) == 3 else np.stack(raw)      # (class, row, feature)

    rows, bin_rows = [], []
    for r in pairs.itertuples():
        c, j = classes.index(r.predicted), features.index(r.feature)
        x, s, own = Xb[:, j], sv[c, :, j], yb == r.predicted
        edges = np.unique(np.quantile(x, np.linspace(0, 1, N_BINS + 1)))
        b = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(edges) - 2)
        means = np.array([s[b == k].mean() if (b == k).any() else np.nan for k in range(len(edges) - 1)])
        own_means = np.array([s[(b == k) & own].mean() if ((b == k) & own).any() else np.nan for k in range(len(edges) - 1)])
        ss_tot = ((s - s.mean()) ** 2).sum()
        eta = float(np.sqrt(np.nansum([((b == k).sum()) * (means[k] - s.mean()) ** 2 for k in range(len(means))]) / ss_tot)) if ss_tot > 0 else 0.0
        high = r.cue in HIGH_CUES
        z_own = x[own]
        band = (z_own >= 0.3) if high else (z_own <= -0.3)
        rows.append({"class": r.predicted, "feature": r.feature, "cue": r.cue, "n_failures": r.n_failures, "share_of_all_failures": round(r.n_failures / n_all, 3),
                     "rho_quoted_seed_42_or_mean": round(r.rho_quoted, 3), "rho_audit": round(float(rho_audit[c, j]), 3), "rho_class": round(rho(x[own], s[own]), 3), "rho_other": round(rho(x[~own], s[~own]), 3),
                     "eta": round(eta, 3), "peak_bin": int(np.nanargmax(means)) + 1, "n_bins": len(means), "peak_bin_own_rows": int(np.nanargmax(own_means)) + 1 if np.isfinite(own_means).any() else -1,
                     "class_z_median": round(float(np.median(z_own)), 2), "share_in_cue_band": round(float(band.mean()), 3),
                     "n_class_rows": int(own.sum())})
        for k, m in enumerate(means):
            bin_rows.append({"class": r.predicted, "feature": r.feature, "bin": k + 1, "mean_shap_all_rows": m, "mean_shap_class_rows": own_means[k], "n_all": int((b == k).sum()), "n_class": int(((b == k) & own).sum()),
                             "z_low": float(edges[k]), "z_high": float(edges[k + 1])})
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "pairs.csv", index=False)
    pd.DataFrame(bin_rows).round(4).to_csv(OUT / "bins.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
