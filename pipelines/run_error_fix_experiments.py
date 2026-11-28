"""Validation-based experiments for the three classification problems of the baseline (E1 Normal -> Portscan, E2 Slowhttptest -> Normal, E3 Slowloris <-> Slowhttptest).

    python pipelines/run_error_fix_experiments.py --step check                       # the re-implemented training path must reproduce the baseline probabilities exactly
    python pipelines/run_error_fix_experiments.py --step run [--candidates ...] [--seeds 42 43 44 45 46]

PROTOCOL (declared before the runs, see PREREGISTRATION.md in the output folder)
  Selection split: the TRAINING PERIOD only (the training and validation parts of the baseline split, sorted by time). Per class, the first 80% of the flows (by capture time) form the
  FIT part, 1% are dropped as a gap, the last 19% form the TEMPORAL VALIDATION part (the same construction as the baseline's train / test cut, one level earlier). The baseline's own
  validation split is block-grouped inside the same time range and scores 0.9999 accuracy, so it cannot show these errors; the temporal validation part can (see validation_realism.csv).
  Every candidate is trained ONCE per seed on the fit part and scored on the temporal validation part (selection), the test split and the held-out zero-day families (reported afterwards).
  The open-set threshold of every candidate is the 5% quantile of the max-probability of the temporal validation flows (validation only). Decision-rule candidates (class thresholds / biases)
  post-process the probabilities of a trained model and are tuned on the temporal validation part only.
  Nothing of the baseline or of any test label is modified; the baseline pilot results stay the reference.
Outputs in results/experiments/error_analysis_v1/fixes/: fix_results.csv (one row per seed x candidate: val_* test_* zero-day metrics), rule_parameters.csv, validation_realism.csv.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from pipelines.run_error_analysis import seed_data_meta
from pipelines.run_feature_reduction_study import load_rankings
from src.models.model_factory import create_scheme_model
from src.preprocessing import Preprocessor, balanced_sample_weight
from src.utils.config_loader import load_config, load_feature_sets, resolve_path
from src.utils.logger import add_file_logging, get_logger

logger = get_logger(__name__)
OUT = "results/experiments/error_analysis_v1/fixes"
N, P, SH, SL = "Normal", "Portscan", "DoS Slowhttptest", "DoS Slowloris"
BIG = ["Normal", "DoS Hulk", "DDoS", "Portscan"]

# candidate registry: name -> specification (see train_candidate). `kind` "fit" trains a model; "rule" post-processes the probabilities of a trained model.
SPECS: dict[str, dict] = {
    "base": {"kind": "fit"},
    "attempted_drop": {"kind": "fit", "drop_attempted": True},
    "cw075": {"kind": "fit", "power": 0.75},
    "cw100": {"kind": "fit", "power": 1.0},
    "slow_x3": {"kind": "fit", "mult": {SH: 3.0, SL: 3.0}},
    "oversample_slow": {"kind": "fit", "oversample": {SH: 5000, SL: 5000}},
    "undersample_big": {"kind": "fit", "cap": {c: 30000 for c in BIG}},
    "feat_top30": {"kind": "fit", "top": 30},
    "feat_stable": {"kind": "fit", "stable_top": 40},
    "hierarchical": {"kind": "fit", "hierarchical": True},
    "rule_portscan": {"kind": "rule", "rule": "portscan", "base": "base"},
    "rule_slow_bias": {"kind": "rule", "rule": "slow_bias", "base": "base"},
    "rule_both": {"kind": "rule", "rule": "both", "base": "base"},
    # declared in PREREGISTRATION.md as the afterwards-run combination of the candidates that qualified (feat_stable on Track S, rule_portscan on Track P)
    "stable_plus_rule_portscan": {"kind": "rule", "rule": "portscan", "base": "feat_stable"},
}


# ------------------------------------------------------------------ splits
def temporal_validation(df: pd.DataFrame, frac_fit: float = 0.80, gap: float = 0.01) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per class (label): earliest `frac_fit` of the flows by capture time -> fit, next `gap` dropped, the rest -> validation."""
    r = df.groupby("attack_cat")["meta_timestamp"].rank(method="first", pct=True)
    return df[r <= frac_fit].reset_index(drop=True), df[r > frac_fit + gap].reset_index(drop=True)


