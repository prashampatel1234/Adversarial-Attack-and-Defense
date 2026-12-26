"""All experiment settings in one place."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BENIGN_CSV = ROOT / "legitimate_features.csv"
MALWARE_CSV = ROOT / "non_legitimate_features.csv"
RESULTS_DIR = ROOT / "results"
EXTRA_DIR = RESULTS_DIR / "extra"
PLOTS_DIR = RESULTS_DIR / "plots"
ATTACKS_DIR = ROOT / "saved_attacks"
MODELS_DIR = ROOT / "saved_models"

SEED = 42                          # main matrix, splits and detectors
SEEDS = (42, 43, 44, 45, 46)       # repeat runs of the surrogate and random attacks
N_JOBS = 4                         # worker processes for the repeat runs

# --- Data -------------------------------------------------------------------
FEATURES = [
    "SizeOfOptionalHeader", "Characteristics", "ImageBase",
    "MajorOperatingSystemVersion", "MajorSubsystemVersion", "CheckSum",
    "Subsystem", "DllCharacteristics", "SectionsNb", "SectionsMeanEntropy",
    "SectionsMaxEntropy", "ResourcesMeanEntropy", "ResourcesMinEntropy",
    "ResourcesMaxEntropy", "VersionInformationSize",
]
TEST_SIZE = 0.2                    # share of each class held out of training
FINAL_TEST_SIZE = 0.5              # held-out rows split into validation / test
N_TARGETS = 2500                   # first malware rows of the test set

EXPECTED_COUNTS = {
    "benign_raw": 75_503,
    "malware_raw": 140_849,
    "shared_patterns": 85,
    "benign_removed": 116,
    "benign_clean": 75_387,
    "train": 60_309,
    "validation": 21_624,
    "test": 21_624,
    "test_malware": 14_005,
    "targets": 2_500,
}

# --- PE constraints (raw feature values) --------------------------------------
IMMUTABLE_COLS = (0, 6, 8)
ENTROPY_COLS = (9, 10, 11, 12, 13)
ENTROPY_MAX = 8.0
# Integer features rounded by the optional rounding step.
INTEGER_COLS = (1, 3, 4, 5, 7, 14)

# --- Detectors ----------------------------------------------------------------
DETECTOR_PARAMS = {
    "Isolation Forest": dict(n_estimators=100, random_state=SEED),
    "One-Class SVM": dict(kernel="rbf", nu=0.05, gamma="scale",
                          max_train_samples=10_000, random_state=SEED),
    "LOF": dict(n_neighbors=20, max_train_samples=10_000, random_state=SEED),
    "HBOS": dict(n_bins=20, alpha=0.1),
    "Fuzzy Logic": dict(),
    "Autoencoder": dict(hidden_layer_sizes=(32, 8, 32), max_iter=30, random_state=SEED),
    "Deep SVDD": dict(rep_dim=8, hidden_dim=32, max_iter=30, random_state=SEED),
}

# Accuracy, Recall, Precision, F1, AUC. A run stops if any of them changes.
EXPECTED_CLEAN = {
    "One-Class SVM": (0.8891, 0.9589, 0.8805, 0.9180, 0.8636),
    "Fuzzy Logic": (0.8578, 0.9404, 0.8545, 0.8954, 0.8905),
    "HBOS": (0.8458, 0.9251, 0.8500, 0.8860, 0.9166),
    "Autoencoder": (0.8171, 0.9708, 0.7931, 0.8730, 0.6916),
    "Isolation Forest": (0.8006, 0.9274, 0.7976, 0.8576, 0.8186),
    "LOF": (0.7184, 0.9916, 0.6993, 0.8202, 0.7563),
    "Deep SVDD": (0.6950, 0.9572, 0.6910, 0.8026, 0.6880),
}

# --- Attacks (all distances are in RobustScaler units) --------------------------
SURROGATE_PARAMS = dict(hidden_layer_sizes=(32, 16), activation="relu", max_iter=40)
EPSILON = 0.15
EPSILON_SWEEP = (0.05, 0.15, 0.3, 0.5, 1.0)
PGD_STEPS = 10
PGD_ALPHA_RATIO = 0.2              # alpha = 0.2 * epsilon, i.e. 0.03 at epsilon 0.15
CW_PARAMS = dict(kappa=0.0, initial_c=0.01, search_steps=9, max_iter=300, lr=0.05)
MALGAN_PARAMS = dict(noise_dim=10, hidden_dim=64, epochs=30, batch_size=256, lr=1e-3)
EPSILON_TOLERANCE = 1e-9

# --- Direct attacks -------------------------------------------------------------
QUERY_PARAMS = dict(max_queries=200, change_rate=0.2)    # score queries per sample
# One-Class SVM settings compared in the gamma test. The main results use "scale".
GAMMA_GRID = ("scale", 1e-5, 1e-4, 1e-3, 1e-2, 1 / 15)
