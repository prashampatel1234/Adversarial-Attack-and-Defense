"""Projected Gradient Descent: repeated signed steps from one random start."""
import numpy as np

import config


class PGDAttack:
    def __init__(self, target, constraints, epsilon=config.EPSILON, alpha=None,
                 num_steps=config.PGD_STEPS, random_state=config.SEED):
        self.target = target           # any object with score_gradient()
        self.constraints = constraints
        self.epsilon = epsilon
        self.alpha = config.PGD_ALPHA_RATIO * epsilon if alpha is None else alpha
        self.num_steps = num_steps
        self.random_state = random_state

    def perturb(self, X):
        rng = np.random.default_rng(self.random_state)
        noise = rng.uniform(-self.epsilon, self.epsilon, X.shape)
        X_adv = self.constraints.project(X + noise, X, self.epsilon)
        for _ in range(self.num_steps):
            step = self.alpha * np.sign(self.target.score_gradient(X_adv))
            X_adv = self.constraints.project(X_adv - step, X, self.epsilon)
        return X_adv