# ------------------------------------------------------------------ training
def top_pair_features(fit_df: pd.DataFrame, ranking: list[str], k: int) -> list[str]:
    """The k features (outside the ranking's top 30) that best separate Slowloris from Slowhttptest on the FIT part (rank-sum AUC), training data only."""
    from scipy.stats import rankdata
    a, b = fit_df.loc[fit_df.attack_cat == SL, ranking].fillna(0.0).to_numpy(), fit_df.loc[fit_df.attack_cat == SH, ranking].fillna(0.0).to_numpy()
    score = {}
    for j, f in enumerate(ranking):
        r = rankdata(np.concatenate([a[:, j], b[:, j]]))
        score[f] = abs((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)) - 0.5)
    return [f for f in sorted(score, key=score.get, reverse=True) if f not in ranking[:30]][:k]


def stable_features(fit_df: pd.DataFrame, ranking: list[str], k: int) -> list[str]:
    """The k features whose distribution drifts least WITHIN the slow-DoS classes over the capture time of the FIT part: per class (Slowhttptest, Slowloris) the earliest 70% of its flows
    against the latest 30%, Kolmogorov-Smirnov statistic; a feature is scored by its larger statistic. Uses fit data only (the temporal validation part is never read)."""
    from scipy.stats import ks_2samp
    worst = pd.Series(0.0, index=ranking)
    for c in (SH, SL):
        g = fit_df[fit_df.attack_cat == c].sort_values("meta_timestamp", kind="stable")
        cut = int(len(g) * 0.7)
        early, late = g.iloc[:cut][ranking].fillna(0.0), g.iloc[cut:][ranking].fillna(0.0)
        worst = np.maximum(worst, pd.Series({f: ks_2samp(early[f], late[f]).statistic for f in ranking}))
    return [f for f in ranking if f in set(worst.nsmallest(k).index)]


def train_candidate(cfg: dict, fit_df: pd.DataFrame, ranking: list[str], spec: dict, seed: int):
    """Train one model on `fit_df` as the baseline does (Preprocessor, balanced ** power sample weights, XGBoost), with the candidate's modification."""
    features = list(ranking[:spec["top"]]) if "top" in spec else stable_features(fit_df, list(ranking), spec["stable_top"]) if "stable_top" in spec else list(ranking)
    if spec.get("add_pair"):
        features += top_pair_features(fit_df, ranking, spec["add_pair"])
    frame = fit_df[~fit_df.meta_attempted] if spec.get("drop_attempted") else fit_df
    parts = []
    for c, g in frame.groupby("attack_cat"):
        if c in spec.get("cap", {}) and len(g) > spec["cap"][c]:
            g = g.sample(spec["cap"][c], random_state=seed)
        if c in spec.get("oversample", {}) and len(g) < spec["oversample"][c]:
            g = pd.concat([g, g.sample(spec["oversample"][c] - len(g), replace=True, random_state=seed)])
        parts.append(g)
    frame = pd.concat(parts).sort_index(kind="stable").reset_index(drop=True)   # original row order: XGBoost's row subsampling depends on it, so a candidate that changes no rows must see the baseline's order
    target = cfg["data"]["target_column"]
    pre = Preprocessor(feature_list=features, target_column=target).fit(frame)
    X, y = pre.transform(frame)
    normal_index = list(pre.target_encoder.classes_).index(cfg["data"]["normal_category"])
    hier = bool(spec.get("hierarchical"))
    model = create_scheme_model(cfg["model"]["type"], cfg["model"]["params"], hier, normal_index, cfg["model"].get("stage1_params"), cfg["model"].get("stage1_class_weight_power", 0.5))
    w = None if hier else balanced_sample_weight(y, spec.get("power", cfg["model"].get("class_weight_power", 0.5)))
    if spec.get("mult") and w is not None:
        mult = np.ones(len(y))
        for c, f in spec["mult"].items():
            mult[frame[target].to_numpy() == c] = f
        w = w * mult
    model.fit(X, y, sample_weight=w)
    return model, pre, features


def probs_of(model, pre, df: pd.DataFrame) -> np.ndarray:
    return model.predict_proba(pre.transform_features(df))


