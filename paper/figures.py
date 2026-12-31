"""Generate the four manuscript figures from the CSV results in the parent directory.

python3 paper/figures.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
BLUE, ORANGE, PURPLE, GREY = "#1f77b4", "#d95f02", "#7570b3", "#666666"
START = "MACE-MPA-0"
plt.rcParams.update({
    "font.size": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9.5, "savefig.dpi": 300,
})


def label(compound):
    return {"U": "α-U"}.get(compound, compound.replace("2", "₂"))


def blame():
    """Sum of absolute elastic-constant errors (GPa) for DFT vs. experiment and MLIP vs. DFT."""
    rows = pd.concat(pd.read_csv(DATA / f) for f in ["results.csv", "controls.csv", "test2.csv", "test3.csv"])
    rows = rows[(rows.model == START) & rows.quantity.str.startswith("C")]
    theory = pd.read_csv(DATA / "calculations.csv").set_index("compound")
    out = []
    for name, part in rows.groupby("compound"):
        if name not in theory.index or theory.status[name] != "successful" or part.measured.isna().any():
            continue
        part = part.set_index("quantity")
        calculated = theory.loc[name, part.index].astype(float)
        calculation, model = (calculated - part.measured).abs().sum(), (part.predicted - calculated).abs().sum()
        group = 0 if calculation >= 1.5 * model else 2 if model >= 1.5 * calculation else 1
        out.append((name, calculation, model, group, model / calculation))
    table = pd.DataFrame(out, columns=["compound", "calculation", "model", "group", "ratio"])
    return table.sort_values(["group", "ratio"]).reset_index(drop=True)


def change(file):
    """Relative change (%) in total elastic error vs. experiment after fine-tuning."""
    rows = pd.read_csv(DATA / file)
    rows = rows[rows.quantity.str.startswith("C")]
    miss = (rows.predicted - rows.measured).abs().groupby([rows.model, rows.compound]).sum().unstack()
    return 100 * (miss / miss.loc[START] - 1)


def save(fig, name):
    fig.savefig(HERE / name, bbox_inches="tight")
    plt.close(fig)


def size_and_stiffness():
    order = ["UC", "UN", "UO2", "ThO2", "MgO", "ZrC", "ZrN", "TiC", "TiN", "HfC", "HfN", "NbN"][::-1]
    rows = pd.concat(pd.read_csv(DATA / f) for f in ["results.csv", "controls.csv", "test2.csv"])
    error = rows[rows.model == START].set_index(["compound", "quantity"]).error_percent
    fig, ax = plt.subplots(figsize=(6.4, 4.1), layout="constrained")
    ax.axvline(0, color="#999", lw=0.8, zorder=0)
    for y in range(len(order)):
        ax.axhline(y, color="#eee", lw=0.7, zorder=0)
    for quantity, marker, color, name, shift in [
        ("a", "D", "black", "Lattice constant a", 0.27), ("C11", "o", BLUE, "C₁₁ (axial)", 0.09),
        ("C12", "s", ORANGE, "C₁₂ (off-diagonal)", -0.09), ("C44", "^", PURPLE, "C₄₄ (shear)", -0.27),
    ]:
        ax.scatter([error[c, quantity] for c in order], [y + shift for y in range(len(order))], marker=marker, color=color, s=22, label=name, zorder=3)
    ax.set_yticks(range(len(order)), [label(c) for c in order])
    ax.set(xlabel="Relative error vs. experiment (%)", xlim=(-95, 65), ylim=(-0.6, 11.6))
    fig.legend(loc="outside lower center", ncols=4)
    save(fig, "fig1_size_vs_stiffness.png")


def blame_figure():
    table = blame()
    fig, ax = plt.subplots(figsize=(6.4, 4.3), layout="constrained")
    for y, row in table.iterrows():
        ax.plot([row.calculation, row.model], [y, y], color="#bbb", lw=1.5, zorder=1)
    ax.scatter(table.calculation, table.index, marker="s", color=ORANGE, s=28, label="DFT vs. experiment", zorder=3)
    ax.scatter(table.model, table.index, marker="o", color=BLUE, s=28, label="MACE-MPA-0 vs. DFT", zorder=3)
    ax.set(xscale="log", xlim=(11, 2100), ylim=(-0.6, 13.6), xlabel="Sum of absolute elastic-constant errors (GPa, log scale)")
    ax.set_xticks([20, 50, 100, 200, 500, 1000], ["20", "50", "100", "200", "500", "1000"])
    ax.minorticks_off()
    ax.set_yticks(range(len(table)), [label(c) for c in table.compound])
    for group, name in enumerate(["DFT", "Mixed", "Model"]):
        places = table.index[table.group == group]
        ax.text(1050, places.values.mean(), name, va="center", fontsize=8)
        if group:
            ax.axhline(places.min() - 0.5, color="#999", lw=0.7, ls=":")
    fig.legend(loc="outside lower center", ncols=2)
    save(fig, "fig2_blame.png")


def training():
    third, fourth = change("bet3.csv"), change("bet4.csv")
    runs = ["model-110", "model-110-1", "model-110-2", "model-110-3"]
    order = ["UC", "UN", "UO2", "U", "UTe2", "MgO", "ZrC", "ZrN"][::-1]
    fig, ax = plt.subplots(figsize=(6.4, 3.6), layout="constrained")
    ax.axvline(0, color="#999", lw=0.8, zorder=0)
    ax.axvline(-25, color=GREY, lw=0.8, ls="--", zorder=0)
    for y, name in enumerate(order):
        values = np.sort((fourth if name in fourth else third).loc[runs, name])
        ax.scatter(values, y + np.array([-0.15, -0.05, 0.05, 0.15]), s=18, alpha=0.75, zorder=3, color=BLUE if "U" in name else ORANGE, marker="o" if "U" in name else "s")
        ax.plot([values.mean()] * 2, [y - 0.32, y + 0.32], color="black", lw=1.8, zorder=4)
    ax.set_yticks(range(len(order)), [label(c) for c in order])
    ax.set(ylim=(-0.6, 8.1), xlabel="Change in total elastic error after fine-tuning (%, negative = improved)")
    ax.text(-24.3, 7.62, "−25% criterion", fontsize=7.5, color=GREY)
    fig.legend(loc="outside lower center", ncols=3, handles=[
        Line2D([], [], ls="", marker="o", color=BLUE, ms=5, label="U-containing (single seed)"),
        Line2D([], [], ls="", marker="s", color=ORANGE, ms=5, label="Non-U control (single seed)"),
        Line2D([], [], ls="", marker="|", color="black", ms=11, mew=1.8, label="Mean (4 seeds)"),
    ])
    save(fig, "fig3_training.png")


def relatives():
    fourth = change("bet4.csv")
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2), sharey=True, layout="constrained")
    for ax, name in zip(axes, ["UC", "UN"]):
        others, without = (fourth.loc[[f"model-110-{seed}-{group}" for seed in range(8)], name].to_numpy() for group in ("no-others", "no-relatives"))
        ax.axhline(0, color="#999", lw=0.8, zorder=0)
        for pair in zip(others, without):
            ax.plot([0, 1], pair, color="#aaa", lw=1, marker="o", ms=4, mfc=BLUE, mec=BLUE, zorder=2)
        for x, values in enumerate((others, without)):
            ax.plot([x - 0.2, x + 0.2], [values.mean()] * 2, color="black", lw=2.4, zorder=4)
        ax.set_xticks([0, 1], ["Random subset\nablated", "U–C/U–N relatives\nablated"])
        ax.set(xlim=(-0.4, 1.4), title=name)
    axes[0].set_ylabel("Change in total elastic error (%)")
    save(fig, "fig4_relatives.png")


if __name__ == "__main__":
    assert blame().group.value_counts().to_dict() == {2: 6, 1: 6, 0: 2}
    assert change("bet3.csv").loc["model-110"].round(1)["UC"] == -26.4
    size_and_stiffness()
    blame_figure()
    training()
    relatives()
    print("four figures written to", HERE)
