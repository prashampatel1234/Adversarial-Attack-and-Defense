"""Surrogate network that supplies gradients for the transfer attacks.

Most detectors have no useful gradient, so attacks are built against this
classifier (15-32-16-1, ReLU) and then tested on the detectors. It is trained on
the labelled validation set.
"""
import numpy as np
from sklearn.neural_network import MLPClassifier

import config
from models.mlp_utils import backward, forward


class SurrogateDetector:
    def __init__(self, random_state=config.SEED):
        self.model = MLPClassifier(random_state=random_state, **config.SURROGATE_PARAMS)

    def fit(self, X, y):
        self.model.fit(X, y)
        return self

    def predict_proba(self, X):
        """Probability of malware."""
        return self.model.predict_proba(X)[:, 1]

    def predict(self, X):
        return (self.logit(X) > 0).astype(int)

    def logit(self, X):
        """Score before the sigmoid. Positive means malware."""
        return forward(self.model, X)[0][:, 0]

    def score_gradient(self, X):
        """Exact gradient of the logit.

        It has the same sign as the probability gradient but does not vanish when
        the probability saturates at 1.
        """
        output, masks = forward(self.model, X)
        return backward(self.model, masks, np.ones_like(output))

    def probability_gradient(self, X):
        """Exact gradient of the malware probability."""
        p = self.predict_proba(X)
        return (p * (1 - p))[:, None] * self.score_gradient(X)

    def finite_difference_gradient(self, X, step=1e-4):
        """Numerical probability gradient, kept to check the exact one."""
        gradient = np.zeros_like(X)
        for j in range(X.shape[1]):
            shift = np.zeros(X.shape[1])
            shift[j] = step
            gradient[:, j] = (self.predict_proba(X + shift)
                              - self.predict_proba(X - shift)) / (2 * step)
        return gradient