# ------------------------------------------------------------------ metrics
def known_metrics(y: np.ndarray, probs: np.ndarray, classes: list[str], prefix: str, pred: np.ndarray | None = None) -> dict:
    k = len(classes)
    ix = {c: i for i, c in enumerate(classes)}
    pred = probs.argmax(axis=1) if pred is None else pred
    cm = np.bincount(y * k + pred, minlength=k * k).reshape(k, k)
    tp = np.diag(cm).astype(float)
    rec, prec = tp / np.maximum(cm.sum(1), 1), tp / np.maximum(cm.sum(0), 1)
    f1 = np.where(prec + rec > 0, 2 * prec * rec / np.maximum(prec + rec, 1e-12), 0.0)
    attack = np.arange(k) != ix[N]
    others = [i for i, c in enumerate(classes) if c not in (SH, SL)]
    out = {f"{prefix}accuracy": tp.sum() / cm.sum(), f"{prefix}macro_f1": float(f1.mean()), f"{prefix}normal_fpr": float(cm[ix[N], attack].sum() / cm[ix[N]].sum()),
           f"{prefix}normal_to_portscan": float(cm[ix[N], ix[P]] / cm[ix[N]].sum()), f"{prefix}slow_f1_mean": float((f1[ix[SH]] + f1[ix[SL]]) / 2),
           f"{prefix}others_macro_f1": float(f1[others].mean()), f"{prefix}sh_to_normal": float(cm[ix[SH], ix[N]] / cm[ix[SH]].sum()),
           f"{prefix}sl_to_sh": float(cm[ix[SL], ix[SH]] / cm[ix[SL]].sum()), f"{prefix}sh_to_sl": float(cm[ix[SH], ix[SL]] / cm[ix[SH]].sum())}
    for i, c in enumerate(classes):
        out[f"{prefix}recall_{c}"], out[f"{prefix}precision_{c}"], out[f"{prefix}f1_{c}"] = float(rec[i]), float(prec[i]), float(f1[i])
    return out


def clean_normal_views(y: np.ndarray, pred: np.ndarray, attempted: np.ndarray, classes: list[str], prefix: str) -> dict:
    """Normal -> attack rates restricted to the Normal flows WITHOUT the 'Attempted' marker (a secondary view; no label is changed)."""
    ix = {c: i for i, c in enumerate(classes)}
    m = (y == ix[N]) & ~attempted
    return {f"{prefix}clean_normal_fpr": float((pred[m] != ix[N]).mean()), f"{prefix}clean_normal_to_portscan": float((pred[m] == ix[P]).mean()),
            f"{prefix}attempted_normal_to_portscan": float((pred[(y == ix[N]) & attempted] == ix[P]).mean())}


def open_metrics(p_val: np.ndarray, p_test: np.ndarray, p_unknown: np.ndarray, target: float) -> dict:
    thr = float(np.quantile(p_val.max(axis=1), target))
    c_test, c_unk = p_test.max(axis=1), p_unknown.max(axis=1)
    return {"open_threshold": thr, "zero_day_detection": float((c_unk < thr).mean()), "false_unknown_test": float((c_test < thr).mean()), "false_unknown_val": float((p_val.max(axis=1) < thr).mean()),
            "zero_day_auroc": float(roc_auc_score(np.r_[np.zeros(len(c_test)), np.ones(len(c_unk))], -np.r_[c_test, c_unk]))}


# ------------------------------------------------------------------ decision rules (tuned on the temporal validation part only)
def decide(probs: np.ndarray, classes: list[str], tau_portscan: float | None, bias: dict[str, float] | None) -> np.ndarray:
    ix = {c: i for i, c in enumerate(classes)}
    p = probs.copy()
    if bias:
        for c, b in bias.items():
            p[:, ix[c]] *= b
    pred = p.argmax(axis=1)
    if tau_portscan is not None:
        flag = (pred == ix[P]) & (probs[:, ix[P]] < tau_portscan)
        q = p.copy()
        q[:, ix[P]] = -1
        pred = np.where(flag, q.argmax(axis=1), pred)
    return pred


def tune_rule(rule: str, p_val: np.ndarray, y_val: np.ndarray, classes: list[str]) -> dict:
    """Grid search on the temporal validation part. Portscan threshold: minimise Normal -> Portscan with Portscan recall >= baseline - 0.005 and other-class macro F1 >= baseline - 0.005.
    Slow-class biases: maximise the mean F1 of the two slow classes with Normal FPR <= baseline + 0.001 and other-class macro F1 >= baseline - 0.005."""
    base = known_metrics(y_val, p_val, classes, "")
    best = {"tau_portscan": None, "bias": None}
    best_obj = None

    def ok(m):
        return (m["others_macro_f1"] >= base["others_macro_f1"] - 0.005 and m[f"recall_{P}"] >= base[f"recall_{P}"] - 0.005 and m["normal_fpr"] <= base["normal_fpr"] + 0.001)

    taus = [None] + [0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999] if rule in ("portscan", "both") else [None]
    biases = [None] + [{SH: a, SL: b} for a in (1.0, 1.5, 2.0, 3.0, 5.0, 8.0) for b in (1.0, 1.5, 2.0, 3.0) if (a, b) != (1.0, 1.0)] if rule in ("slow_bias", "both") else [None]
    for tau in taus:
        for bias in biases:
            m = known_metrics(y_val, p_val, classes, "", decide(p_val, classes, tau, bias))
            if not ok(m):
                continue
            obj = (-m["normal_to_portscan"] if rule == "portscan" else m["slow_f1_mean"] if rule == "slow_bias" else m["slow_f1_mean"] - 2 * m["normal_to_portscan"])
            if best_obj is None or obj > best_obj + 1e-12:
                best_obj, best = obj, {"tau_portscan": tau, "bias": bias}
    return best


