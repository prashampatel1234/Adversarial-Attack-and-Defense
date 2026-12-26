"""Autoencoder (15-32-8-32-15): scores files by mean squared reconstruction error."""
import numpy as np
from sklearn.neural_network import MLPRegressor

from models.base import BaseDetector
from models.mlp_utils import backward, forward


class AutoencoderDetector(BaseDetector):
    name = "Autoencoder"

    def __init__(self, hidden_layer_sizes=(32, 8, 32), max_iter=30, random_state=42):
        self.model = MLPRegressor(
            hidden_layer_sizes=hidden_layer_sizes, activation="relu", solver="adam",
            max_iter=max_iter, random_state=random_state,
            early_stopping=True, n_iter_no_change=5)

    def fit(self, X_train):
        self.model.fit(X_train, X_train)

    def score_samples(self, X):
        return np.mean((X - self.model.predict(X)) ** 2, axis=1)

    def score_gradient(self, X):
        """Exact gradient of the score, used by the direct attacks."""
        output, masks = forward(self.model, X)
        residual = X - output
        return 2.0 / X.shape[1] * (residual - backward(self.model, masks, residual))
