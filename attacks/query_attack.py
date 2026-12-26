"""Direct attack that only needs the detector's anomaly score.

Isolation Forest, LOF and HBOS have no useful gradient, so this attack uses trial
and error. Each round changes a random 20% of the features, asks the detector for
its score, and keeps the change only if the score went down (looks more benign).
It is a plain random search, so stronger query attacks may evade more often.
"""
import numpy as np

import config


class ScoreQueryAttack:
    def __init__(self, target, constraints, epsilon=config.EPSILON, max_queries=200,
                 change_rate=0.2, random_state=config.SEED):
        self.target = target           # any object with score_samples()
        self.constraints = constraints
        self.epsilon = epsilon
        self.max_queries = max_queries
        self.change_rate = change_rate
        self.random_state = random_state

    def perturb(self, X):
        """Return the lowest-scoring version found within max_queries per sample."""
        rng = np.random.default_rng(self.random_state)
        best, best_score = X.copy(), self.target.score_samples(X)      # query 1
        for query in range(1, self.max_queries):
            # Odd rounds jump to the epsilon limits, even rounds try values between.
            if query % 2:
                move = rng.choice([-1.0, 1.0], X.shape)
            else:
                move = rng.uniform(-1.0, 1.0, X.shape)
            # The first proposal moves every feature.
            mask = rng.random(X.shape) < (1.0 if query == 1 else self.change_rate)
            trial = np.where(mask, X + self.epsilon * move, best)
            trial = self.constraints.project(trial, X, self.epsilon)
            score = self.target.score_samples(trial)
            better = score < best_score
            best[better], best_score[better] = trial[better], score[better]
        return best


def best_of_random(target, X, constraints, epsilon, tries, seed):
    """Control: the lowest-scoring of many independent random-sign samples."""
    rng = np.random.default_rng(seed)
    best, best_score = X.copy(), target.score_samples(X)
    for _ in range(tries - 1):
        trial = constraints.project(X + epsilon * rng.choice([-1.0, 1.0], X.shape), X, epsilon)
        score = target.score_samples(trial)
        better = score < best_score
        best[better], best_score[better] = trial[better], score[better]
    return best
