"""Feature selection utilities: static config-driven selection, statistical ranking,
and stable-feature identification (features that matter across datasets/feature sets).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_selection import mutual_info_classif

from src.preprocessing import CATEGORICAL_FEATURES, Preprocessor
from src.utils.logger import get_logger

logger = get_logger(__name__)


def rank_by_mutual_info(X: np.ndarray, y: np.ndarray, feature_names: list[str], seed: int = 42,
                        discrete: list[str] | None = None) -> pd.Series:
    """Statistical feature ranking via mutual information with the target.

    `discrete` names label-encoded categorical features, which must be estimated as
    discrete variables: treated as continuous, their arbitrary integer codes make MI
    meaninglessly low. Used as an independent cross-check against SHAP importance rankings
    in the feature-selection / explanation-consistency study (novelty #3).
    """
    mask = np.array([f in (discrete or []) for f in feature_names])
    scores = mutual_info_classif(X, y, discrete_features=mask, random_state=seed)
    return pd.Series(scores, index=feature_names).sort_values(ascending=False)


def redundancy_reorder(ranking: pd.Series, X: np.ndarray, feature_names: list[str], threshold: float) -> pd.Series:
    """Greedy de-duplication of a ranking: walk it best-first and keep a feature only if its
    |correlation| with every feature kept so far is <= threshold; the skipped (redundant)
    features follow, in their original order. Still a permutation of the pool, so top-N sets
    spread over distinct signals instead of five byte-count variants."""
    corr = pd.DataFrame(X, columns=feature_names).corr().abs().fillna(0.0)
    kept: list[str] = []
    deferred: list[str] = []
    for f in ranking.index:
        (deferred if kept and corr.loc[f, kept].max() > threshold else kept).append(f)
    return ranking.reindex(kept + deferred)


def compute_feature_ranking(train_df: pd.DataFrame, pool: list[str], target_column: str,
                            max_rows: int = 20000, seed: int = 42,
                            redundancy_threshold: float | None = None) -> pd.Series:
    """Rank the feature pool by mutual information with the target, using the TRAINING
    split only (a subsample of at most `max_rows` rows keeps the kNN-based estimator fast).
    With `redundancy_threshold`, highly correlated features are pushed down (redundancy_reorder)."""
    if len(train_df) > max_rows:
        train_df = train_df.sample(max_rows, random_state=seed)
    X, y = Preprocessor(feature_list=pool, target_column=target_column).fit(train_df).transform(train_df)
    ranking = rank_by_mutual_info(X, y, pool, seed=seed, discrete=sorted(CATEGORICAL_FEATURES))
    if redundancy_threshold is not None:
        ranking = redundancy_reorder(ranking, X, pool, redundancy_threshold)
    return ranking


def class_balanced_sample(df: pd.DataFrame, target_column: str, per_class: int, seed: int = 42) -> pd.DataFrame:
    """Up to `per_class` random rows of every class (all rows of the classes that have fewer), so rare classes are not drowned out by the large ones
    when a ranking is computed on a subsample."""
    parts = [g.sample(min(len(g), per_class), random_state=seed) for _, g in df.groupby(target_column, sort=True)]
    return pd.concat(parts).sort_index()


def decorrelate_ranking(ranking: pd.Series, X: np.ndarray, feature_names: list[str], threshold: float) -> tuple[pd.Series, pd.DataFrame]:
    """Greedy REMOVAL of redundant features: walk `ranking` best-first and drop a feature whose |Pearson r| with an already kept feature exceeds `threshold`.
    Returns (the kept features in ranking order, a table of the dropped ones with the kept feature they duplicate and the correlation). Unlike
    `redundancy_reorder`, the dropped features leave the pool instead of moving to the end of the ranking."""
    corr = pd.DataFrame(X, columns=feature_names).corr().abs().fillna(0.0)
    kept: list[str] = []
    dropped: list[dict] = []
    for f in ranking.index:
        if kept:
            twin = corr.loc[f, kept].idxmax()
            if corr.loc[f, twin] > threshold:
                dropped.append({"dropped": f, "kept_twin": twin, "abs_r": float(corr.loc[f, twin]), "mi_dropped": float(ranking[f]), "mi_twin": float(ranking[twin])})
                continue
        kept.append(f)
    return ranking.reindex(kept), pd.DataFrame(dropped, columns=["dropped", "kept_twin", "abs_r", "mi_dropped", "mi_twin"])


def balanced_decorrelated_ranking(train_df: pd.DataFrame, pool: list[str], target_column: str, per_class: int = 2000, threshold: float = 0.95,
                                  seed: int = 42) -> tuple[pd.Series, pd.Series, pd.DataFrame, dict[str, int]]:
    """Feature ranking from the TRAINING split only: mutual information with the target on a class-balanced sample (`per_class` rows per class), then greedy removal of
    features correlated above `threshold` with a better-ranked one. Returns (MI of every pool feature, the decorrelated ranking, the dropped table, rows per class used)."""
    sample = class_balanced_sample(train_df, target_column, per_class, seed)
    X, y = Preprocessor(feature_list=pool, target_column=target_column).fit(sample).transform(sample)
    mi = rank_by_mutual_info(X, y, pool, seed=seed)
    kept, dropped = decorrelate_ranking(mi, X, pool, threshold)
    return mi, kept, dropped, sample[target_column].value_counts().sort_index().to_dict()


def data_signature(df: pd.DataFrame, seed: int, extra: str = "") -> str:
    """Short hash of what a ranking was computed from: the frame's shape and columns, ~200 evenly
    spaced rows, the seed and `extra` (pool / source / redundancy settings)."""
    sample = df.iloc[:: max(1, len(df) // 200)]
    content = int(pd.util.hash_pandas_object(sample, index=False).sum()) if len(sample) else 0
    return hashlib.sha256(f"{df.shape}|{list(df.columns)}|{seed}|{extra}|{content}".encode()).hexdigest()[:16]


def _sidecar(path) -> Path:
    return Path(path).with_suffix(".meta.json")


def ranking_is_current(path, signature: str) -> bool:
    """True if the ranking file exists and its sidecar records this exact `signature`."""
    sidecar = _sidecar(path)
    return Path(path).exists() and sidecar.exists() and json.loads(sidecar.read_text()).get("signature") == signature


def write_feature_ranking(ranking: pd.Series, path, signature: str | None = None) -> None:
    """Persist a ranking (feature, score; most important first); with `signature`, also a sidecar
    JSON so a later run can tell whether the ranking still matches its training data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ranking.rename_axis("feature").rename("score").reset_index().to_csv(path, index=False)
    if signature is not None:
        _sidecar(path).write_text(json.dumps({"signature": signature}))
    logger.info(f"Wrote feature ranking ({len(ranking)} features) to {path}")


def get_stable_features(importance_a: dict[str, float], importance_b: dict[str, float], top_k: int = 15) -> list[str]:
    """Return features that rank in the top_k of BOTH importance dicts (e.g. SHAP importance
    computed independently on two datasets), used for cross-dataset generalization (novelty #4).
    """
    top_a = set(pd.Series(importance_a).sort_values(ascending=False).head(top_k).index)
    top_b = set(pd.Series(importance_b).sort_values(ascending=False).head(top_k).index)
    stable = sorted(top_a & top_b, key=lambda f: importance_a.get(f, 0) + importance_b.get(f, 0), reverse=True)
    logger.info(f"Stable features (top-{top_k} in both): {stable}")
    return stable
