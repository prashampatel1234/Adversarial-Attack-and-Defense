"""Local Outlier Factor: compares a file's local density with its neighbours'.

Scores near 1 are normal and larger scores are more isolated.
"""
from sklearn.neighbors import LocalOutlierFactor

from models.base import BaseDetector, subsample


class LOFDetector(BaseDetector):
    name = "LOF"

    def __init__(self, n_neighbors=20, max_train_samples=10_000, random_state=42):
        self.max_train_samples = max_train_samples
        self.random_state = random_state
        # novelty=True allows scoring files that were not in the training data.
        self.model = LocalOutlierFactor(n_neighbors=n_neighbors, novelty=True, n_jobs=-1)

    def fit(self, X_train):
        self.model.fit(subsample(X_train, self.max_train_samples, self.random_state))

    def score_samples(self, X):
        return -self.model.score_samples(X)
