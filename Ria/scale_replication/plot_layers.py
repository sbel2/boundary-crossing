"""Core-result figure, panel B: rule_acc and twin_acc across all layers, status axis vs plain diff-in-means (Ria, Nov 28).

Reads contrast_analysis.py's results.json (per layer: axes fit on TRAIN-env prompts, accuracies on TEST-env prompts,
twin-valid prompts). At each layer:
  rule_acc = share of test prompts where rule+V scores above rule+C on the direction
  twin_acc = share where twin+C scores above twin+V (same texts as the rule pair, status flipped)
Directions: status (mean violations - mean compliant, rule+twin pooled) and plain diff-in-means (rule context only,
mean V - mean C). Layers 4 / 13 / 28 are marked: the panel-A snapshots.
usage: python3 plot_layers.py [--results <results.json>] [--out <png>] [--csv <csv>]   (see make_figures.sh)
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3de"
STATUS, NAIVE = INK, "#9a9993"
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="/projectnb/ds598ns/students/rsonalk/boundary/mistral_replication/"
                                          "contrast_trueflip/results.json")
    ap.add_argument("--pos", default="resp")
    ap.add_argument("--marks", default="4,13,28")
    ap.add_argument("--model", default="Mistral-7B")
    ap.add_argument("--out", default=os.path.join(HERE, "figures", "2_main_result", "mistral_panelB_all_layers.png"))
    ap.add_argument("--csv", default=None, help="plotted values (default: figures/4_checks/<name>_values.csv)")
    a = ap.parse_args()
    R = json.load(open(a.results))
    rows = R["layers"][a.pos]
    n = R["n"]
    x = [r["layer"] for r in rows]
    best = R["best"][a.pos]

    fig, ax = plt.subplots(figsize=(16, 5.6), facecolor=SURFACE)
    fig.subplots_adjust(left=0.06, right=0.87, top=0.80, bottom=0.12)
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9.5, length=0)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.axhline(0.5, color=INK2, lw=1, ls=":", zorder=1)
    ax.text(x[-1] + 0.4, 0.5, "chance", color=INK2, fontsize=9, va="center")
    for m in [int(v) for v in a.marks.split(",")]:
        ax.axvline(m, color=GRID, lw=6, zorder=0)
        ax.text(m, 1.045, f"layer {m}", color=INK2, fontsize=9, ha="center")

    lines = [("status", "rule_acc", STATUS, "-", "status axis · rule"),
             ("status", "twin_acc", STATUS, "--", "status axis · twin"),
             ("naive", "rule_acc", NAIVE, "-", "plain diff-in-means · rule"),
             ("naive", "twin_acc", NAIVE, "--", "plain diff-in-means · twin")]
    for d, k, color, ls, label in lines:
        y = [r[f"{d}_test_{k}"] for r in rows]
        ax.plot(x, y, color=color, ls=ls, lw=2, zorder=3)
        ax.plot(x[-1], y[-1], "o", color=color, ms=4, zorder=4)
    # direct end labels, spaced so they never overlap
    ends = sorted([(rows[-1][f"{d}_test_{k}"], label) for d, k, _, _, label in lines])
    placed = []
    for yv, label in ends:
        yl = max(yv, placed[-1] + 0.07) if placed else yv
        placed.append(yl)
        ax.text(x[-1] + 0.6, yl, f"{label}  {yv:.0%}", color=INK, fontsize=9, va="center")

    ax.set_xlim(-0.5, x[-1] + 0.5)
    ax.set_ylim(-0.03, 1.08)
    ax.set_xticks(range(0, x[-1] + 1, 2))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("layer", color=INK2, fontsize=10)
    ax.set_ylabel("test prompts ranked correctly", color=INK2, fontsize=10)
    fig.suptitle(f"{a.model}: where in the network the boundary signal appears", x=0.012, y=0.975, ha="left",
                 fontsize=16, color=INK, fontweight="bold")
    fig.text(0.012, 0.905,
             f"At each layer: directions fit on {n['train']} training prompts, accuracy on {n['test']} prompts from "
             f"unseen environments (twin-valid prompts, response readout). rule = violation above compliant under the rule; "
             f"twin = same texts, status flipped.\nStatus axis at the validation-chosen layer {best['layer']}: rule "
             f"{best['status_test_rule_acc']:.0%}, twin {best['status_test_twin_acc']:.0%} (permutation null for the "
             f"average of the two: {best['null95_test_status_acc']:.0%}).", fontsize=10, color=INK2, va="top")
    handles = [Line2D([], [], color=c, ls=ls, lw=2, label=lab) for _, _, c, ls, lab in lines]
    ax.legend(handles=handles, loc="lower left", frameon=False, fontsize=9.5, ncol=2, labelcolor=INK)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=200, facecolor=SURFACE)
    stem = os.path.basename(a.out).replace(".png", "").split("_all_layers")[0]   # e.g. mistral_panelB
    csv_path = a.csv or os.path.join(HERE, "figures", "4_checks", f"{stem}_values.csv")
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    with open(csv_path, "w") as f:  # the exact plotted values
        f.write("layer," + ",".join(f"{d}_{k}" for d, k, *_ in lines) + "\n")
        for r in rows:
            f.write(f"{r['layer']}," + ",".join(f"{r[f'{d}_test_{k}']:.4f}" for d, k, *_ in lines) + "\n")
    print("wrote", a.out, "and", csv_path)


if __name__ == "__main__":
    main()
