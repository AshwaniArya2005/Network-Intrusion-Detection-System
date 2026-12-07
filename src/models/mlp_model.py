"""Multilayer Perceptron (MLP) multiclass classifier wrapper implementing BaseModel via SklearnModel."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.neural_network import MLPClassifier

from src.models.sklearn_model import SklearnModel, _filter_kwargs


class MLPModel(SklearnModel):
    """Sklearn MLPClassifier wrapped in SklearnModel with first-layer weight feature importance."""

    def __init__(self, params: dict[str, Any] | None = None):
        filtered = _filter_kwargs(MLPClassifier, params or {})
        super().__init__(MLPClassifier(**filtered))

    def get_feature_importance(self) -> np.ndarray:
        """Return mean absolute first-layer weights per input feature."""
        if not hasattr(self._model, "coefs_") or not self._model.coefs_:
            raise AttributeError(
                f"{type(self._model).__name__} is not fitted yet; "
                "call fit() before get_feature_importance()."
            )

        first_layer_weights = self._model.coefs_[0]
        importance = np.abs(first_layer_weights).mean(axis=1)

        n_features = self._model.n_features_in_

        if importance.shape != (n_features,):
            raise ValueError(
                f"Expected feature importance shape ({n_features},), "
                f"got {importance.shape}."
            )

        if not np.isfinite(importance).all():
            raise ValueError("MLP feature importance contains non-finite values.")

        return importance


def mlp_classifier(params: dict[str, Any] | None = None) -> MLPModel:
    """Instantiate an MLPModel using filtered MLPClassifier hyperparameters."""
    return MLPModel(params)