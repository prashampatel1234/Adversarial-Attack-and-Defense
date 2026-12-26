"""Fuzzy Logic: one Gaussian membership function per feature.

Centre = benign median, width = IQR / 1.349 (a robust standard deviation).
Score = 1 - mean membership over the features. There is no fuzzy rule base.
"""
import numpy as np

from models.base import BaseDetector


class FuzzyLogicDetector(BaseDetector):
    name = "Fuzzy Logic"

    def fit(self, X_train):
        self.medians_ = np.median(X_train, axis=0)
        q75, q25 = np.percentile(X_train, [75, 25], axis=0)
        # The floor avoids division by zero for features with no spread.
        self.scales_ = np.maximum((q75 - q25) / 1.349, 1e-4)

    def score_samples(self, X):
        z = (X - self.medians_) / self.scales_
        return 1.0 - np.mean(np.exp(-0.5 * z ** 2), axis=1)

    def score_gradient(self, X):
        """Exact gradient of the score, used by the direct attacks."""
        z = (X - self.medians_) / self.scales_
        return np.exp(-0.5 * z ** 2) * z / self.scales_ / X.shape[1]
