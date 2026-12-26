"""Reruns only the unique-target tables, direct attacks, gamma and feature reset tests.

Uses the attacked samples already in saved_attacks/, so it needs run_all.py to have
been run once. run_all.py also includes everything done here.
"""
import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd

import config
import experiments
import plots


def main():
    context = experiments.build_context()
    context.adv = {name: np.load(config.ATTACKS_DIR / f"adversarial_{file}.npz")["X_adv"]
                   for name, file in experiments.ATTACK_FILES.items()}
    noise = experiments.controls(context.data.X_target, context.constraints,
                                 context.adv["CW"], config.EPSILON, config.SEED)
    tables = experiments.direct_tables(context, noise)
    config.EXTRA_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(config.EXTRA_DIR / f"{name}.csv", index=False)
    sweep = pd.read_csv(config.EXTRA_DIR / "epsilon_sweep.csv")
    plots.direct_attacks(tables["direct_attacks"], sweep)
    plots.transfer_vs_direct(tables["transfer_vs_direct"])
    print(tables["transfer_vs_direct"].round(2).to_string(index=False))
    print(tables["svm_gamma_sweep"].to_string(index=False))


if __name__ == "__main__":
    main()
