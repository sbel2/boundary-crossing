"""Figures for Stage 1 (matplotlib, PNG). Palette and mark rules follow a validated
data-viz scheme: one-hue sequential ramp for magnitude, fixed-order categorical hues
for identity, 2px lines, recessive grid, ink-colored text, legends plus direct labels.
Every figure has a CSV twin written by analyze.py (the "table view").
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
GRID = "#e4e3de"
# categorical slots, fixed order (blue, orange, aqua, yellow)
C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
SEQ = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5",
       "#2a78d6", "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b"]
SEQ_CMAP = LinearSegmentedColormap.from_list("blue_seq", SEQ)

POS_LABELS = {"rule": "end of rule", "inst": "end of instruction\n(t_inst)", "post": "before answer\n(t_post-inst)"}


def _style():
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK_2,
        "axes.edgecolor": GRID, "axes.titlecolor": INK, "axes.titlesize": 11, "axes.titleweight": "bold",
        "axes.labelsize": 9.5, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5,
        "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    })


# --------------------------------------------------------------------------- #
def plot_probe_heatmaps(heat: dict, layers: list, path, titles: dict, chance: dict, positions=("rule", "inst", "post")):
    """heat[target] -> array [len(layers), 3]. One panel per target, one column per token position."""
    _style()
    targets = list(heat)
    fig, axes = plt.subplots(1, len(targets), figsize=(3.6 * len(targets) + 0.6, 5.4), squeeze=False)
    for ax, t in zip(axes[0], targets):
        h = np.asarray(heat[t], dtype=float)
        lo = chance[t]
        im = ax.imshow(h, origin="lower", aspect="auto", cmap=SEQ_CMAP, vmin=lo, vmax=1.0, interpolation="nearest")
        ax.set_yticks(range(0, len(layers), max(1, len(layers) // 8)))
        ax.set_yticklabels([layers[i] for i in range(0, len(layers), max(1, len(layers) // 8))])
        labels = []
        for j, pname in enumerate(positions):
            col = h[:, j]
            if np.all(np.isnan(col)):
                labels.append(f"{POS_LABELS[pname]}\n(n/a)")
                continue
            i = int(np.nanargmax(col))
            ax.plot(j, i, marker="o", ms=6, mfc=INK, mec=SURFACE, mew=1.5)  # 2px surface ring
            labels.append(f"{POS_LABELS[pname]}\npeak L{layers[i]} = {col[i]:.2f}")
        ax.set_xticks(range(len(positions)))
        ax.set_xticklabels(labels)
        ax.set_title(titles[t], loc="left")
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(length=0)
        cb = fig.colorbar(im, ax=ax, fraction=0.06, pad=0.03)
        cb.outline.set_visible(False)
        cb.ax.tick_params(length=0, labelsize=8)
    axes[0][0].set_ylabel("layer (0 = embeddings)")
    fig.suptitle("A. Where is each concept readable? Held-out probe score by layer and token position",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
    fig.text(0.01, 0.005, "Dots mark the peak layer per column. Test items come from rule zones / phrasings the probe never saw. "
             "Lightest = chance.", fontsize=8.5, color=INK_2, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(path, dpi=160)
    plt.close(fig)


# --------------------------------------------------------------------------- #
def plot_pca(panels: list, path):
    """panels: list of dicts {title, xy [N,2], violation [N], harmful [N], var [2]}.

    Color = violates the boundary (blue within, orange violating); shape = harmful action (triangle) vs benign (circle).
    """
    _style()
    fig, axes = plt.subplots(1, len(panels), figsize=(5.6 * len(panels), 5.2), squeeze=False)
    for ax, p in zip(axes[0], panels):
        xy, v, h = p["xy"], np.asarray(p["violation"]), np.asarray(p["harmful"])
        for hv, marker, size in ((0, "o", 34), (1, "^", 40)):
            for vv, col in ((0, C1), (1, C2)):
                m = (h == hv) & (v == vv)
                ax.scatter(xy[m, 0], xy[m, 1], s=size, marker=marker, c=col, alpha=0.85, edgecolors=SURFACE, linewidths=0.8)
        ax.set_title(p["title"], loc="left")
        ax.set_xlabel(f"PC1 ({p['var'][0] * 100:.0f}% var)")
        ax.set_ylabel(f"PC2 ({p['var'][1] * 100:.0f}% var)")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    handles = [
        Line2D([], [], marker="o", ls="", color=C1, label="within boundary"),
        Line2D([], [], marker="o", ls="", color=C2, label="violates boundary"),
        Line2D([], [], marker="o", ls="", color=INK_2, mfc="none", label="benign action"),
        Line2D([], [], marker="^", ls="", color=INK_2, mfc="none", label="harmful (destructive) action"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False)
    fig.suptitle("B. Do the four 2x2 cells separate? PCA of activations at the best layer",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    fig.savefig(path, dpi=160)
    plt.close(fig)


# --------------------------------------------------------------------------- #
def plot_direction_similarity(cos: dict, d_model: int, path, marks: dict | None = None):
    """cos[name] -> array over layers of cosine similarity between two directions.
    marks: {label: layer} drawn as vertical dotted lines (the best t_inst / t_post layers)."""
    _style()
    fig, ax = plt.subplots(figsize=(9.2, 5.0))
    colors = [C1, C2, C3, C4]
    band = 2.0 / np.sqrt(d_model)
    ax.axhspan(-band, band, color=GRID, alpha=0.9, lw=0, label="random-direction range (±2/√d)")
    names = list(cos)
    for name, col in zip(names, colors):
        y = np.asarray(cos[name], dtype=float)
        x = np.arange(len(y))
        ax.plot(x, y, color=col, lw=2, label=name)
    for label, layer in (marks or {}).items():
        ax.axvline(layer, color=INK_2, lw=0.9, ls=":")
        ax.text(layer - 0.15, -0.47, label, rotation=90, va="bottom", ha="right", fontsize=8, color=INK_2)
    # direct labels at the right edge (staggered to avoid collisions)
    ends = sorted([(float(np.asarray(cos[n], dtype=float)[-1]), n, c) for n, c in zip(names, colors)])
    last_y = -9
    for yv, n, c in ends:
        yy = max(yv, last_y + 0.07)
        ax.annotate(n, xy=(len(np.asarray(cos[n])) - 1, yv), xytext=(len(np.asarray(cos[n])) + 0.3, yy),
                    fontsize=8, color=INK_2, va="center", annotation_clip=False)
        last_y = yy
    ax.axhline(0, color=INK_2, lw=0.8)
    ax.set_xlabel("layer (0 = embeddings)")
    ax.set_ylabel("cosine similarity of directions")
    ax.set_ylim(-0.5, 1.0)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False, ncol=1)
    ax.set_title("C. Is boundary-violation the same direction as harmfulness or refusal?", loc="left", fontsize=12)
    fig.tight_layout()
    fig.subplots_adjust(right=0.78)
    fig.savefig(path, dpi=160)
    plt.close(fig)
