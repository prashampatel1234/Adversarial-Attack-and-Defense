import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments
from attacks import ATTACKS
from attacks.constraints import PEConstraints
from data import load_dataset


@pytest.fixture(scope="session")
def data():
    return load_dataset()


@pytest.fixture(scope="session")
def constraints(data):
    return PEConstraints(data.scaler)


@pytest.fixture(scope="session")
def surrogate(data):
    return experiments.train_surrogate(data)


@pytest.fixture(scope="session")
def attacked(data, constraints, surrogate):
    """All four main attacks on the 2,500 targets."""
    return {n: experiments.generate(n, data, constraints, surrogate) for n in ATTACKS}
