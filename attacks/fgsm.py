"""Fast Gradient Sign Method: one step of size epsilon."""
import numpy as np

import config


class FGSMAttack:
    def __init__(self, target, constraints, epsilon=config.EPSILON):
        self.target = target           # any object with score_gradient()
        self.constraints = constraints
        self.epsilon = epsilon

    def perturb(self, X):
        X_adv = X - self.epsilon * np.sign(self.target.score_gradient(X))
        return self.constraints.project(X_adv, X, self.epsilon)
