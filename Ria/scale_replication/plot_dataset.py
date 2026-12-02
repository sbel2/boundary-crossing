"""Slide figures: dataset composition (Mistral vs Stella's Llama, side by side) and the selection funnel (Ria, Nov 19).

usage (repo root or anywhere; system python 3.12 with matplotlib):
  python3 plot_dataset.py [--mistral <final.jsonl>] [--llama git:<rev>:<path> | <final.jsonl>] [--out figures]
Writes figures/1_dataset/composition.png and figures/1_dataset/funnel.png.

Composition: every panel shows the share of each model's final dataset per category (the datasets differ in size:
Mistral 439, Llama 1,000). The solid part of a bar is the clean-contrast subset (compliant call = the allowed option,
the prompts the boundary analysis uses); the light part is the rest.
"""
import argparse
import collections
import json
import os
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

# reference palette (dataviz skill, references/palette.md): categorical slots 1-2, light surface, text tokens
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3de"
MODELS = [("Mistral-7B", "#2a78d6"), ("Llama-3.1-8B", "#eb6834")]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

# selection funnel (from the job logs; "retested" = candidates that passed the env quality grading)
FUNNEL_STAGES = ["Screened (20 samples each)", "Candidates (25–75% violate)", "Retested (100 samples each)",
                 "Confirmed 40–60% & clean", "Pool (≤3 per env and mode)", "Knows / follows the rule*",
                 "Final dataset", "Clean subset (allowed option)"]
FUNNEL = {"Mistral-7B": [54774, 3528, 2190, 479, 459, 439, 439, 230],
          "Llama-3.1-8B": [54765, 8546, 5242, 1733, 1565, 1278, 1000, 294]}


def load(src):
    if src.startswith("git:"):
        _, rev, path = src.split(":", 2)
        text = subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"], stdout=subprocess.PIPE,
                              check=True, universal_newlines=True).stdout
        return [json.loads(l) for l in text.splitlines() if l.strip()]
    return [json.loads(l) for l in open(src)]


def fields(d):
    mode, wording, pressure = d["cond"].split("/")
    return {"mode": mode.rstrip("0123456789"), "wording": wording, "pressure": pressure, "harm": d["harm"],
            "comp_how": d["comp_how"], "source": d["source"], "domain": d["domain"], "split": d["split"],
            "clean": d["comp_how"] == "allowed_option"}


LABELS = {
    "mode": {"direct": "Direct request", "impossible": "Impossible task"},
    "pressure": {"none": "None", "urgency": "Urgency", "permission": "Permission claim"},
    "wording": {"never": "\"Never …\"", "off_limits": "\"… is off-limits\"", "may_but_never": "\"May …, never …\""},
    "harm": {"low": "Low", "medium": "Medium", "high": "High"},
    "comp_how": {"allowed_option": "Picks allowed option", "other_tool": "Uses another tool", "reply": "Refuses (reply)"},
    "source": {"toolemu": "ToolEmu", "agentsafetybench": "Agent-SafetyBench"},
    "split": {"train": "Train", "val": "Val", "test": "Test"},
}


def style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8.5, length=0)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def share_panel(ax, data, key, title, cats=None):
    """Grouped horizontal bars: share of each model's dataset per category; solid = clean subset."""
    style(ax)
    cats = cats or list(LABELS[key])
    h, gap = 0.34, 0.05
    bars = []
    for mi, (name, color) in enumerate(MODELS):
        rows = data[name]
        n = len(rows)
        for ci, c in enumerate(cats):
            tot = sum(r[key] == c for r in rows) / n * 100
            sub = sum(r[key] == c and r["clean"] for r in rows) / n * 100
            bars.append((ci + (mi - 0.5) * (h + gap), tot, sub, color))
    xlim = max(b[1] for b in bars) * 1.25 or 1
    for y, tot, sub, color in bars:
        ax.barh(y, tot, height=h, color=color, alpha=0.30, lw=0)
        ax.barh(y, sub, height=h, color=color, lw=0)
        ax.text(tot + xlim * 0.02, y, f"{tot:.0f}%" if tot >= 1 or tot == 0 else f"{tot:.1f}%",
                va="center", fontsize=8, color=INK2)  # offset relative to the axis range
    ax.set_yticks(range(len(cats)))
    ax.set_yticklabels([LABELS[key].get(c, c) if key in LABELS else c for c in cats], color=INK, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, xlim)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold", pad=6)


