"""Random perturbations used as controls. They ignore every model."""
import numpy as np


def uniform_noise(X, constraints, epsilon, seed):
    """Each feature moves by a uniform amount in [-epsilon, epsilon]."""
    noise = np.random.default_rng(seed).uniform(-epsilon, epsilon, X.shape)
    return constraints.project(X + noise, X, epsilon)


def sign_noise(X, constraints, epsilon, seed):
    """Each feature moves by exactly +epsilon or -epsilon, like FGSM."""
    signs = np.random.default_rng(seed).choice([-1.0, 1.0], X.shape)
    return constraints.project(X + epsilon * signs, X, epsilon)


def matched_l2_noise(X, X_adv, constraints, seed):
    """Random direction with the same L2 size per sample as X_adv.

    Projection onto the constraints can make the final size slightly smaller.
    """
    noise = np.random.default_rng(seed).standard_normal(X.shape)
    noise[:, np.all(X_adv == X, axis=0)] = 0.0      # features the attack never moves
    noise /= np.linalg.norm(noise, axis=1, keepdims=True)
    size = np.linalg.norm(X_adv - X, axis=1, keepdims=True)
    return constraints.project(X + size * noise, X)
