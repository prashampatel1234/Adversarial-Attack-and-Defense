"""Simplified attacks from the first version, for comparison only.

These are not C&W or MalGAN. The first is one normalised gradient step; the second
is a random-size step along the gradient sign (its generator was trained but never
used, so it is left out). Neither may be reported under the original attack names.
"""
import numpy as np


def simplified_cw(X, surrogate, constraints, step=0.35):
    gradient = surrogate.probability_gradient(X)
    norm = np.linalg.norm(gradient, axis=1, keepdims=True) + 1e-6
    return constraints.project(X - step * gradient / norm, X)


def simplified_malgan(X, surrogate, constraints, seed):
    shift = np.random.default_rng(seed).uniform(0.01, 0.12, X.shape)
    return constraints.project(X - shift * np.sign(surrogate.probability_gradient(X)), X)


def old_projection_only(X):
    """The old, incorrect entropy ordering applied to unattacked scaled values.

    Shows how much of the old results came from the constraint bug alone.
    """
    X = X.copy()
    X[:, 10] = np.maximum(X[:, 10], X[:, 9])
    X[:, 12] = np.minimum(X[:, 12], X[:, 11])
    X[:, 13] = np.maximum(X[:, 13], X[:, 11])
    return X
