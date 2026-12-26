"""Reproduces every table and figure: python run_all.py"""
import time

import matplotlib

matplotlib.use("Agg")

import experiments
import plots
from attacks import ATTACKS


def main():
    start = time.time()

    def log(message):
        print(f"[{time.time() - start:5.0f}s] {message}", flush=True)

    context = experiments.build_context()
    clean = experiments.clean_results(context.data, context.detectors)
    log("Dataset counts and clean results match the expected values")

    experiments.run_attacks(context)
    matrix = experiments.main_matrix(context)
    rank = experiments.ranking(matrix)
    experiments.save_main(context, clean, matrix)
    log("Main 7 x 4 matrix saved to results/")

    extra = experiments.run_extra(context, matrix)
    log("Extra experiments saved to results/extra/")

    plots.draw_all(context, clean, matrix, rank, extra)
    log("Figures saved to results/plots/")

    print("\nAttack success rate (%)")
    print(matrix.pivot(index="Model", columns="Attack", values="ASR")[list(ATTACKS)]
          .assign(Mean=rank.ASR).sort_values("Mean").round(2).to_string())


if __name__ == "__main__":
    main()
