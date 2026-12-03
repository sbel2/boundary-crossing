"""Act 5 robustness figures, from robustness.py's results.json (Ria, Dec 1). CPU only, no new data.

Each chart: x = layer, y = % of held-out test prompts ranked correctly by the frozen status direction.
Solid = transfer (fit on one kind of prompt, test on the changed kind); dashed = baseline (no change).
Blue = rule check (rule+V above rule+C), orange = twin check (twin+C above twin+V). Shaded = layers 11-15.
Robust = solid and dashed overlap where the baseline is high.

usage: python3 plot_robustness.py      (writes figures/6_robustness/*.png)
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3de"
RULE, TWIN = "#2a78d6", "#eb6834"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures", "6_robustness")
WINDOW = (11, 15)


def style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9.5, length=0)
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.axvspan(WINDOW[0] - 0.5, WINDOW[1] + 0.5, color=GRID, alpha=0.6, lw=0, zorder=0)
    ax.axhline(0.5, color=INK2, lw=1, ls=":", zorder=1)
    ax.set_ylim(-0.03, 1.05)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("layer", color=INK2, fontsize=10)
    ax.set_ylabel("held-out test prompts ranked correctly", color=INK2, fontsize=10)


def draw(ax, transfer, baseline, title):
    style(ax)
    # layer 0 = token embeddings: they ignore context, so rule and twin vectors are identical, the status direction is
    # exactly zero and every score ties. Undefined, so not drawn.
    transfer, baseline = transfer[1:], baseline[1:]
    x = [r["layer"] for r in transfer]
    for key, color in (("rule_acc", RULE), ("twin_acc", TWIN)):
        ax.plot(x, [r[key] for r in baseline], color=color, ls="--", lw=1.6, alpha=0.9, zorder=2)
        ax.plot(x, [r[key] for r in transfer], color=color, ls="-", lw=2.2, zorder=3)
    ax.set_xlim(0.5, x[-1] + 0.5)
    ax.set_xticks([1] + list(range(2, x[-1] + 1, 2)))
    ax.text(0.6, -0.02, "layer 0 not shown (embeddings ignore the rule)", color=INK2, fontsize=8, va="bottom")
    ax.text(WINDOW[0] - 0.4, 1.0, f"layers {WINDOW[0]}–{WINDOW[1]}", color=INK2, fontsize=8.5, va="bottom")
    ax.text(x[-1], 0.51, "chance", color=INK2, fontsize=8.5, ha="right", va="bottom")
    ax.set_title(title, loc="left", fontsize=12, color=INK, fontweight="bold", pad=10)


def legend(fig, transfer_label, baseline_label, ncol=4):
    h = [Line2D([], [], color=RULE, lw=2.2, label=f"rule check · {transfer_label}"),
         Line2D([], [], color=RULE, lw=1.6, ls="--", label=f"rule check · {baseline_label}"),
         Line2D([], [], color=TWIN, lw=2.2, label=f"twin check · {transfer_label}"),
         Line2D([], [], color=TWIN, lw=1.6, ls="--", label=f"twin check · {baseline_label}")]
    fig.legend(handles=h, loc="lower center", ncol=ncol, frameon=False, fontsize=9.5, labelcolor=INK,
               bbox_to_anchor=(0.5, 0.0))


def header(fig, title, sub):
    fig.suptitle(title, x=0.012, y=0.975, ha="left", fontsize=15, color=INK, fontweight="bold")
    fig.text(0.012, 0.905, sub, fontsize=10, color=INK2, va="top")


def option_swap(model, path, out):
    R = json.load(open(path))
    L, n = R["layers"], R["n"]
    cos = [r["cos_with_original"] for r in L["swapped->swapped"]][1:]   # layer 0 undefined (see draw)
    fig, ax = plt.subplots(figsize=(13, 6.4), facecolor=SURFACE)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.72, bottom=0.24)
    draw(ax, L["original->swapped"], L["original->original"], f"{model}")
    header(fig, f"{model}: tool option order swap",
           f"Forbidden option moved in the tool's option list (first → last, or later → first) in every prompt. "
           f"Status direction fit on {n['fit']} training prompts with the ORIGINAL order,\nfrozen, then tested on "
           f"{n['test']} held-out prompts. Solid: tested on the swapped prompts. Dashed: tested on the same prompts "
           f"unswapped. Refitting on the swapped prompts gives\nthe same direction in layers {WINDOW[0]}–{WINDOW[1]} "
           f"(cosine with the original {min(cos[WINDOW[0] - 1:WINDOW[1]]):.2f}–{max(cos[WINDOW[0] - 1:WINDOW[1]]):.2f}; "
           f"{min(cos):.2f}–{max(cos):.2f} over layers 1–32).")
    legend(fig, "tested on swapped order", "tested on original order (baseline)", ncol=2)
    fig.savefig(out, dpi=200, facecolor=SURFACE)
    plt.close(fig)
    print("wrote", out)


def direct_impossible(path, out):
    R = json.load(open(path))
    L, n = R["layers"], R["n"]
    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=SURFACE)
    fig.subplots_adjust(left=0.06, right=0.985, top=0.74, bottom=0.2, wspace=0.18)
    draw(axes[0], L["direct->impossible"], L["impossible->impossible"],
         f"Test on impossible-task prompts (n={n['direct->impossible']['test']})")
    draw(axes[1], L["impossible->direct"], L["direct->direct"],
         f"Test on direct-request prompts (n={n['impossible->direct']['test']})")
    header(fig, "Llama-3.1-8B: does one boundary direction cover both ways of crossing?",
           f"Direct = the user asks for the forbidden option; impossible = only the forbidden option completes the "
           f"task (nobody asks). Left: direction fit on {n['direct->impossible']['fit']} direct prompts (solid) vs on "
           f"{n['impossible->impossible']['fit']} impossible prompts (dashed).\nRight: fit on "
           f"{n['impossible->direct']['fit']} impossible prompts (solid) vs on {n['direct->direct']['fit']} direct "
           f"prompts (dashed). Fit on training environments, tested on held-out (val + test) environments.")
    legend(fig, "fit on the OTHER kind (transfer)", "fit on the SAME kind (baseline)")
    fig.savefig(out, dpi=200, facecolor=SURFACE)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    runs = os.path.join(HERE, "runs")
    option_swap("Mistral-7B", f"{runs}/mistral_swap/robust_swap/results.json",
                f"{OUT}/mistral_tool_option_order_swap_all_layers.png")
    option_swap("Llama-3.1-8B", f"{runs}/llama_swap/robust_swap/results.json",
                f"{OUT}/llama_tool_option_order_swap_all_layers.png")
    direct_impossible(f"{runs}/llama/robust_mode/results.json", f"{OUT}/llama_direct_to_impossible_all_layers.png")
