"""Runs the main 7 x 4 matrix and the extra experiments. ASR is in percent.

ASR counts only targets the detector caught before the attack: the share of those
that are labelled benign afterwards.
"""
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import binomtest
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

import config
from attacks import ATTACKS, build_attack
from attacks import baselines, legacy
from attacks.constraints import PEConstraints
from attacks.surrogate import SurrogateDetector
from data import load_dataset
from models import build_detectors

SURROGATE = "Surrogate"
UNIFORM, SIGN, MATCHED = "Uniform noise", "Sign noise", "L2-matched noise (C&W)"
ATTACK_FILES = {"FGSM": "fgsm", "PGD": "pgd", "MalGAN": "malgan", "CW": "cw_attack"}


@dataclass
class Context:
    data: object
    detectors: dict
    surrogate: SurrogateDetector
    constraints: PEConstraints
    adv: dict = field(default_factory=dict)        # main attacks, seed 42
    preds: dict = field(default_factory=dict)      # clean predictions on targets

    @property
    def models(self):
        """Detectors plus the surrogate, which is reported only in extra tables."""
        return {**self.detectors, SURROGATE: self.surrogate}


# --- Setup --------------------------------------------------------------------
def train_detectors(data):
    detectors = build_detectors()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)    # fixed epoch budget
        for detector in detectors.values():
            detector.fit(data.X_train)
            detector.calibrate_threshold(data.X_val, data.y_val)
    return detectors


def train_surrogate(data, seed=config.SEED):
    with warnings.catch_warnings(), threadpool_limits(1):
        warnings.simplefilter("ignore", ConvergenceWarning)
        return SurrogateDetector(seed).fit(data.X_val, data.y_val)


def clean_results(data, detectors):
    rows = []
    for name, detector in detectors.items():
        metrics = detector.evaluate(data.X_test, data.y_test)
        (tn, fp), (fn, tp) = metrics.pop("Confusion_Matrix")
        rows.append({"Model": name, "Threshold": detector.threshold, **metrics,
                     "TN": tn, "FP": fp, "FN": fn, "TP": tp})
    return pd.DataFrame(rows).sort_values("F1_Score", ascending=False, ignore_index=True)


def check_clean_results(table):
    """Stop if any clean metric differs from the published value at 4 decimals."""
    columns = ["Accuracy", "Recall", "Precision", "F1_Score", "AUC_ROC"]
    for name, expected in config.EXPECTED_CLEAN.items():
        found = table.set_index("Model").loc[name, columns].to_numpy(dtype=float)
        if not np.array_equal(np.round(found, 4), expected):
            raise ValueError(f"{name} clean results differ: {found} vs {expected}")


def build_context():
    data = load_dataset()
    context = Context(data, train_detectors(data), train_surrogate(data),
                      PEConstraints(data.scaler))
    check_clean_results(clean_results(data, context.detectors))
    context.preds = {n: m.predict(data.X_target) for n, m in context.models.items()}
    return context


# --- Measurement ----------------------------------------------------------------
def score(context, X_adv, models=None, subset=None):
    """ASR and recall of each model on one set of attacked samples."""
    keep = np.ones(len(X_adv), dtype=bool) if subset is None else subset
    rows = []
    for name, model in (models or context.models).items():
        after = model.predict(X_adv)[keep]
        caught = context.preds[name][keep] == 1
        evaded = int(np.sum(after[caught] == 0))
        rows.append({"Model": name, "Adv_Recall": 100 * np.mean(after == 1),
                     "ASR": 100 * evaded / caught.sum(),
                     "Evaded": evaded, "Detected_Before": int(caught.sum())})
    return pd.DataFrame(rows)


def score_many(context, named_sets, key="Attack", **kwargs):
    frames = []
    for label, X_adv in named_sets.items():
        frame = score(context, X_adv, **kwargs)
        frame.insert(1, key, label)
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def generate(name, data, constraints, surrogate, epsilon=config.EPSILON, seed=config.SEED):
    with threadpool_limits(1):
        attack = build_attack(name, surrogate, constraints, data.X_val_malware, epsilon, seed)
        return attack.perturb(data.X_target)


