"""The seven detectors, in the order used by the tables."""
import config
from models.autoencoder import AutoencoderDetector
from models.deep_svdd import DeepSVDDDetector
from models.fuzzy_logic import FuzzyLogicDetector
from models.hbos import HBOSDetector
from models.isolation_forest import IsolationForestDetector
from models.lof import LOFDetector
from models.one_class_svm import OneClassSVMDetector

DETECTORS = {cls.name: cls for cls in (
    IsolationForestDetector, OneClassSVMDetector, LOFDetector, HBOSDetector,
    FuzzyLogicDetector, AutoencoderDetector, DeepSVDDDetector)}


def build_detectors():
    """Create all detectors, untrained, with the settings from config.py."""
    return {name: cls(**config.DETECTOR_PARAMS[name]) for name, cls in DETECTORS.items()}
