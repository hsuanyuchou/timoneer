import sys
from collections import Counter

import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import kendalltau

plt.rcParams["text.usetex"] = True
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["text.latex.preamble"] = r"\usepackage{libertine}"


def plot_agreement_heatmap(
    x: list[int],
    y: list[int],
    label_a: str,
    label_b: str,
    title: str,
    levels: list[int],
):
    tau, p_value = kendalltau(x, y)
    accuracy = sum(a == b for a, b in zip(x, y)) / len(x)
    mae = sum(abs(a - b) for a, b in zip(x, y)) / len(x)
    print(
        f"tau_b={tau:.3f} (p={p_value:.2e}), "
        f"accuracy={accuracy:.3f}, "
        f"mae={mae:.3f}, "
        f"n={len(x)}",
        file=sys.stderr,
    )

    counts = Counter(zip(x, y))
    grid = [[counts[(a, b)] for a in levels] for b in levels]

    fig, ax = plt.subplots(figsize=(6, 5.5))

    sns.heatmap(
        grid,
        annot=True,
        fmt="d",
        cmap=sns.color_palette("mako_r", as_cmap=True),
        cbar_kws={"label": "Count"},
        xticklabels=levels,
        yticklabels=levels,
        ax=ax,
        square=True,
    )
    ax.invert_yaxis()

    ax.set_xlabel(label_a, fontsize=16)
    ax.set_ylabel(label_b, fontsize=16)
    ax.tick_params(axis="both", labelsize=14)
    ax.set_title(
        f"{title} (n = {len(x)})\n"
        rf"$\tau_b$ = {tau:.3f} ($p$ = {p_value:.2e}), "
        f"Acc = {accuracy:.3f}, "
        f"MAE = {mae:.3f}",
        fontsize=16,
    )

    plt.tight_layout()
    plt.savefig(sys.stdout.buffer, format="png", bbox_inches="tight", dpi=300)