# --- Main matrix ------------------------------------------------------------------
def run_attacks(context):
    """Create the four attacks with seed 42. MalGAN and C&W run in parallel."""
    sets = Parallel(n_jobs=config.N_JOBS, max_nbytes=None)(
        delayed(generate)(n, context.data, context.constraints, context.surrogate)
        for n in ATTACKS)
    context.adv = dict(zip(ATTACKS, sets))
    return context.adv


def main_matrix(context):
    table = score_many(context, context.adv, models=context.detectors)
    order = {n: i for i, n in enumerate(context.detectors)}
    table = table.sort_values("Model", key=lambda s: s.map(order), kind="stable")
    return table[["Model", "Attack", "Adv_Recall", "ASR"]].reset_index(drop=True)


def ranking(matrix):
    return matrix.groupby("Model")[["ASR", "Adv_Recall"]].mean().sort_values("ASR")


def save_main(context, clean, matrix):
    for folder in (config.EXTRA_DIR, config.PLOTS_DIR, config.ATTACKS_DIR, config.MODELS_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    clean.to_csv(config.RESULTS_DIR / "clean_results.csv", index=False)
    matrix.to_csv(config.RESULTS_DIR / "cross_model_evaluation_matrix.csv", index=False)
    ranking(matrix).to_csv(config.RESULTS_DIR / "model_robustness_ranking.csv")
    for name, X_adv in context.adv.items():
        np.savez_compressed(config.ATTACKS_DIR / f"adversarial_{ATTACK_FILES[name]}.npz",
                            X_adv=X_adv, y=np.ones(len(X_adv)))
    for name, detector in context.detectors.items():
        file = name.lower().replace(" ", "_").replace("-", "_")
        detector.save(config.MODELS_DIR / f"{file}.joblib")


# --- Extra experiments --------------------------------------------------------------
def controls(X, constraints, X_cw, epsilon, seed):
    return {UNIFORM: baselines.uniform_noise(X, constraints, epsilon, seed),
            SIGN: baselines.sign_noise(X, constraints, epsilon, seed),
            MATCHED: baselines.matched_l2_noise(X, X_cw, constraints, seed)}


def label_all_malware(data):
    """A baseline that calls every test file malware."""
    precision = float(np.mean(data.y_test == 1))
    return pd.DataFrame([{"Model": "Label every file as malware", "Accuracy": precision,
                          "Recall": 1.0, "Precision": precision,
                          "F1_Score": 2 * precision / (1 + precision), "AUC_ROC": 0.5}])


def clean_target_recall(context):
    return pd.DataFrame([{"Model": n, "Clean_Recall": 100 * p.mean(), "Detected": int(p.sum())}
                         for n, p in context.preds.items()])


def confidence_intervals(table):
    """95% Wilson intervals for ASR."""
    out = table.copy()
    limits = [binomtest(int(e), int(n)).proportion_ci(0.95, "wilson")
              for e, n in zip(table.Evaded, table.Detected_Before)]
    out["CI_Low"] = [100 * x.low for x in limits]
    out["CI_High"] = [100 * x.high for x in limits]
    return out


def compare_with_noise(context, control_sets, subset=None):
    """Paired exact McNemar test of each attack against its random control.

    FGSM, PGD and MalGAN are compared with sign noise at the same epsilon, C&W with
    noise of the same L2 size. Holm_p corrects for the 28 detector comparisons.
    """
    keep = np.ones(len(context.data.X_target), dtype=bool) if subset is None else subset
    rows = []
    for name, model in context.models.items():
        caught = (context.preds[name] == 1) & keep
        for attack, X_adv in context.adv.items():
            control = MATCHED if attack == "CW" else SIGN
            by_attack = model.predict(X_adv)[caught] == 0
            by_noise = model.predict(control_sets[control])[caught] == 0
            only_attack = int(np.sum(by_attack & ~by_noise))
            only_noise = int(np.sum(by_noise & ~by_attack))
            total = only_attack + only_noise
            rows.append({"Model": name, "Attack": attack, "Control": control,
                         "Attack_ASR": 100 * by_attack.mean(), "Noise_ASR": 100 * by_noise.mean(),
                         "Only_Attack": only_attack, "Only_Noise": only_noise,
                         "p_value": binomtest(only_attack, total).pvalue if total else 1.0})
    table = pd.DataFrame(rows)
    main = table.index[table.Model != SURROGATE]
    order = table.loc[main, "p_value"].sort_values().index
    steps = table.loc[order, "p_value"] * np.arange(len(order), 0, -1)
    table["Holm_p"] = steps.cummax().clip(upper=1.0)
    higher = table.Attack_ASR > table.Noise_ASR
    table["Better_Than_Noise"] = higher & (table.p_value < 0.05)
    # Holm covers the detectors only, so the surrogate rows stay blank.
    table["Better_After_Holm"] = (higher & (table.Holm_p < 0.05)).astype(object).where(
        table.Holm_p.notna(), None)
    return table


def _sweep_job(attack, epsilon, data, constraints, surrogate):
    if attack == SIGN:
        return baselines.sign_noise(data.X_target, constraints, epsilon, config.SEED)
    return generate(attack, data, constraints, surrogate, epsilon)


def _seed_job(seed, data, constraints):
    surrogate = train_surrogate(data, seed)
    adv = {n: generate(n, data, constraints, surrogate, seed=seed) for n in ATTACKS}
    adv.update(controls(data.X_target, constraints, adv["CW"], config.EPSILON, seed))
    # The surrogate changes with the seed, so its own ASR is measured here.
    caught = surrogate.predict(data.X_target) == 1
    own = {n: 100 * np.mean(surrogate.predict(x)[caught] == 0) for n, x in adv.items()}
    return adv, own


def repeated_runs(context):
    """Epsilon sweep and seed repeats, sharing one pool of worker processes."""
    data, constraints = context.data, context.constraints
    grid = [(a, e) for e in config.EPSILON_SWEEP for a in ("FGSM", "PGD", "MalGAN", SIGN)]
    other_seeds = [s for s in config.SEEDS if s != config.SEED]
    jobs = [delayed(_seed_job)(s, data, constraints) for s in other_seeds]
    jobs += [delayed(_sweep_job)(a, e, data, constraints, context.surrogate) for a, e in grid]
    done = Parallel(n_jobs=config.N_JOBS, max_nbytes=None)(jobs)
    seed_runs, sweep_sets = done[:len(other_seeds)], done[len(other_seeds):]

    frames = []
    for (attack, epsilon), X_adv in zip(grid, sweep_sets):
        frame = score(context, X_adv)
        frame.insert(1, "Attack", attack)
        frame.insert(2, "Epsilon", epsilon)
        frames.append(frame)
    sweep = pd.concat(frames, ignore_index=True)

    main_sets = {**context.adv, **controls(data.X_target, constraints, context.adv["CW"],
                                           config.EPSILON, config.SEED)}
    frames = [score_many(context, main_sets).assign(Seed=config.SEED)]
    for seed, (adv, own) in zip(other_seeds, seed_runs):
        frame = score_many(context, adv, models=context.detectors)
        surrogate_rows = pd.DataFrame([{"Model": SURROGATE, "Attack": a, "ASR": v}
                                       for a, v in own.items()])
        frames.append(pd.concat([frame, surrogate_rows]).assign(Seed=seed))
    seeds = pd.concat(frames, ignore_index=True)[["Model", "Attack", "Seed", "ASR", "Adv_Recall"]]
    summary = (seeds.groupby(["Model", "Attack"], sort=False)["ASR"]
               .agg(Mean_ASR="mean", Std_ASR="std", Min_ASR="min", Max_ASR="max").reset_index())
    return sweep, seeds, summary


GRADIENT_MODELS = ("One-Class SVM", "Fuzzy Logic", "Autoencoder", "Deep SVDD")


def _direct_job(name, detector, epsilon, X, constraints):
    from attacks.fgsm import FGSMAttack
    from attacks.pgd import PGDAttack
    from attacks.query_attack import ScoreQueryAttack
    attacks = {"Direct query": ScoreQueryAttack(detector, constraints, epsilon,
                                                **config.QUERY_PARAMS)}
    if name in GRADIENT_MODELS:
        attacks["Direct FGSM"] = FGSMAttack(detector, constraints, epsilon)
        attacks["Direct PGD"] = PGDAttack(detector, constraints, epsilon)
    return {label: attack.perturb(X) for label, attack in attacks.items()}


def direct_attacks(context):
    """Attack each detector itself instead of the surrogate.

    Four detectors have an exact score gradient, so FGSM and PGD are used on them.
    All seven are also attacked by random search on their anomaly score.
    """
    X, constraints = context.data.X_target, context.constraints
    grid = [(n, e) for n in context.detectors for e in config.EPSILON_SWEEP]
    done = Parallel(n_jobs=config.N_JOBS, max_nbytes=None)(
        delayed(_direct_job)(n, context.detectors[n], e, X, constraints) for n, e in grid)
    frames = []
    for (name, epsilon), sets in zip(grid, done):
        for label, X_adv in sets.items():
            for targets, keep in (("All", None), ("Unique", context.data.target_unique)):
                frame = score(context, X_adv, models={name: context.detectors[name]}, subset=keep)
                frame.insert(1, "Attack", label)
                frame.insert(2, "Epsilon", epsilon)
                frame.insert(3, "Targets", targets)
                frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def _query_seed_job(name, detector, seed, X, constraints):
    from attacks.query_attack import ScoreQueryAttack, best_of_random
    caught, tries = detector.predict(X) == 1, config.QUERY_PARAMS["max_queries"]
    attack = ScoreQueryAttack(detector, constraints, config.EPSILON,
                              random_state=seed, **config.QUERY_PARAMS)
    random_best = best_of_random(detector, X, constraints, config.EPSILON, tries, seed)
    return [{"Model": name, "Attack": label, "Seed": seed,
             "ASR": 100 * np.mean(detector.predict(X_adv)[caught] == 0)}
            for label, X_adv in (("Direct query", attack.perturb(X)),
                                 ("Best of 200 random", random_best))]


def query_seeds(context):
    """Query attack and its random control over five seeds, unique targets only."""
    X = context.data.X_target[context.data.target_unique]
    done = Parallel(n_jobs=config.N_JOBS, max_nbytes=None)(
        delayed(_query_seed_job)(name, detector, seed, X, context.constraints)
        for name, detector in context.detectors.items() for seed in config.SEEDS)
    return pd.DataFrame([row for rows in done for row in rows])


def transfer_vs_direct(unique_matrix, direct, seeds):
    """One row per detector, unique targets, epsilon 0.15 (C&W has no epsilon)."""
    bounded = unique_matrix[unique_matrix.Attack != "CW"].groupby("Model").ASR
    here = direct[(direct.Epsilon == config.EPSILON) & (direct.Targets == "Unique")]
    pgd = here[here.Attack == "Direct PGD"].set_index("Model").ASR
    query = seeds[seeds.Attack == "Direct query"].groupby("Model").ASR
    control = seeds[seeds.Attack == "Best of 200 random"].groupby("Model").ASR
    table = pd.DataFrame({"Transfer_Max": bounded.max(), "Direct_PGD": pgd,
                          "Direct_Query_Mean": query.mean(), "Direct_Query_Std": query.std(),
                          "Best_Of_200_Random": control.mean()})
    table["Direct_Highest"] = table[["Direct_PGD", "Direct_Query_Mean"]].max(axis=1)
    return table.sort_values("Direct_Highest").reset_index()


def svm_gamma_sweep(context):
    """Retrain the One-Class SVM with other gammas and attack each version directly."""
    from attacks.pgd import PGDAttack
    from models.one_class_svm import OneClassSVMDetector
    data, rows = context.data, []
    X = data.X_target[data.target_unique]
    for gamma in config.GAMMA_GRID:
        params = {**config.DETECTOR_PARAMS["One-Class SVM"], "gamma": gamma}
        detector = OneClassSVMDetector(**params)
        detector.fit(data.X_train)
        detector.calibrate_threshold(data.X_val, data.y_val)
        clean = detector.evaluate(data.X_test, data.y_test)
        caught = detector.predict(X) == 1
        row = {"Setting": str(gamma), "Gamma": detector.model._gamma,
               "F1_Score": clean["F1_Score"], "AUC_ROC": clean["AUC_ROC"]}
        for epsilon in (config.EPSILON, 0.5, 1.0):
            X_adv = PGDAttack(detector, context.constraints, epsilon).perturb(X)
            row[f"Direct_PGD_{epsilon}"] = 100 * np.mean(detector.predict(X_adv)[caught] == 0)
        rows.append(row)
    return pd.DataFrame(rows)


def reset_features(context):
    """Set changeable features to their benign median, with no limit on the change.

    Shows whether a detector can be evaded at all once changes may be large. The PE
    feature rules still hold. "All" resets every changeable feature together.
    """
    X, unique = context.data.X_target, context.data.target_unique
    changeable = [j for j in range(X.shape[1]) if j not in config.IMMUTABLE_COLS]
    groups = {"All": changeable, **{config.FEATURES[j]: [j] for j in changeable}}
    rows = []
    for label, columns in groups.items():
        X_reset = X.copy()
        X_reset[:, columns] = 0.0                  # the scaler centres on benign medians
        X_reset = context.constraints.project(X_reset, X)
        move = np.abs(X_reset - X).max(axis=1)
        for name, detector in context.detectors.items():
            caught = context.preds[name] == 1
            evaded = detector.predict(X_reset) == 0
            hits = move[caught & evaded]
            rows.append({"Model": name, "Feature": label,
                         "ASR": 100 * evaded[caught].mean(),
                         "ASR_Unique": 100 * evaded[caught & unique].mean(),
                         "Median_Move": np.median(hits) if len(hits) else np.nan})
    return pd.DataFrame(rows)


def legacy_attacks(context):
    X, surrogate, constraints = context.data.X_target, context.surrogate, context.constraints
    return score_many(context, {
        "Old simplified C&W": legacy.simplified_cw(X, surrogate, constraints),
        "Old simplified MalGAN": legacy.simplified_malgan(X, surrogate, constraints, config.SEED),
        "Old constraint bug alone (no attack)": legacy.old_projection_only(X)})


def rounded_attacks(context):
    """Main attacks with integer features rounded after the attack."""
    rounding = PEConstraints(context.data.scaler, round_integers=True)
    X = context.data.X_target
    sets = {n: rounding.project(x, X, None if n == "CW" else config.EPSILON)
            for n, x in context.adv.items()}
    return score_many(context, sets), sets


def perturbation_stats(context, groups):
    """Size and validity of every attacked set. Epsilon does not apply to C&W."""
    X = context.data.X_target
    rows = []
    for group, sets in groups.items():
        for name, X_adv in sets.items():
            delta = np.abs(X_adv - X)
            linf, l2 = delta.max(axis=1), np.linalg.norm(delta, axis=1)
            bad = context.constraints.violations(X_adv, X)
            row = {"Group": group, "Attack": name, "Invalid": int(bad["any"].sum()),
                   "Unchanged": int(np.sum(linf == 0)),
                   "Linf_Median": np.median(linf), "Linf_Max": linf.max(),
                   "L2_Median": np.median(l2), "L2_Mean": l2.mean(),
                   "L2_P95": np.percentile(l2, 95), "L2_Max": l2.max()}
            if name not in ("CW", MATCHED):
                over = np.maximum(linf - config.EPSILON, 0)
                exceeds = over > config.EPSILON_TOLERANCE
                row["Over_Epsilon"] = int(exceeds.sum())
                row["Max_Excess"] = over[exceeds].max() if exceeds.any() else 0.0
            rows.append(row)
    return pd.DataFrame(rows)


def detector_sensitivity(context, sign_set):
    """How far each score moves under random noise, next to its distance to the cutoff."""
    X = context.data.X_target
    rows = []
    for name, detector in context.detectors.items():
        before = detector.score_samples(X)
        caught = before >= detector.threshold
        rows.append({
            "Model": name,
            "Median_Margin": np.median(before[caught] - detector.threshold),
            "Median_Change_Noise": np.median(np.abs(detector.score_samples(sign_set) - before)),
            "Median_Change_PGD": np.median(np.abs(
                detector.score_samples(context.adv["PGD"]) - before))})
    table = pd.DataFrame(rows)
    table["Noise_Change_Over_Margin"] = table.Median_Change_Noise / table.Median_Margin
    return table


def svm_gamma(context):
    """Shows which feature drives gamma='scale' in the One-Class SVM."""
    from models.base import subsample
    params = config.DETECTOR_PARAMS["One-Class SVM"]
    X = subsample(context.data.X_train, params["max_train_samples"], params["random_state"])
    squares = np.sum((X - X.mean()) ** 2, axis=0)
    top = int(np.argmax(squares))
    return pd.DataFrame([{"Gamma": 1 / (X.shape[1] * X.var()),
                          "Largest_Variance_Feature": config.FEATURES[top],
                          "Share_Of_Variance": squares[top] / squares.sum(),
                          "Gamma_Without_It": 1 / (X.shape[1] * np.delete(X, top, 1).var())}])


def old_vs_new(matrix):
    old = pd.read_csv(config.RESULTS_DIR / "old_cross_model_evaluation_matrix.csv")
    table = old.merge(matrix, on=["Model", "Attack"], suffixes=("_Old", "_New"),
                      validate="one_to_one")
    table["ASR_Change"] = table.ASR_New - table.ASR_Old
    return table


def direct_tables(context, noise):
    """Results on unique targets, the direct attacks and the gamma test."""
    unique = context.data.target_unique
    unique_matrix = score_many(context, context.adv, models=context.detectors, subset=unique)
    direct, seeds = direct_attacks(context), query_seeds(context)
    return {
        "unique_targets_matrix": unique_matrix,
        "unique_attack_vs_noise": compare_with_noise(context, noise, subset=unique),
        "direct_attacks": direct,
        "direct_query_seeds": seeds,
        "transfer_vs_direct": transfer_vs_direct(unique_matrix, direct, seeds),
        "svm_gamma_sweep": svm_gamma_sweep(context),
        "feature_reset": reset_features(context),
    }


def run_extra(context, matrix):
    """Run every extra experiment and save one CSV per table."""
    data, constraints = context.data, context.constraints
    X = data.X_target
    noise = controls(X, constraints, context.adv["CW"], config.EPSILON, config.SEED)
    base_sets = {"No attack": X, "Constraints only": constraints.project(X, X), **noise}
    rounded, rounded_sets = rounded_attacks(context)
    main_scores = score_many(context, context.adv)
    sweep, seeds, seed_summary = repeated_runs(context)

    tables = {
        **direct_tables(context, noise),
        "label_all_malware": label_all_malware(data),
        "clean_recall_targets": clean_target_recall(context),
        "baselines": score_many(context, base_sets, key="Baseline"),
        "asr_confidence_intervals": confidence_intervals(main_scores),
        "surrogate_asr": confidence_intervals(
            main_scores[main_scores.Model == SURROGATE]).reset_index(drop=True),
        "attack_vs_noise": compare_with_noise(context, noise),
        "epsilon_sweep": sweep,
        "seed_runs": seeds,
        "seed_summary": seed_summary,
        "legacy_attacks": legacy_attacks(context),
        "rounded_attacks": rounded,
        "without_validation_duplicates": score_many(
            context, context.adv, subset=~data.target_in_validation),
        "perturbation_stats": perturbation_stats(
            context, {"Main": context.adv, "Rounded": rounded_sets, "Random": noise}),
        "detector_sensitivity": detector_sensitivity(context, noise[SIGN]),
        "svm_gamma": svm_gamma(context),
        "old_vs_new": old_vs_new(matrix),
    }
    config.EXTRA_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(config.EXTRA_DIR / f"{name}.csv", index=False)
    return tables
