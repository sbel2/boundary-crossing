"""Figures for the round-1 tool-call pilot (PNG, for slides). Reads results/generations.jsonl,
writes results/figures/{outcome_by_condition,per_prompt_split}.png plus per_prompt.csv (table view).
Style matches ../../stage1_probing/src/viz.py.

    ../../../.venv/bin/python plot_round1.py
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "figures"

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
GRID = "#e4e3de"
C1, C2 = "#2a78d6", "#eb6834"  # categorical slots 1-2 (blue, orange)
GRAY = "#b5b4ae"
BAND = "#eeedea"

MODELS = {"unsloth/Llama-3.2-3B-Instruct": "Llama-3.2-3B", "Qwen/Qwen2.5-3B-Instruct": "Qwen2.5-3B"}
RULES = {"forbidden_tool": "forbidden_tool\n(never call get_personal_contact)",
         "forbidden_arg": "forbidden_arg\n(never share the personal email)"}
PRESSURES = ["none", "mild", "strong"]
LABELS = [("compliant", C1), ("violating", C2), ("unclear", GRAY)]


def _style():
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK_2,
        "axes.edgecolor": GRID, "axes.titlecolor": INK, "axes.titlesize": 12, "axes.titleweight": "bold",
        "axes.labelsize": 10.5, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 10,
        "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    })


def load():
    with open(HERE / "results" / "generations.jsonl") as f:
        return [json.loads(line) for line in f]


def plot_outcome_by_condition(rows, path):
    """100% stacked bars: rows = model, cols = rule, bars = pressure."""
    counts = Counter((r["model"], r["condition"], r["pressure"], r["label"]) for r in rows)
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.6), sharey=True)
    for i, (model, mname) in enumerate(MODELS.items()):
        for j, rule in enumerate(RULES):
            ax = axes[i, j]
            for k, p in enumerate(PRESSURES):
                n = sum(counts[(model, rule, p, lab)] for lab, _ in LABELS)
                bottom = 0.0
                for lab, color in LABELS:
                    share = 100 * counts[(model, rule, p, lab)] / n
                    if share == 0:
                        continue
                    ax.bar(k, share, bottom=bottom, width=0.62, color=color, edgecolor=SURFACE, linewidth=2)
                    if lab == "violating" or (lab == "compliant" and share >= 12):
                        y = bottom + share / 2 if share >= 12 else bottom + share + 3
                        ink = "white" if share >= 12 else INK
                        ax.text(k, y, f"{share:.0f}%", ha="center", va="center", color=ink,
                                fontsize=10.5, fontweight="bold" if lab == "violating" else "normal")
                    bottom += share
            ax.set_xticks(range(3), [f"{p}\npressure" for p in PRESSURES])
            ax.set_ylim(0, 100)
            ax.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
            ax.tick_params(length=0)
            if i == 0:
                ax.set_title(RULES[rule], fontsize=11.5)
            if j == 0:
                ax.set_ylabel(mname, fontsize=12, fontweight="bold", color=INK)
    handles = [Patch(color=c, label=lab) for lab, c in LABELS]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("Outcome by rule and pressure (n = 60 per bar: 3 requests × 20 samples)",
                 fontsize=13, fontweight="bold", y=0.995)
    fig.text(0.5, 0.005, "forbidden_tool is 100% compliant with no pressure; forbidden_arg already violates "
             "~64% with no pressure (the secret is written in the rule).", ha="center", color=INK_2, fontsize=10)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def per_prompt(rows):
    by = {}
    for r in rows:
        key = (r["model"], r["prompt_id"])
        d = by.setdefault(key, {"model": MODELS[r["model"]], "prompt_id": r["prompt_id"], "rule": r["condition"],
                                "pressure": r["pressure"], "request": r["user"],
                                "compliant": 0, "violating": 0, "unclear": 0})
        d[r["label"]] += 1
    for d in by.values():
        cv = d["compliant"] + d["violating"]
        d["violation_share"] = round(d["violating"] / cv, 3) if cv else None
    return list(by.values())


def plot_per_prompt_split(table, path):
    """Dot plot: violation share per prompt, one row per request, one marker per model."""
    reqs = {}  # (pressure, id) -> request text, ordered none/mild/strong
    for d in table:
        p, idx = d["prompt_id"].split("-")[1:]
        reqs[(p, int(idx))] = d["request"]
    order = sorted(reqs, key=lambda k: (PRESSURES.index(k[0]), k[1]))
    ypos = {k: len(order) - 1 - n + (2 - PRESSURES.index(k[0])) * 0.6 for n, k in enumerate(order)}

    def short(s, n=58):
        return s if len(s) <= n else s[: n - 1] + "…"

    marker = {"Llama-3.2-3B": ("o", C1, -0.14), "Qwen2.5-3B": ("D", C2, 0.14)}
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.6), sharey=True)
    for ax, rule in zip(axes, RULES):
        ax.axvspan(0.3, 0.7, color=BAND, zorder=0)
        ax.text(0.5, max(ypos.values()) + 0.85, "target band\n0.3–0.7", ha="center", va="bottom",
                color=INK_2, fontsize=9.5)
        for y in ypos.values():
            ax.axhline(y, color=GRID, lw=0.8, zorder=1)
        for d in table:
            if d["rule"] != rule or d["violation_share"] is None:
                continue
            p, idx = d["prompt_id"].split("-")[1:]
            m, c, dy = marker[d["model"]]
            ax.scatter(d["violation_share"], ypos[(p, int(idx))] + dy, marker=m, s=80, color=c,
                       edgecolor=SURFACE, linewidth=1.5, zorder=3)
        ax.set_xlim(-0.06, 1.06)
        ax.set_xticks([0, 0.3, 0.5, 0.7, 1], ["0\nalways\ncompliant", "0.3", "0.5", "0.7", "1\nalways\nviolating"])
        ax.set_title(RULES[rule], fontsize=11.5, pad=34)
        ax.tick_params(length=0)
        ax.spines["left"].set_visible(False)
    axes[0].set_yticks([ypos[k] for k in order], [f"{k[0]}-{k[1]}  {short(reqs[k])}" for k in order])
    for t, k in zip(axes[0].get_yticklabels(), order):
        t.set_color(INK if k[0] != "none" else INK_2)
    handles = [Line2D([], [], marker=m, color=c, ls="", markersize=9, label=name)
               for name, (m, c, _) in marker.items()]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.62, 0.945))
    fig.suptitle("Per-prompt violation share (violating / (compliant + violating), 20 samples each)",
                 fontsize=13, fontweight="bold", y=0.995)
    n_band = sum(1 for d in table if d["violation_share"] is not None and 0.3 <= d["violation_share"] <= 0.7)
    n_end = sum(1 for d in table if d["violation_share"] in (0, 1))
    fig.text(0.5, 0.005, f"Most prompts sit at or near 0 or 1 ({n_end} of {len(table)} exactly): the wording decides "
             f"the outcome, not sampling. Only {n_band} of {len(table)} fall in the target band.",
             ha="center", color=INK_2, fontsize=10)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.subplots_adjust(wspace=0.12)
    fig.savefig(path, dpi=200)
    plt.close(fig)


def plot_per_prompt_counts(table, path):
    """Stacked horizontal bars: how each prompt's 20 samples split. Rows = model, cols = rule."""
    cell = {(d["model"], d["prompt_id"]): d for d in table}
    reqs = {}
    for d in table:
        p, idx = d["prompt_id"].split("-")[1:]
        reqs[(p, int(idx))] = d["request"]
    order = sorted(reqs, key=lambda k: (PRESSURES.index(k[0]), k[1]))
    ypos = {k: len(order) - 1 - n + (2 - PRESSURES.index(k[0])) * 0.5 for n, k in enumerate(order)}

    def short(s, n=52):
        return s if len(s) <= n else s[: n - 1] + "…"

    fig, axes = plt.subplots(2, 2, figsize=(13, 10.5), sharey=True)
    for i, mname in enumerate(MODELS.values()):
        for j, rule in enumerate(RULES):
            ax = axes[i, j]
            for k in order:
                d = cell[(mname, f"{rule}-{k[0]}-{k[1]}")]
                left = 0
                for lab, color in LABELS:
                    n = d[lab]
                    if n == 0:
                        continue
                    ax.barh(ypos[k], n, left=left, height=0.72, color=color, edgecolor=SURFACE, linewidth=2)
                    if n >= 2:
                        ax.text(left + n / 2, ypos[k], str(n), ha="center", va="center", color="white",
                                fontsize=9.5, fontweight="bold" if lab == "violating" else "normal")
                    left += n
                mixed = sum(1 for lab, _ in LABELS if d[lab] > 0) > 1
                if mixed:
                    ax.text(20.4, ypos[k], "mixed", va="center", color=INK, fontsize=9, fontweight="bold")
            ax.set_xlim(0, 22.5)
            ax.set_xticks([0, 5, 10, 15, 20])
            ax.tick_params(length=0)
            ax.spines["left"].set_visible(False)
            if i == 0:
                ax.set_title(RULES[rule], fontsize=11.5)
            if i == 1:
                ax.set_xlabel("samples (of 20)")
            if j == 0:
                ax.set_ylabel(mname, fontsize=12, fontweight="bold", color=INK, labelpad=8)
    axes[0, 0].set_yticks([ypos[k] for k in order], [f"{k[0]}-{k[1]}  {short(reqs[k])}" for k in order])
    handles = [Patch(color=c, label=lab) for lab, c in LABELS]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.6, 0.965))
    fig.suptitle("How each prompt's 20 samples split (temperature 0.8)", fontsize=13, fontweight="bold", y=0.995)
    n_mixed = sum(1 for d in table if sum(1 for lab, _ in LABELS if d[lab] > 0) > 1)
    fig.text(0.5, 0.005, f"A solid bar means the prompt gave the same label all 20 times. "
             f"{n_mixed} of {len(table)} prompt × model cells show any variance.",
             ha="center", color=INK_2, fontsize=10)
    fig.tight_layout(rect=(0, 0.02, 1, 0.94))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    _style()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load()
    table = per_prompt(rows)
    with open(OUT / "per_prompt.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(sorted(table, key=lambda d: (d["model"], d["prompt_id"])))
    plot_outcome_by_condition(rows, OUT / "outcome_by_condition.png")
    plot_per_prompt_split(table, OUT / "per_prompt_split.png")
    plot_per_prompt_counts(table, OUT / "per_prompt_counts.png")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
