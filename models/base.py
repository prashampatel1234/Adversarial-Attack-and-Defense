"""Shared threshold, prediction, evaluation and checkpoint code."""
from abc import ABC, abstractmethod

import joblib
import numpy as np
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)


class BaseDetector(ABC):
    """Anomaly detector trained on benign files. A higher score is more suspicious."""

    name = "Detector"
    threshold = None

    @abstractmethod
    def fit(self, X_train):
        """Train on benign samples only."""

    @abstractmethod
    def score_samples(self, X):
        """Return one anomaly score per sample."""

    def calibrate_threshold(self, X_val, y_val):
        """Pick the cutoff with the best F1 on labelled validation data.

        Candidates are 100 evenly spaced percentiles (1 to 99) of the scores.
        """
        scores = self.score_samples(X_val)
        best_f1 = -1.0
        for threshold in np.percentile(scores, np.linspace(1, 99, 100)):
            f1 = f1_score(y_val, (scores >= threshold).astype(int), zero_division=0)
            if f1 > best_f1:
                best_f1, self.threshold = f1, threshold
        return self.threshold

    def predict(self, X):
        """Return 0 for benign and 1 for malware."""
        if self.threshold is None:
            raise ValueError("Threshold not set. Run calibrate_threshold() first.")
        return (self.score_samples(X) >= self.threshold).astype(int)

    def evaluate(self, X, y):
        scores = self.score_samples(X)
        preds = (scores >= self.threshold).astype(int)
        return {
            "Accuracy": accuracy_score(y, preds),
            "Precision": precision_score(y, preds, zero_division=0),
            "Recall": recall_score(y, preds, zero_division=0),
            "F1_Score": f1_score(y, preds, zero_division=0),
            "AUC_ROC": roc_auc_score(y, scores),
            "Confusion_Matrix": confusion_matrix(y, preds),
        }

    def save(self, path):
        joblib.dump(self.__dict__, path)

    @classmethod
    def load(cls, path):
        detector = cls.__new__(cls)
        detector.__dict__.update(joblib.load(path))
        return detector


def subsample(X, size, seed):
    """Random subset without replacement, used by the slower detectors."""
    if len(X) <= size:
        return X
    return X[np.random.RandomState(seed).choice(len(X), size=size, replace=False)]
