"""Deep SVDD: scores files by squared distance from a fixed centre.

This is a simplified version: an MLPRegressor (15-32-8-8) is trained to output the
constant vector 0.1 for benign files. The original method (Ruff et al., 2018) sets
the centre from the data and removes bias terms so the network cannot collapse to
a constant. Neither is done here.
"""
import numpy as np
from sklearn.neural_network import MLPRegressor

from models.base import BaseDetector
from models.mlp_utils import backward, forward


class DeepSVDDDetector(BaseDetector):
    name = "Deep SVDD"

    def __init__(self, rep_dim=8, hidden_dim=32, max_iter=30, random_state=42):
        self.center = np.full(rep_dim, 0.1)
        self.model = MLPRegressor(
            hidden_layer_sizes=(hidden_dim, rep_dim), activation="relu", solver="adam",
            max_iter=max_iter, random_state=random_state,
            early_stopping=True, n_iter_no_change=5)

    def fit(self, X_train):
        self.model.fit(X_train, np.tile(self.center, (len(X_train), 1)))

    def score_samples(self, X):
        return np.sum((self.model.predict(X) - self.center) ** 2, axis=1)

    def score_gradient(self, X):
        """Exact gradient of the score, used by the direct attacks."""
        output, masks = forward(self.model, X)
        return backward(self.model, masks, 2.0 * (output - self.center))