# ------------------------------------------------------------------ run
def run_seed(config, feature_sets, seed, names, rk, out):
    cfg, sets, splits = seed_data_meta(config, feature_sets, seed)
    train_period = pd.concat([splits.train, splits.val], ignore_index=True).sort_values("meta_timestamp", kind="stable").reset_index(drop=True)
    fit_df, val_df = temporal_validation(train_period)
    target = cfg["data"]["target_column"]
    target_rate = cfg["open_set"]["target_false_unknown_rate"]
    res_path, rule_path = out / "fix_results.csv", out / "rule_parameters.csv"
    done = set(pd.read_csv(res_path).query("seed == @seed").candidate) if res_path.exists() else set()
    store: dict[str, tuple] = {}

    for name in names:
        spec = SPECS[name]
        if name in done:
            continue
        t0 = time.time()
        if spec["kind"] == "fit":
            model, pre, features = train_candidate(cfg, fit_df, rk, spec, seed)
            p = (probs_of(model, pre, val_df), probs_of(model, pre, splits.test), probs_of(model, pre, splits.unknown))
            store[name] = (p, pre)
            tune = None
            pred_val = pred_test = None
        else:
            base_name = spec["base"]
            if base_name not in store:
                model, pre, features = train_candidate(cfg, fit_df, rk, SPECS[base_name], seed)
                store[base_name] = ((probs_of(model, pre, val_df), probs_of(model, pre, splits.test), probs_of(model, pre, splits.unknown)), pre)
            p, pre = store[base_name]
            features = list(rk)
        classes = [str(c) for c in pre.target_encoder.classes_]
        y_val = pre.target_encoder.transform(val_df[target].astype(str))
        y_test = pre.target_encoder.transform(splits.test[target].astype(str))
        if spec["kind"] == "rule":
            tune = tune_rule(spec["rule"], p[0], y_val, classes)
            pred_val, pred_test = decide(p[0], classes, tune["tau_portscan"], tune["bias"]), decide(p[1], classes, tune["tau_portscan"], tune["bias"])
            append(rule_path, [{"seed": seed, "candidate": name, "tau_portscan": tune["tau_portscan"], "bias_slowhttptest": (tune["bias"] or {}).get(SH), "bias_slowloris": (tune["bias"] or {}).get(SL)}])
        row = {"seed": seed, "candidate": name, "n_features": len(features), "n_fit_flows": len(fit_df), "n_val_flows": len(val_df), "n_test_flows": len(splits.test),
               **known_metrics(y_val, p[0], classes, "val_", pred_val), **known_metrics(y_test, p[1], classes, "test_", pred_test), **open_metrics(p[0], p[1], p[2], target_rate),
               **clean_normal_views(y_val, p[0].argmax(axis=1) if pred_val is None else pred_val, val_df.meta_attempted.to_numpy(), classes, "val_"),
               **clean_normal_views(y_test, p[1].argmax(axis=1) if pred_test is None else pred_test, splits.test.meta_attempted.to_numpy(), classes, "test_")}
        append(res_path, [row])
        logger.info(f"[{name}] seed={seed}: val slow F1 {row['val_slow_f1_mean']:.3f} | val N->P {row['val_normal_to_portscan']:.4f} | test slow F1 {row['test_slow_f1_mean']:.3f} | test N->P "
                    f"{row['test_normal_to_portscan']:.4f} | zero-day {row['zero_day_detection']:.3f} ({time.time() - t0:.0f}s)")


def append(path: Path, rows: list[dict]) -> None:
    df = pd.DataFrame(rows)
    if Path(path).exists():
        cols = list(pd.read_csv(path, nrows=0).columns)
        extra = [c for c in df.columns if c not in cols]
        if extra:
            raise RuntimeError(f"{Path(path).name}: unexpected new columns {extra}")
        df.reindex(columns=cols).to_csv(path, mode="a", header=False, index=False)
    else:
        df.to_csv(path, index=False)


