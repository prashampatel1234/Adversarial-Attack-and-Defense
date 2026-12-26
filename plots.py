"""Draws every figure as a 300 dpi PNG in results/plots/."""
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import roc_curve

import config
from attacks import ATTACKS
from experiments import SIGN, SURROGATE

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
BLUES = LinearSegmentedColormap.from_list("blues", ["#f4f9ff", "#84b9f3", "#257de0", "#0e3d7e"])
LABELS = {"CW": "C&W"}

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": MUTED,
    "axes.titlecolor": INK, "axes.titlesize": 11, "axes.titlelocation": "left",
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "legend.frameon": False,
})


def _save(fig, name):
    config.PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.PLOTS_DIR / name, dpi=300, bbox_inches="tight")
    return fig


def clean_baseline(data, detectors, clean):
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 5.2))
    for color, (name, detector) in zip(PALETTE, detectors.items()):
        fpr, tpr, _ = roc_curve(data.y_test, detector.score_samples(data.X_test))
        auc = clean.set_index("Model").loc[name, "AUC_ROC"]
        left.plot(fpr, tpr, color=color, lw=2, label=f"{name} ({auc:.3f})")
    left.plot([0, 1], [0, 1], "--", color=MUTED, lw=1, label="Random guess (0.500)")
    left.set(xlabel="False positive rate", ylabel="True positive rate",
             title="ROC curves on the clean test set (AUC)")
    left.legend(fontsize=8, loc="lower right")
    x = np.arange(len(clean))
    for shift, column, label, color in ((-0.2, "Recall", "Recall", PALETTE[0]),
                                        (0.2, "F1_Score", "F1", PALETTE[1])):
        right.bar(x + shift, clean[column], 0.37, color=color, label=label)
    share = np.mean(data.y_test == 1)
    right.axhline(2 * share / (1 + share), color=INK, ls="--", lw=1,
                  label="F1 if every file is called malware")
    right.set_xticks(x, clean.Model, rotation=25, ha="right")
    right.set(ylim=(0, 1.22), title="Recall and F1 on the clean test set")
    right.set_yticks(np.arange(0, 1.01, 0.2))
    right.grid(axis="x", visible=False)
    right.legend(fontsize=8, ncol=3, loc="upper center")
    fig.tight_layout()
    return _save(fig, "03_clean_baseline_comparison.png")


def _pivot(table, value):
    return (table.pivot(index="Model", columns="Attack", values=value)[list(ATTACKS)]
            .rename(columns=LABELS))


def _heatmap(ax, values, vmax, cbar=True):
    sns.heatmap(values, annot=True, fmt=".2f", cmap=BLUES, vmin=0, vmax=vmax, ax=ax,
                linewidths=2, linecolor="white", cbar=cbar,
                cbar_kws={"label": "Attack success rate (%)"} if cbar else None)
    ax.set(xlabel="", ylabel="")
    ax.tick_params(length=0)


