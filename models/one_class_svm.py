"""One-Class SVM: learns an RBF boundary around benign files.

nu bounds the share of training files allowed outside the boundary.
gamma="scale" is 1 / (n_features * X.var()) over the whole training matrix, so
features with extreme values make gamma small and the boundary very smooth.
"""
import numpy as np
from sklearn.svm import OneClassSVM

from models.base import BaseDetector, subsample


class OneClassSVMDetector(BaseDetector):
    name = "One-Class SVM"

    def __init__(self, kernel="rbf", nu=0.05, gamma="scale",
                 max_train_samples=10_000, random_state=42):
        self.max_train_samples = max_train_samples
        self.random_state = random_state
        self.model = OneClassSVM(kernel=kernel, nu=nu, gamma=gamma)

    def fit(self, X_train):
        self.model.fit(subsample(X_train, self.max_train_samples, self.random_state))

    def score_samples(self, X):
        # decision_function is positive inside the boundary, so flip the sign.
        return -self.model.decision_function(X)

    def score_gradient(self, X, batch=200):
        """Exact gradient of the score, used by the direct attacks."""
        support, weights = self.model.support_vectors_, self.model.dual_coef_[0]
        gamma, out = self.model._gamma, np.empty_like(X)
        for start in range(0, len(X), batch):
            part = X[start:start + batch]
            distance = ((part[:, None] - support[None]) ** 2).sum(axis=2)
            kernel = np.exp(-gamma * distance) * weights
            out[start:start + batch] = 2 * gamma * (
                part * kernel.sum(axis=1, keepdims=True) - kernel @ support)
        return out
