"""Isolation Forest: anomalies are isolated by fewer random splits."""
from sklearn.ensemble import IsolationForest

from models.base import BaseDetector


class IsolationForestDetector(BaseDetector):
    name = "Isolation Forest"

    def __init__(self, n_estimators=100, random_state=42):
        self.model = IsolationForest(n_estimators=n_estimators,
                                     random_state=random_state, n_jobs=-1)

    def fit(self, X_train):
        self.model.fit(X_train)

    def score_samples(self, X):
        # decision_function is high for normal files, so flip the sign.
        return -self.model.decision_function(X)
