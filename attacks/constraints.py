"""Projects attacked samples onto valid PE feature values.

All rules are checked on raw feature values. Attacks work in RobustScaler space,
so samples are converted to raw values, projected, and scaled back.

Rules: columns 0, 6 and 8 never change; every feature is >= 0; columns 9-13 are
entropies in [0, 8]; SectionsMax >= SectionsMean; ResourcesMin <= ResourcesMean
<= ResourcesMax. An optional epsilon limits the change of each scaled feature.
"""
import numpy as np

import config


class PEConstraints:
    def __init__(self, scaler, round_integers=False):
        self.center = scaler.center_
        self.scale = scaler.scale_
        self.round_integers = round_integers

    def to_raw(self, X_scaled):
        return X_scaled * self.scale + self.center

    def project(self, X_adv, X_orig, epsilon=None):
        """Return the valid version of X_adv, in scaled units.

        X_orig must itself be valid. It then satisfies the epsilon limit and every
        rule, so a point meeting all of them together always exists.
        """
        orig = self.to_raw(X_orig)
        low = np.zeros_like(orig)
        high = np.full_like(orig, np.inf)
        entropy = list(config.ENTROPY_COLS)
        high[:, entropy] = config.ENTROPY_MAX
        if epsilon is not None:
            low = np.maximum(low, orig - epsilon * self.scale)
            high = np.minimum(high, orig + epsilon * self.scale)
        raw = np.clip(self.to_raw(X_adv), low, high)

        # Each step stays inside [low, high] because the original is ordered.
        sec_mean, sec_max, res_mean, res_min, res_max = config.ENTROPY_COLS
        raw[:, sec_max] = np.minimum(np.maximum(raw[:, sec_max], raw[:, sec_mean]),
                                     high[:, sec_max])
        raw[:, sec_mean] = np.minimum(raw[:, sec_mean], raw[:, sec_max])
        raw[:, res_mean] = np.maximum(raw[:, res_mean], low[:, res_min])
        raw[:, res_max] = np.minimum(np.maximum(raw[:, res_max], raw[:, res_mean]),
                                     high[:, res_max])
        raw[:, res_mean] = np.minimum(raw[:, res_mean], raw[:, res_max])
        raw[:, res_min] = np.minimum(raw[:, res_min], raw[:, res_mean])

        if self.round_integers:
            # Nearest integer inside the limits. The original integer always fits.
            cols = list(config.INTEGER_COLS)
            raw[:, cols] = np.clip(np.round(raw[:, cols]),
                                   np.ceil(low[:, cols] - 1e-6),
                                   np.floor(high[:, cols] + 1e-6))

        # Converting to raw and back drifts by about 1e-12, so keep the exact
        # original wherever nothing really changed.
        scaled = (raw - self.center) / self.scale
        scaled = np.where(np.abs(scaled - X_orig) < 1e-11, X_orig, scaled)
        frozen = list(config.IMMUTABLE_COLS)
        scaled[:, frozen] = X_orig[:, frozen]
        return scaled

    def violations(self, X_scaled, X_orig, tolerance=1e-6):
        """Return a dict of boolean arrays, one per rule, plus 'any'."""
        raw = self.to_raw(X_scaled)
        entropy = raw[:, list(config.ENTROPY_COLS)]
        sec_mean, sec_max, res_mean, res_min, res_max = entropy.T
        frozen = list(config.IMMUTABLE_COLS)
        checks = {
            "immutable": (X_scaled[:, frozen] != X_orig[:, frozen]).any(axis=1),
            "negative": (raw < -tolerance).any(axis=1),
            "entropy_range": ((entropy < -tolerance)
                              | (entropy > config.ENTROPY_MAX + tolerance)).any(axis=1),
            "section_order": sec_max < sec_mean - tolerance,
            "resource_order": (res_min > res_mean + tolerance)
                              | (res_mean > res_max + tolerance),
        }
        checks["any"] = np.any(list(checks.values()), axis=0)
        return checks