def asr_heatmap(matrix):
    values = _pivot(matrix, "ASR")
    values = values.loc[values.mean(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(8, 5))
    _heatmap(ax, values, values.to_numpy().max())
    ax.set_title("Attack success rate (%), 7 detectors x 4 attacks\n"
                 "FGSM, PGD, MalGAN: epsilon 0.15. C&W: no fixed limit")
    fig.tight_layout()
    return _save(fig, "04_final_robustness_heatmap.png")


def robustness_ranking(rank):
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(rank.index, rank.ASR, 0.6, color=PALETTE[0])
    ax.bar_label(bars, fmt="%.2f", padding=4, color=INK, fontsize=9)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set(xlabel="Mean attack success rate over four attacks (%)",
           title="Detector ranking by mean ASR (lower is better)")
    fig.tight_layout()
    return _save(fig, "04_robustness_ranking.png")


def attack_effectiveness(versus):
    """Each attack next to its random control, on the detectors and the surrogate."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    x = np.arange(len(ATTACKS))
    groups = ((versus[versus.Model != SURROGATE], "Mean ASR over the 7 detectors"),
              (versus[versus.Model == SURROGATE], "ASR on the surrogate itself"))
    for ax, (table, title) in zip(axes, groups):
        means = table.groupby("Attack")[["Attack_ASR", "Noise_ASR"]].mean().loc[list(ATTACKS)]
        for shift, column, label, color in ((-0.2, "Attack_ASR", "Attack", PALETTE[0]),
                                            (0.2, "Noise_ASR", "Random noise, same size", "#b5b5b5")):
            bars = ax.bar(x + shift, means[column], 0.37, color=color, label=label)
            ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8, color=INK)
        ax.set_xticks(x, [LABELS.get(a, a) for a in ATTACKS])
        ax.set(title=title, ylabel="Attack success rate (%)")
        ax.margins(y=0.22)
        ax.grid(axis="x", visible=False)
        ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    return _save(fig, "05_attack_effectiveness.png")


def epsilon_sweep(sweep):
    models = list(dict.fromkeys(sweep.Model))
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.4), sharex=True)
    styles = {"FGSM": (PALETTE[0], "o"), "PGD": (PALETTE[1], "s"),
              "MalGAN": (PALETTE[2], "^"), SIGN: ("#8c8c8c", "x")}
    for ax, model in zip(axes.flat, models):
        for attack, (color, marker) in styles.items():
            line = sweep[(sweep.Model == model) & (sweep.Attack == attack)]
            ax.plot(line.Epsilon, line.ASR, color=color, marker=marker, lw=2, ms=6,
                    ls="--" if attack == SIGN else "-", label=attack)
        ax.set_title("Surrogate (not a detector)" if model == SURROGATE else model)
        ax.set_ylim(bottom=0)
        ax.set_xticks(config.EPSILON_SWEEP, ["0.05", "0.15", "0.3", "0.5", "1.0"], fontsize=8)
    for ax in axes[1]:
        ax.set_xlabel("Epsilon (scaled units)")
    for ax in axes[:, 0]:
        ax.set_ylabel("ASR (%)")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.5, 0.005, "The vertical scale differs between panels.", ha="center",
             color=MUTED, fontsize=9)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    return _save(fig, "06_epsilon_sweep.png")


def old_vs_new(table):
    old, new = _pivot(table, "ASR_Old"), _pivot(table, "ASR_New")
    order = new.mean(axis=1).sort_values().index
    top = max(old.to_numpy().max(), new.to_numpy().max())
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True,
                             gridspec_kw={"width_ratios": [1, 1.2]})
    _heatmap(axes[0], old.loc[order], top, cbar=False)
    _heatmap(axes[1], new.loc[order], top)
    axes[0].set_title("Old ASR (%): constraint bug, simplified C&W and MalGAN")
    axes[1].set_title("New ASR (%): corrected")
    fig.tight_layout()
    return _save(fig, "07_old_vs_new_asr.png")


def direct_attacks(direct, sweep):
    """Direct and transfer attacks at every epsilon, all 2,500 targets."""
    direct = direct[direct.Targets == "All"]
    fig, axes = plt.subplots(2, 4, figsize=(14, 6.4), sharex=True)
    for ax, model in zip(axes.flat, dict.fromkeys(direct.Model)):
        for attack, color, marker in (("Direct PGD", PALETTE[0], "o"),
                                      ("Direct query", PALETTE[1], "s")):
            line = direct[(direct.Model == model) & (direct.Attack == attack)]
            if len(line):
                ax.plot(line.Epsilon, line.ASR, color=color, marker=marker, lw=2, label=attack)
        line = sweep[(sweep.Model == model) & (sweep.Attack == "PGD")]
        ax.plot(line.Epsilon, line.ASR, "--", color="#8c8c8c", marker="x", lw=2,
                label="Transfer PGD")
        ax.set(title=model, ylim=(-3, 100))
        ax.set_xticks(config.EPSILON_SWEEP, ["0.05", "0.15", "0.3", "0.5", "1.0"], fontsize=8)
        ax.legend(fontsize=8, loc="upper left")
    axes.flat[-1].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("ASR (%)")
    fig.supxlabel("Epsilon (scaled units)", color=MUTED, fontsize=10)
    fig.tight_layout()
    return _save(fig, "08_direct_attacks.png")


def transfer_vs_direct(table):
    """Highest transfer ASR next to the highest direct ASR for each detector."""
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    y = np.arange(len(table))
    for shift, column, label, color in (
            (-0.2, "Transfer_Max", "Transfer (highest of FGSM, PGD, MalGAN)", "#b5b5b5"),
            (0.2, "Direct_Highest", "Direct (higher of PGD and query)", PALETTE[0])):
        bars = ax.barh(y + shift, table[column], 0.37, color=color, label=label)
        ax.bar_label(bars, fmt="%.2f", padding=3, color=INK, fontsize=9)
    ax.set_yticks(y, table.Model)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.margins(x=0.12)
    ax.set_xlabel("Attack success rate at epsilon 0.15 (%)")
    ax.legend(fontsize=8, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=1)
    fig.tight_layout()
    return _save(fig, "09_transfer_vs_direct.png")


def draw_all(context, clean, matrix, rank, extra):
    figures = [
        clean_baseline(context.data, context.detectors, clean),
        asr_heatmap(matrix),
        robustness_ranking(rank),
        attack_effectiveness(extra["attack_vs_noise"]),
        epsilon_sweep(extra["epsilon_sweep"]),
        old_vs_new(extra["old_vs_new"]),
        direct_attacks(extra["direct_attacks"], extra["epsilon_sweep"]),
        transfer_vs_direct(extra["transfer_vs_direct"]),
    ]
    return figures
