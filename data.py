"""Loads, cleans, splits and scales the dataset. The CSV files are only read."""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import RobustScaler

import config


@dataclass
class Dataset:
    scaler: RobustScaler
    X_train: np.ndarray            # benign only, scaled
    X_val: np.ndarray
    y_val: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    val_ids: np.ndarray            # row numbers in the held-out pool
    test_ids: np.ndarray
    counts: dict

    @property
    def X_val_malware(self):
        return self.X_val[self.y_val == 1]

    @property
    def X_target(self):
        """The first 2,500 malware rows of the test set, which are attacked."""
        return self.X_test[self.y_test == 1][:config.N_TARGETS]

    @property
    def target_in_validation(self):
        """Targets whose exact feature vector also occurs in validation malware."""
        seen = set(map(tuple, self.X_val_malware))
        return np.array([tuple(row) in seen for row in self.X_target])

    @property
    def target_unique(self):
        """First copy of each target, leaving out those also seen in validation."""
        first = np.zeros(len(self.X_target), dtype=bool)
        first[np.unique(self.X_target, axis=0, return_index=True)[1]] = True
        return first & ~self.target_in_validation


def _read(path):
    frame = pd.read_csv(path).drop(columns=["Unnamed: 0"], errors="ignore")
    if list(frame.columns) != config.FEATURES:
        raise ValueError(f"Unexpected columns in {path}")
    return frame.values


def check_counts(counts):
    wrong = {k: (counts.get(k), v) for k, v in config.EXPECTED_COUNTS.items()
             if counts.get(k) != v}
    if wrong:
        raise ValueError(f"Dataset counts differ (found, expected): {wrong}")


def load_dataset():
    benign, malware = _read(config.BENIGN_CSV), _read(config.MALWARE_CSV)

    # Patterns found in both classes are ambiguous, so drop them from benign.
    shared = set(map(tuple, benign)) & set(map(tuple, malware))
    clean = np.array([row for row in benign if tuple(row) not in shared])

    split = dict(test_size=config.TEST_SIZE, random_state=config.SEED)
    train, held_benign = train_test_split(clean, **split)
    # The other 80% of malware is unused: detectors train on benign files only.
    _, held_malware = train_test_split(malware, **split)
    X_held = np.vstack((held_benign, held_malware))
    y_held = np.concatenate((np.zeros(len(held_benign)), np.ones(len(held_malware))))

    scaler = RobustScaler().fit(train)
    X_val, X_test, y_val, y_test, val_ids, test_ids = train_test_split(
        scaler.transform(X_held), y_held, np.arange(len(X_held)),
        test_size=config.FINAL_TEST_SIZE, random_state=config.SEED)

    counts = {
        "benign_raw": len(benign), "malware_raw": len(malware),
        "shared_patterns": len(shared), "benign_removed": len(benign) - len(clean),
        "benign_clean": len(clean), "train": len(train), "validation": len(X_val),
        "test": len(X_test), "test_malware": int(y_test.sum()),
        "targets": min(config.N_TARGETS, int(y_test.sum())),
    }
    check_counts(counts)
    return Dataset(scaler, scaler.transform(train), X_val, y_val, X_test, y_test,
                   val_ids, test_ids, counts)
