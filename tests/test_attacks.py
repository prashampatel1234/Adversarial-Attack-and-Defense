import inspect

import numpy as np
import pytest

import config
import experiments
from attacks import ATTACKS, baselines
from attacks.constraints import PEConstraints
from attacks.malgan import MalGANAttack
from attacks.surrogate import SurrogateDetector

BOUNDED = ("FGSM", "PGD", "MalGAN")


def raw_rules_hold(raw, tol=1e-6):
    """Independent check of the rules, not using PEConstraints.violations."""
    entropy = raw[:, 9:14]
    return ((raw >= -tol).all() and (entropy <= 8 + tol).all()
            and (raw[:, 10] >= raw[:, 9] - tol).all()
            and (raw[:, 12] <= raw[:, 11] + tol).all()
            and (raw[:, 11] <= raw[:, 13] + tol).all())


def test_clean_targets_are_valid(data):
    assert raw_rules_hold(data.scaler.inverse_transform(data.X_target), tol=1e-9)


@pytest.mark.parametrize("name", ATTACKS)
def test_attacked_samples_are_valid(data, attacked, name):
    assert np.isfinite(attacked[name]).all()
    assert raw_rules_hold(data.scaler.inverse_transform(attacked[name]))


@pytest.mark.parametrize("name", ATTACKS)
def test_immutable_columns_never_change(data, attacked, name):
    assert np.array_equal(attacked[name][:, [0, 6, 8]], data.X_target[:, [0, 6, 8]])


@pytest.mark.parametrize("name", BOUNDED)
def test_epsilon_is_respected(data, attacked, name):
    # No sample exceeds epsilon, so there are no exceptions to report.
    assert np.abs(attacked[name] - data.X_target).max() <= config.EPSILON + 1e-9


@pytest.mark.parametrize("epsilon", [None, 0.05, 1.0])
def test_projection_of_extreme_points(data, constraints, epsilon):
    X = data.X_target
    wild = X + np.random.default_rng(0).normal(0, 50, X.shape)
    out = constraints.project(wild, X, epsilon)
    assert raw_rules_hold(data.scaler.inverse_transform(out))
    if epsilon is not None:
        assert np.abs(out - X).max() <= epsilon + 1e-9


def test_projection_leaves_valid_samples_unchanged(data, constraints):
    assert np.array_equal(constraints.project(data.X_target, data.X_target), data.X_target)


def test_rounding_gives_valid_integers_within_epsilon(data, attacked):
    rounding = PEConstraints(data.scaler, round_integers=True)
    out = rounding.project(attacked["PGD"], data.X_target, config.EPSILON)
    raw = data.scaler.inverse_transform(out)
    cols = list(config.INTEGER_COLS)
    assert np.allclose(raw[:, cols], np.round(raw[:, cols]), atol=1e-5)
    assert raw_rules_hold(raw)
    assert np.abs(out - data.X_target).max() <= config.EPSILON + 1e-9


def test_scaled_space_flag_is_gone():
    assert "is_scaled_space" not in inspect.getsource(PEConstraints)


@pytest.mark.parametrize("name", BOUNDED)
def test_same_seed_same_output(data, constraints, attacked, name):
    surrogate = experiments.train_surrogate(data)
    again = experiments.generate(name, data, constraints, surrogate)
    assert np.array_equal(again, attacked[name])


def test_same_input_same_output_cw(data, constraints, surrogate):
    from attacks.cw_attack import CarliniWagnerAttack
    runs = [CarliniWagnerAttack(surrogate, constraints, search_steps=3, max_iter=50)
            .perturb(data.X_target[:100]) for _ in range(2)]
    assert np.array_equal(*runs)


def test_different_seed_changes_random_attacks(data, constraints, surrogate, attacked):
    other = experiments.generate("PGD", data, constraints, surrogate, seed=43)
    assert not np.array_equal(other, attacked["PGD"])


def test_attacks_are_trained_without_test_data(data, constraints, monkeypatch):
    """Record what reaches each fit() and check it is exactly validation data."""
    seen = {}
    monkeypatch.setattr(SurrogateDetector, "fit",
                        lambda self, X, y: seen.update(surrogate=X) or self)
    monkeypatch.setattr(MalGANAttack, "fit",
                        lambda self, X: seen.update(malgan=X) or self)
    monkeypatch.setattr(MalGANAttack, "perturb", lambda self, X: X)
    surrogate = experiments.train_surrogate(data)
    experiments.generate("MalGAN", data, constraints, surrogate)
    assert np.array_equal(seen["surrogate"], data.X_val)
    assert np.array_equal(seen["malgan"], data.X_val[data.y_val == 1])


def test_surrogate_gradient_matches_finite_differences(data, surrogate):
    X = data.X_target[:300]
    exact, numeric = surrogate.probability_gradient(X), surrogate.finite_difference_gradient(X)
    # A few samples sit on a ReLU kink, where finite differences are wrong.
    assert np.isclose(exact, numeric, rtol=1e-3, atol=1e-6).mean() > 0.99


def test_attacks_work_on_the_surrogate(data, surrogate, attacked):
    caught = surrogate.predict(data.X_target) == 1
    asr = {n: np.mean(surrogate.predict(x)[caught] == 0) for n, x in attacked.items()}
    assert asr["CW"] >= 0.90
    assert asr["MalGAN"] >= 0.8 * asr["FGSM"]


def test_noise_controls_are_valid(data, constraints, attacked):
    X = data.X_target
    for noise in (baselines.uniform_noise(X, constraints, 0.15, 1),
                  baselines.sign_noise(X, constraints, 0.15, 1),
                  baselines.matched_l2_noise(X, attacked["CW"], constraints, 1)):
        assert raw_rules_hold(data.scaler.inverse_transform(noise))
        assert np.array_equal(noise[:, [0, 6, 8]], X[:, [0, 6, 8]])


def test_one_large_change_evades_one_class_svm(data, constraints):
    """The 0% ASR of the One-Class SVM holds only for small changes."""
    from models import build_detectors
    detector = build_detectors()["One-Class SVM"]
    detector.fit(data.X_train)
    detector.calibrate_threshold(data.X_val, data.y_val)
    context = experiments.Context(data, {"One-Class SVM": detector}, None, constraints,
                                  preds={"One-Class SVM": detector.predict(data.X_target)})
    table = experiments.reset_features(context).set_index("Feature")
    assert len(table) == 13                        # all together, then 12 one by one
    assert table.loc["Characteristics", "ASR"] == pytest.approx(90.21, abs=0.01)
    assert table.loc["CheckSum", "ASR"] < 0.1


def test_query_attack_is_valid_and_lowers_the_score(data, constraints):
    from attacks.query_attack import ScoreQueryAttack
    from models import build_detectors
    detector = build_detectors()["HBOS"]
    detector.fit(data.X_train)
    X = data.X_target[:300]
    runs = [ScoreQueryAttack(detector, constraints, max_queries=30).perturb(X) for _ in range(2)]
    assert np.array_equal(*runs)
    assert raw_rules_hold(data.scaler.inverse_transform(runs[0]))
    assert np.array_equal(runs[0][:, [0, 6, 8]], X[:, [0, 6, 8]])
    assert np.abs(runs[0] - X).max() <= config.EPSILON + 1e-9
    assert (detector.score_samples(runs[0]) <= detector.score_samples(X)).all()
