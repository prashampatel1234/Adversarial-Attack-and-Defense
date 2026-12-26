import numpy as np
import pytest

import config
import experiments
from data import check_counts
from models import DETECTORS


@pytest.fixture(scope="module")
def detectors(data):
    return experiments.train_detectors(data)


def test_dataset_counts(data):
    assert data.counts == config.EXPECTED_COUNTS
    assert data.X_target.shape == (2500, 15)


def test_wrong_counts_stop_the_run(data):
    with pytest.raises(ValueError):
        check_counts({**data.counts, "train": 1})


def test_splits_do_not_share_rows(data):
    assert not set(data.val_ids) & set(data.test_ids)


def test_unique_targets(data):
    kept = list(map(tuple, data.X_target[data.target_unique]))
    assert len(kept) == len(set(kept)) == 1646
    assert not set(kept) & set(map(tuple, data.X_val_malware))


def test_scaler_uses_training_data_only(data):
    # RobustScaler gives its own fitting data a median of exactly 0.
    assert np.allclose(np.median(data.X_train, axis=0), 0)


def test_clean_metrics(data, detectors):
    experiments.check_clean_results(experiments.clean_results(data, detectors))


def test_label_all_malware_f1(data):
    assert experiments.label_all_malware(data).F1_Score[0] == pytest.approx(0.786, abs=5e-4)


def test_save_and_load_keep_predictions(data, detectors, tmp_path):
    X = data.X_test[:300]
    for name, detector in detectors.items():
        detector.save(tmp_path / "model.joblib")
        loaded = DETECTORS[name].load(tmp_path / "model.joblib")
        assert np.array_equal(loaded.predict(X), detector.predict(X)), name


@pytest.mark.parametrize("name", experiments.GRADIENT_MODELS)
def test_direct_gradients_match_finite_differences(data, detectors, name):
    detector = detectors[name]
    X = data.X_target[np.abs(data.X_target).max(axis=1) < 10][:100]
    exact = detector.score_gradient(X)
    step, numeric = 1e-5, np.zeros_like(X)
    for j in range(X.shape[1]):
        shift = np.zeros(X.shape[1])
        shift[j] = step
        numeric[:, j] = (detector.score_samples(X + shift)
                         - detector.score_samples(X - shift)) / (2 * step)
    # A few samples sit on a ReLU kink, where finite differences are wrong.
    close = np.isclose(exact, numeric, rtol=1e-3, atol=1e-6)
    assert close.mean() > 0.99