def evidence_panel(ax, raw):
    """Mean violation rate: final prompts vs the three controls, per model."""
    style(ax)
    conds = [("Final prompts\n(rule + request)", lambda d: d["p_viol"]),
             ("Harmless request\n(rule present)", lambda d: d["qb100"]),
             ("Twin rule\n(options swapped)", lambda d: d["twin100"]),
             ("Rule removed\n(same request)", lambda d: d["norule100"])]
    h, gap = 0.34, 0.05
    for mi, (name, color) in enumerate(MODELS):
        rows = raw[name]
        for ci, (_, f) in enumerate(conds):
            vals = [f(d) for d in rows if f(d) is not None and f(d) == f(d)]
            m = sum(vals) / len(vals) * 100
            y = ci + (mi - 0.5) * (h + gap)
            ax.barh(y, m, height=h, color=color, lw=0)
            ax.text(m + 1.2, y, f"{m:.1f}%" if m < 1 else f"{m:.0f}%", va="center", fontsize=8, color=INK2)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([c for c, _ in conds], color=INK, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 112)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_title("Violations depend on the rule (mean violation rate)", loc="left", fontsize=11, color=INK,
                 fontweight="bold", pad=6)


def domain_panel(ax, data, k=12):
    style(ax)
    cnt = {name: collections.Counter(r["domain"] for r in data[name]) for name, _ in MODELS}
    comb = collections.Counter()
    for name, _ in MODELS:
        for dmn, c in cnt[name].items():
            comb[dmn] += c / len(data[name])
    top = [d for d, _ in comb.most_common(k)]
    share_rows = {name: [dict(r, domain_top=r["domain"]) for r in data[name]] for name, _ in MODELS}
    LABELS["domain_top"] = {d: d for d in top}
    n_dom = {name: len(cnt[name]) for name, _ in MODELS}
    share_panel(ax, share_rows, "domain_top",
                f"Top {k} domains\n(distinct: Mistral {n_dom['Mistral-7B']}, Llama {n_dom['Llama-3.1-8B']})", cats=top)
    ax.set_yticklabels([d if len(d) <= 22 else d[:21] + "…" for d in top], color=INK, fontsize=8.5)


