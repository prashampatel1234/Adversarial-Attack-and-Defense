"""Carlini & Wagner L2 attack against the surrogate.

Minimises ||d||^2 + c * max(logit(x + d) + kappa, 0) with Adam and searches for
the best c separately for each sample. Differences from the original attack:
samples are projected onto the PE constraints after every step instead of using a
tanh change of variables, and the surrogate has one logit instead of two. The step
size grows with the size of each feature value (as the tanh variable does with the
feature range), because values such as CheckSum can lie thousands of units away.
"""
import numpy as np


class CarliniWagnerAttack:
    def __init__(self, surrogate, constraints, kappa=0.0, initial_c=0.01,
                 search_steps=9, max_iter=300, lr=0.05):
        self.surrogate = surrogate
        self.constraints = constraints
        self.kappa = kappa
        self.initial_c = initial_c
        self.search_steps = search_steps
        self.max_iter = max_iter
        self.lr = lr

    def perturb(self, X):
        """Return the closest evading sample found.

        Samples with no evading version are returned unchanged. success_ records
        which samples evaded the surrogate.
        """
        n = len(X)
        c = np.full(n, self.initial_c)
        c_low, c_high = np.zeros(n), np.full(n, np.inf)
        best_l2, best = np.full(n, np.inf), X.copy()

        for _ in range(self.search_steps):
            evaded = self._optimise(X, c, best_l2, best)
            c_high = np.where(evaded, np.minimum(c_high, c), c_high)
            c_low = np.where(evaded, c_low, np.maximum(c_low, c))
            # Raise c tenfold until it works, then bisect.
            c = np.where(np.isfinite(c_high), (c_low + c_high) / 2, c * 10)

        self.success_ = np.isfinite(best_l2)
        return best

    def _optimise(self, X, c, best_l2, best):
        """Run Adam for fixed c. Updates best_l2 and best in place."""
        X_adv = X.copy()
        m, v = np.zeros_like(X), np.zeros_like(X)
        evaded = np.zeros(len(X), dtype=bool)
        step_size = self.lr * np.maximum(1.0, np.abs(X))
        for t in range(self.max_iter + 1):
            logit = self.surrogate.logit(X_adv)
            delta = X_adv - X
            l2 = np.sum(delta ** 2, axis=1)
            success = logit <= -self.kappa
            evaded |= success
            better = success & (l2 < best_l2)
            best_l2[better], best[better] = l2[better], X_adv[better]
            if t == self.max_iter:
                break

            active = (logit + self.kappa > 0)[:, None]
            grad = 2 * delta + c[:, None] * active * self.surrogate.score_gradient(X_adv)
            m = 0.9 * m + 0.1 * grad
            v = 0.999 * v + 0.001 * grad ** 2
            step = (m / (1 - 0.9 ** (t + 1))) / (np.sqrt(v / (1 - 0.999 ** (t + 1))) + 1e-8)
            X_adv = self.constraints.project(X_adv - step_size * step, X)
        return evaded
