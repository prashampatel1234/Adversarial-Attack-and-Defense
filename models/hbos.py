"""Histogram-Based Outlier Score: sums -log density over per-feature histograms."""
import numpy as np

from models.base import BaseDetector


class HBOSDetector(BaseDetector):
    name = "HBOS"

    def __init__(self, n_bins=20, alpha=0.1):
        self.n_bins = n_bins
        self.alpha = alpha         # added to every bin count so no bin is empty

    def fit(self, X_train):
        self.bin_edges_, self.hist_densities_ = [], []
        for column in X_train.T:
            counts, edges = np.histogram(column, bins=self.n_bins)
            density = (counts + self.alpha) / (len(column) + self.alpha * self.n_bins)
            self.bin_edges_.append(edges)
            self.hist_densities_.append(density / density.max())

    def score_samples(self, X):
        scores = np.zeros(len(X))
        for column, edges, density in zip(X.T, self.bin_edges_, self.hist_densities_):
            # Values outside the training range use the first or last bin.
            bins = np.clip(np.digitize(column, edges) - 1, 0, self.n_bins - 1)
            scores += -np.log(density[bins] + 1e-7)
        return scores