def final_step(config, feature_sets, seeds, out, with_rule: bool = False) -> None:
    """Like-for-like comparison with the frozen pilot: the drift-stable feature set (chosen from the baseline's own TRAINING part only) trained on the baseline's training part, the open-set threshold from the
    baseline's own validation part, evaluated on the test split and the zero-day flows exactly as the pilot's arm A / 58 features. Compared with the pilot's recorded results of the same seed."""
    fr = config["feature_reduction"]
    rk = load_rankings(resolve_path(fr["out_dir"]))["A_decorr"]
    path = out / ("final_rule_results.csv" if with_rule else "final_results.csv")
    done = set(pd.read_csv(path).seed) if path.exists() else set()
    taus = pd.read_csv(out / "rule_parameters.csv").query("candidate == 'stable_plus_rule_portscan'").set_index("seed").tau_portscan if with_rule else None
    for seed in seeds:
        if seed in done:
            continue
        cfg, sets, splits = seed_data_meta(config, feature_sets, seed)
        model, pre, features = train_candidate(cfg, splits.train, rk, SPECS["feat_stable"], seed)
        p_val, p_test, p_unk = (probs_of(model, pre, d) for d in (splits.val, splits.test, splits.unknown))
        classes = [str(c) for c in pre.target_encoder.classes_]
        y_test = pre.target_encoder.transform(splits.test[cfg["data"]["target_column"]].astype(str))
        pred = decide(p_test, classes, float(taus.loc[seed]), None) if with_rule else p_test.argmax(axis=1)   # the rule's threshold: tuned on the temporal validation part of the fit-part protocol (same seed), not on test
        row = {"seed": seed, "candidate": "feat_stable_rule_final" if with_rule else "feat_stable_final", "n_features": len(features), "features": ";".join(features), **known_metrics(y_test, p_test, classes, "test_", pred),
               **open_metrics(p_val, p_test, p_unk, cfg["open_set"]["target_false_unknown_rate"]), **clean_normal_views(y_test, pred, splits.test.meta_attempted.to_numpy(), classes, "test_")}
        append(path, [row])
        logger.info(f"[final feat_stable] seed={seed}: test macro F1 {row['test_macro_f1']:.4f} | slow F1 {row['test_slow_f1_mean']:.3f} | N->P {row['test_normal_to_portscan']:.4f} | zero-day {row['zero_day_detection']:.3f}")


def check_step(config, feature_sets, out) -> None:
    """The training path used here must reproduce the baseline: train on the baseline's own training part and compare the test probabilities with the saved refit predictions."""
    fr = config["feature_reduction"]
    rk = load_rankings(resolve_path(fr["out_dir"]))["A_decorr"]
    cfg, sets, splits = seed_data_meta(config, feature_sets, fr["ranking_seed"])
    model, pre, features = train_candidate(cfg, splits.train, rk, SPECS["base"], fr["ranking_seed"])
    p = probs_of(model, pre, splits.test)
    saved = pd.read_parquet(resolve_path("results/experiments/error_analysis_v1/_predictions/pred_A58_seed42.parquet"))
    cols = [f"p_{c}" for c in pre.target_encoder.classes_]
    gap = float(np.abs(p - saved[cols].to_numpy(dtype=np.float64)).max())
    ok = gap < 1e-5 and (p.argmax(axis=1) == saved["pred"].to_numpy()).all()
    (out / "check_training_path.txt").write_text(f"max |probability difference| vs the baseline refit: {gap:.3e}; predictions identical: {bool((p.argmax(axis=1) == saved['pred'].to_numpy()).all())}\nRESULT: {'PASS' if ok else 'FAIL'}\n")
    print("training path reproduces the baseline:", ok, f"(max prob gap {gap:.2e})")
    if not ok:
        raise SystemExit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", choices=["check", "run", "final", "final-rule"], required=True)
    ap.add_argument("--candidates", nargs="*", choices=list(SPECS), default=None)
    ap.add_argument("--seeds", nargs="*", type=int, default=None)
    a = ap.parse_args()
    config, feature_sets = load_config(), load_feature_sets()
    out = resolve_path(OUT)
    out.mkdir(parents=True, exist_ok=True)
    add_file_logging(str(out / "fixes.log"))
    if a.step == "check":
        check_step(config, feature_sets, out)
        return
    if a.step in ("final", "final-rule"):
        final_step(config, feature_sets, a.seeds or config["feature_reduction"]["pilot_seeds"], out, with_rule=a.step == "final-rule")
        return
    rk = load_rankings(resolve_path(config["feature_reduction"]["out_dir"]))["A_decorr"]
    names = a.candidates or [n for n in SPECS if n != "stable_plus_rule_portscan"]
    for seed in a.seeds or config["feature_reduction"]["pilot_seeds"]:
        run_seed(config, feature_sets, seed, names, rk, out)


if __name__ == "__main__":
    main()