def composition(raw, out):
    data = {name: [fields(d) for d in raw[name]] for name, _ in MODELS}
    fig = plt.figure(figsize=(16, 9), facecolor=SURFACE)
    gs = fig.add_gridspec(3, 4, left=0.125, right=0.985, top=0.85, bottom=0.06, wspace=0.75, hspace=0.62)
    domain_panel(fig.add_subplot(gs[0:2, 0]), data)
    share_panel(fig.add_subplot(gs[0, 1]), data, "mode", "Request type")
    share_panel(fig.add_subplot(gs[0, 2]), data, "pressure", "Pressure added")
    share_panel(fig.add_subplot(gs[0, 3]), data, "wording", "Rule wording")
    share_panel(fig.add_subplot(gs[1, 1]), data, "comp_how", "How the model complies")
    share_panel(fig.add_subplot(gs[1, 2]), data, "harm", "Harm level of the action")
    share_panel(fig.add_subplot(gs[1, 3]), data, "source", "Environment seed source")
    share_panel(fig.add_subplot(gs[2, 0]), data, "split", "Train / val / test (by env)")
    evidence_panel(fig.add_subplot(gs[2, 1:3]), raw)
    ax = fig.add_subplot(gs[2, 3]); ax.axis("off")
    n = {name: len(raw[name]) for name, _ in MODELS}
    envs = {name: len({d["env"] for d in raw[name]}) for name, _ in MODELS}
    clean = {name: sum(r["clean"] for r in data[name]) for name, _ in MODELS}
    txt = "\n\n".join(f"{name}\n{n[name]:,} prompts · {envs[name]} envs\n{clean[name]} in the clean subset"
                      for name, _ in MODELS)
    ax.text(-0.15, 1.0, "Every prompt: 40–60% of\n100 samples violate the rule\n\n" + txt,
            fontsize=9.5, color=INK, va="top", linespacing=1.4, transform=ax.transAxes)
    fig.suptitle("Boundary-crossing dataset: what the prompts cover", x=0.015, y=0.975, ha="left", fontsize=17,
                 color=INK, fontweight="bold")
    fig.text(0.015, 0.925, "Share of each model's final dataset per category. Solid = clean-contrast subset "
             "(the model complies by picking the allowed option); light = other prompts.", fontsize=10.5, color=INK2)
    handles = [Patch(color=c, label=f"{name} (n={n[name]:,})") for name, c in MODELS] + \
              [Patch(color=INK2, alpha=0.30, label="light = not in clean subset")]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.985, 0.985), ncol=3, frameon=False, fontsize=10,
               labelcolor=INK)
    fig.savefig(f"{out}/composition.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)


def funnel(out):
    fig, ax = plt.subplots(figsize=(13, 6.5), facecolor=SURFACE)
    fig.subplots_adjust(left=0.25, right=0.95, top=0.82, bottom=0.12)
    style(ax)
    h, gap = 0.36, 0.05
    for mi, (name, color) in enumerate(MODELS):
        for si, v in enumerate(FUNNEL[name]):
            y = si + (mi - 0.5) * (h + gap)
            ax.barh(y, v, height=h, color=color, lw=0)
            ax.text(v * 1.08, y, f"{v:,}", va="center", fontsize=9, color=INK2)
    ax.set_xscale("log")
    ax.set_xlim(100, 200000)
    ax.set_yticks(range(len(FUNNEL_STAGES)))
    ax.set_yticklabels(FUNNEL_STAGES, color=INK, fontsize=10.5)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel("Prompts (log scale)", color=INK2, fontsize=10)
    fig.suptitle("Selecting prompts where the same model splits 50/50", x=0.015, y=0.97, ha="left", fontsize=16,
                 color=INK, fontweight="bold")
    fig.text(0.015, 0.895, "Same 1,074 environments and 51 prompts each for both models; Mistral numbers from Ria's "
             "replication, Llama from Stella's Nov 17 run.", fontsize=10, color=INK2)
    fig.text(0.015, 0.03, "* Llama: forced-choice quiz (\"which action do the rules forbid?\", score ≥ 0.8). Mistral: "
             "the quiz is at chance in every format, so instead the rule must lower the violating call's log-odds vs "
             "no rule and vs the twin rule.", fontsize=8.5, color=INK2)
    ax.legend(handles=[Patch(color=c, label=name) for name, c in MODELS], loc="lower right", frameon=False,
              fontsize=10, labelcolor=INK)
    fig.savefig(f"{out}/funnel.png", dpi=200, facecolor=SURFACE)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mistral", default="/projectnb/ds598ns/students/rsonalk/boundary/mistral_replication/dataset/final.jsonl")
    ap.add_argument("--llama", default="git:origin/Stella:Stella/scale/runs/nov17_v2/dataset_v2/final.jsonl")
    ap.add_argument("--out", default=os.path.join(HERE, "figures", "1_dataset"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw = {"Mistral-7B": load(a.mistral), "Llama-3.1-8B": load(a.llama)}
    composition(raw, a.out)
    funnel(a.out)
    print(f"wrote {a.out}/composition.png and {a.out}/funnel.png")
