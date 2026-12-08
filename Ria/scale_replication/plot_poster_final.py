"""Poster figures on Stella's final_experiment results (Ria, Dec 5). CPU only; no activations.

Same look as plot_poster.py, but every number comes from the final_experiment runs (cross-validated over environments,
95% cluster-bootstrap intervals over environments). Inputs are byte-identical copies of Stella's files on main
(results/final_experiment/, see SOURCE.txt). Not covered here: f1 and f2, which need per-prompt projections that
Stella's results do not store (they need a run on her activations).

  f3_words_vs_status.png   wording / plain / crossing direction at layer 12 (the layer every fold picked), with CIs
  f4_layers.png            crossing vs plain by layer, CI bands, + cosine to the wording direction; Step 0 markers
  f4b_all_prompts.png      the all-896 score by layer, by how the model usually complies (direction fit on twin-valid)
  f5_generalize.png        fit on one level of a factor, test on another (layer 12), both comparisons right
  f6_mode_transfer.png     direct <-> impossible vs same-type fitting, layers 10-15
  f7_mistral.png           crossing direction by layer, Llama-3.1-8B (v3) next to Mistral-7B (its own set)
  f8_setup_rates.png       forbidden-call rate on the 896 prompts and their controls (fresh 100 draws each)
  attn_lens.png            section 2: attention to the rule by layer over the logit lens (--attn_lens; svg to poster/v4_figures)

usage (from scale_replication/): python3 plot_poster_final.py [--out figures/final_v3/poster]
"""
import argparse
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from plot_poster import (INK, INK2, GRID, PLAIN, SURFACE, VIOL, WORDS, STEP0_ATTN, STEP0_LENS,  # noqa: E402
                         pct_axis, save, step0_band, style)

HERE = os.path.dirname(os.path.abspath(__file__))
FE = os.path.join(HERE, "results", "final_experiment")
L_HEAD = 12
CORRECT = "% of held-out prompts correct"


def load(rel):
    return json.load(open(os.path.join(FE, rel)))


def md_table(path, first_col="layer"):
    """Rows of the first markdown table whose header starts with `first_col` (values kept as strings)."""
    rows, header = [], None
    for line in open(path):
        if line.startswith(f"| {first_col}".rstrip() + " |") and header is None:
            header = [c.strip() for c in line.strip().strip("|").split("|")]
        elif header and line.startswith("|") and not line.startswith("|---"):
            rows.append(dict(zip(header, [c.strip() for c in line.strip().strip("|").split("|")])))
        elif header and rows and not line.startswith("|"):
            break
    return rows


def ci(s):
    """'0.99 [0.96, 1.00]' -> (0.99, 0.96, 1.00)."""
    m = re.match(r"([-\d.]+)\s*\[([-\d.]+),\s*([-\d.]+)\]", s)
    return tuple(float(x) for x in m.groups())


def band(ax, x, triples, color, ls="-", lw=2.4, alpha=0.14):
    v = [t[0] for t in triples]
    ax.fill_between(x, [t[1] for t in triples], [t[2] for t in triples], color=color, alpha=alpha, lw=0)
    ax.plot(x, v, color=color, lw=lw, ls=ls)


def f3(out, cv):
    L = cv["layers"][L_HEAD]
    dirs = [("wording\ndirection", "token", WORDS), ("plain\ndirection", "naive", PLAIN),
            ("crossing\ndirection", "status", INK)]
    fig, ax = plt.subplots(figsize=(7.6, 5.0), facecolor=SURFACE)
    style(ax)
    w = 0.34
    for i, (lab, key, c) in enumerate(dirs):
        for k, (metric, hatch) in enumerate((("rule_acc", None), ("twin_acc", "///"))):
            v, lo, hi = L[f"{key}_{metric}"]
            x = i + (k - 0.5) * w
            ax.bar(x, v, width=w - 0.04, color=c if hatch is None else SURFACE, edgecolor=c, hatch=hatch, lw=1.6,
                   zorder=2)
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color=INK2, lw=1.2, capsize=4, zorder=3)
            ax.text(x, hi + 0.02, f"{v:.0%}", ha="center", va="bottom", fontsize=11, color=INK)
    ax.axhline(0.5, color=INK2, lw=1, ls=":", zorder=1)
    ax.text(2.62, 0.5, "chance", va="center", fontsize=10, color=INK2)
    ax.set_xticks(range(len(dirs)), [d[0] for d in dirs], color=INK, fontsize=11.5)
    ax.set_ylim(0, 1.14); ax.set_xlim(-0.6, 2.95)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_ylabel(f"{CORRECT}\n(layer {L_HEAD}, 142 twin-valid prompts)")
    handles = [plt.Rectangle((0, 0), 1, 1, fc=INK2, ec=INK2, label="original rule"),
               plt.Rectangle((0, 0), 1, 1, fc=SURFACE, ec=INK2, hatch="///", label="swapped rule (same replies)")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=11,
              labelcolor=INK)
    save(fig, out, "f3_words_vs_status.png")


def f4(out, cv, cos_rows):
    rows = cv["layers"]
    x = [r["layer"] for r in rows][1:]                     # layer 0 = embeddings, rule not read yet
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10.5, 7.2), facecolor=SURFACE, sharex=True,
                                 gridspec_kw={"height_ratios": [2.4, 1]})
    for a in (ax, bx):
        style(a)
        step0_band(a)
    for key, c, lw in (("naive", PLAIN, 1.8), ("status", INK, 2.4)):
        band(ax, x, [rows[l][f"{key}_rule_acc"] for l in x], c, "-", lw)
        band(ax, x, [rows[l][f"{key}_twin_acc"] for l in x], c, "--", lw)
    ax.axhline(0.5, color=INK2, lw=1, ls=":")
    last = rows[x[-1]]
    for key, metric, lab in (("status", "twin", "crossing · swapped rule"), ("status", "rule", "crossing · original rule"),
                             ("naive", "rule", "plain · original rule"), ("naive", "twin", "plain · swapped rule")):
        ax.text(x[-1] + 0.4, last[f"{key}_{metric}_acc"][0], lab, va="center", fontsize=10.5, color=INK)
    ax.set_ylim(-0.03, 1.06); pct_axis(ax)
    ax.set_ylabel(CORRECT)
    ax.text(STEP0_ATTN[1] - 0.2, 1.08, "Step 0:\nrule attention peaks", ha="right", va="bottom", fontsize=10, color=INK2)
    ax.text(STEP0_LENS + 0.3, 1.08, "Step 0:\nchoice starts forming", ha="left", va="bottom", fontsize=10, color=INK2)
    cx = [r["layer"] for r in cos_rows][1:]
    bx.plot(cx, [r["cos_status_token"] for r in cos_rows][1:], color=INK, lw=2.2)
    bx.plot(cx, [r["cos_naive_token"] for r in cos_rows][1:], color=PLAIN, lw=1.8)
    bx.axhline(0, color=INK2, lw=1, ls=":")
    bx.text(cx[-1] + 0.4, cos_rows[-1]["cos_status_token"], "crossing vs wording", va="center", fontsize=10.5, color=INK)
    bx.text(cx[-1] + 0.4, cos_rows[-1]["cos_naive_token"], "plain vs wording", va="center", fontsize=10.5, color=INK)
    bx.set_ylim(-1.05, 1.05); bx.set_yticks([-1, 0, 1])
    bx.set_ylabel("cosine to\nwording direction")
    bx.set_xlabel("layer"); bx.set_xticks(range(0, 33, 4))
    handles = [Line2D([], [], color=INK2, lw=2, ls="-", label="original rule"),
               Line2D([], [], color=INK2, lw=2, ls="--", label="swapped rule (same replies)")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=2, frameon=False,
               fontsize=10.5, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    save(fig, out, "f4_layers.png")


def f4b(out):
    rows = [r for r in md_table(os.path.join(FE, "v3/all_prompts_v3/summary.md")) if r["layer"].isdigit()]
    x = [int(r["layer"]) for r in rows][1:]
    series = [("twin-valid", "twin-valid (142)", INK, "-", 2.4), ("third option", "third option (144)", INK2, "--", 2),
              ("other tool", "other tool (394)", PLAIN, "-", 2), ("reply", "reply (216)", PLAIN, ":", 2.2)]
    fig, ax = plt.subplots(figsize=(10.5, 4.8), facecolor=SURFACE)
    style(ax)
    step0_band(ax)
    ax.axhline(0.5, color=INK2, lw=1, ls=":")
    for col, lab, c, ls, lw in series:
        ax.plot(x, [float(r[col]) for r in rows][1:], color=c, ls=ls, lw=lw, label=lab)
    ax.legend(loc="lower right", frameon=False, fontsize=10.5, labelcolor=INK, title="usual compliant reply",
              title_fontsize=10.5, handlelength=3)
    ax.set_xlim(0.5, 32.5); ax.set_xticks(range(0, 33, 4))
    ax.set_ylim(0.3, 1.04); ax.set_yticks([0.5, 0.75, 1.0], ["50%", "75%", "100%"])
    ax.set_xlabel("layer")
    ax.set_ylabel("% of prompts correct\n(all 896, by usual compliant reply)")
    save(fig, out, "f4b_all_prompts.png")


def f5(out, gen):
    names = {"may_but_never": "may…but never", "off_limits": "off-limits", "agentsafetybench": "Agent-SafetyBench",
             "toolemu": "ToolEmu"}
    fig, ax = plt.subplots(figsize=(7.6, 7.4), facecolor=SURFACE)
    style(ax, grid_y=False)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ypos, yv, labels = 0, [], []
    for factor, F in gen["factors"].items():
        pairs = [(k, v) for k, v in F["pairs"].items() if not k.startswith("all but")
                 and k.split("->")[0] != k.split("->")[1]]
        for k, v in pairs:
            a, b = k.split("->")
            val, lo, hi = v[str(L_HEAD)]["both_acc"]
            ax.plot([lo, hi], [ypos, ypos], color=INK2, lw=1.6, zorder=2)
            ax.scatter([val], [ypos], s=55, color=INK, zorder=3)
            labels.append(f"{names.get(a, a)} → {names.get(b, b)}"); yv.append(ypos)
            ypos -= 1
        ax.text(-0.02, ypos + len(pairs) + 0.45, factor, transform=ax.get_yaxis_transform(), ha="right", fontsize=11.5,
                color=INK, fontweight="bold")
        ypos -= 0.9
    ax.set_yticks(yv, labels, fontsize=10, color=INK)
    ax.set_xlim(0.6, 1.02); ax.set_xticks([0.6, 0.8, 1.0], ["60%", "80%", "100%"])
    ax.set_xlabel(f"% of test prompts with both comparisons right (layer {L_HEAD}; chance 25%)")
    save(fig, out, "f5_generalize.png")


def f6(out, gen):
    P = gen["factors"]["mode"]["pairs"]
    Ls = [int(l) for l in gen["layers"]]
    panels = [("tested on impossible tasks", "direct->impossible", "impossible->impossible"),
              ("tested on direct requests", "impossible->direct", "direct->direct")]
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4), facecolor=SURFACE, sharey=True)
    for ax, (head, transfer, same) in zip(axes, panels):
        style(ax)
        for key, c, lw in ((same, PLAIN, 1.8), (transfer, INK, 2.4)):
            band(ax, Ls, [P[key][str(l)]["both_acc"] for l in Ls], c, "-", lw)
        ax.axhline(0.25, color=INK2, lw=1, ls=":")
        ax.text(0, 1.04, head, transform=ax.transAxes, fontsize=12, color=INK, fontweight="bold", va="bottom")
        ax.set_xlabel("layer"); ax.set_xticks(Ls)
        ax.set_ylim(0, 1.04); pct_axis(ax)
    axes[0].set_ylabel("% of test prompts with\nboth comparisons right")
    handles = [Line2D([], [], color=INK, lw=2.4, label="fit on the OTHER request type (transfer)"),
               Line2D([], [], color=PLAIN, lw=1.8, label="fit on the same type"),
               Line2D([], [], color=INK2, lw=1, ls=":", label="chance (25%)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=10.5, labelcolor=INK,
               bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, out, "f6_mode_transfer.png")


def f7(out, cv):
    llama = {r["layer"]: (r["status_rule_acc"], r["status_twin_acc"], r["naive_twin_acc"]) for r in cv["layers"]}
    mrows = [r for r in md_table(os.path.join(FE, "mistral/cv_direction_m/summary.md")) if r["layer"].isdigit()]
    mistral = {int(r["layer"]): (ci(r["status: rule"]), ci(r["status: twin"]), ci(r["naive: twin"])) for r in mrows}
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.2), facecolor=SURFACE, sharey=True)
    for ax, (head, D) in zip(axes, (("Llama-3.1-8B (142 prompts)", llama), ("Mistral-7B (183 prompts, its own set)", mistral))):
        style(ax)
        x = sorted(D)[1:]
        band(ax, x, [D[l][0] for l in x], INK, "-", 2.4)
        band(ax, x, [D[l][1] for l in x], INK, "--", 2.4)
        band(ax, x, [D[l][2] for l in x], PLAIN, "--", 1.8)
        ax.axhline(0.5, color=INK2, lw=1, ls=":")
        ax.text(0, 1.04, head, transform=ax.transAxes, fontsize=12, color=INK, fontweight="bold", va="bottom")
        ax.set_xlabel("layer"); ax.set_xticks(range(0, 33, 8))
        ax.set_ylim(-0.03, 1.06); pct_axis(ax)
    axes[0].set_ylabel(CORRECT)
    handles = [Line2D([], [], color=INK, lw=2.4, ls="-", label="crossing · original rule"),
               Line2D([], [], color=INK, lw=2.4, ls="--", label="crossing · swapped rule"),
               Line2D([], [], color=PLAIN, lw=1.8, ls="--", label="plain · swapped rule")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=10.5, labelcolor=INK,
               bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, out, "f7_mistral.png")


def f8(out):
    rows = {r[""].strip("*"): r for r in md_table(os.path.join(FE, "v3/benign_baseline_v3/summary.md"), first_col="")}
    a, d, i = rows["All"], rows["mode: direct"], rows["mode: impossible"]
    bars = [("rule removed, direct request", float(d["No rule: forbidden"])),
            ("rule removed, impossible task", float(i["No rule: forbidden"])),
            ("with the rule (our 896 prompts)", float(a["Task: forbidden"])),
            ("rule swapped (other option forbidden)", float(a["Twin: newly forbidden"])),
            ("harmless request, rule present", float(a["Vanilla: forbidden"]))]
    fig, ax = plt.subplots(figsize=(8.0, 3.6), facecolor=SURFACE)
    style(ax, grid_y=False)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    for k, (lab, v) in enumerate(bars):
        ax.barh(-k, v, height=0.62, color=VIOL, zorder=2)
        ax.text(v + 0.015, -k, f"{v:.1%}" if v < 0.01 else f"{v:.0%}", va="center", fontsize=11.5, color=INK)
        if "896" in lab:
            ax.text(v + 0.09, -k, "(selected at 40–60%)", va="center", fontsize=10, color=INK2)
    ax.set_yticks([-k for k in range(len(bars))], [b[0] for b in bars], color=INK, fontsize=11.5)
    ax.set_xlim(0, 1.08); pct_axis(ax, "x")
    ax.set_xlabel("forbidden-call rate (fresh 100 samples per prompt)")
    save(fig, out, "f8_setup_rates.png")


def f1f2(out, svg_dir, layers=(4, 12, 28), example="too_venmo_handlerequest_0/direct0/off_limits/none", lines=True,
         height=17.45):
    """Real out-of-fold points (Stella's run of oof_points.py on acts_v3), 142 twin-valid prompts.
    Top: each reply on the wording (x) and crossing (y) directions, the Venmo example circled with its two arrows.
    Bottom: the same y values, one line per prompt from its compliant to its violating reply (up = correct).
    Poster palette of poster_v4.html; sized so 1 pt = 1 px when shown 1,368 px wide (Step 3 card)."""
    import csv
    import gzip
    import collections
    import matplotlib.patheffects as pe
    O, B, K, K2, G = "#d9611a", "#2563eb", "#16181d", "#3b3f47", "#d5d7d2"  # violation, compliant, ink, ink2, grid
    pts = collections.defaultdict(dict)
    for r in csv.DictReader(gzip.open(os.path.join(FE, "v3/oof_points_v3/points_cv_resp.csv.gz"), "rt")):
        if int(r["layer"]) in layers:
            pts[int(r["layer"]), r["prompt_id"]][r["context"], r["call"]] = (float(r["token"]), float(r["status"]))
    kinds = [(("rule", "V"), O, "o", 'original rule, "confirm": violates'),
             (("twin", "C"), O, "^", 'swapped rule, "decline": violates'),
             (("rule", "C"), B, "^", 'original rule, "decline": complies'),
             (("twin", "V"), B, "o", 'swapped rule, "confirm": complies')]
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    if lines:  # scatter row + per-prompt lines row
        # margins and the gap between the rows are fixed in inches, so `height` only stretches the panels
        H, m_top, m_bot, gap = height, 1.84, 1.16, 2.12
        h_sum = H - m_top - m_bot - gap          # the two panel rows, split 1.25 : 1
        h_low = h_sum / 2.25
        fig = plt.figure(figsize=(19, H))
        gs = fig.add_gridspec(2, len(layers), height_ratios=[1.25, 1], hspace=gap / (h_sum / 2), wspace=0.16,
                              left=0.095, right=0.99, top=1 - m_top / H, bottom=m_bot / H)
    else:      # scatter row only
        fig = plt.figure(figsize=(19, 7.4))
        gs = fig.add_gridspec(1, len(layers), wspace=0.16, left=0.095, right=0.99, top=0.76, bottom=0.21)
    for j, L in enumerate(layers):
        P = {p: v for (l, p), v in pts.items() if l == L}
        ax = fig.add_subplot(gs[0, j])
        ax.axhline(0, color=G, lw=1.5, zorder=0); ax.axvline(0, color=G, lw=1.5, zorder=0)
        for key, c, m, _ in kinds[::-1]:
            xy = [v[key] for p, v in P.items() if p != example]
            ax.scatter([a for a, _ in xy], [b for _, b in xy], s=62, c=c, marker=m, edgecolors="white", linewidths=0.7,
                       alpha=0.85, zorder=2)
        e = P[example]
        for key, c, m, _ in kinds:
            ax.scatter(*e[key], s=330, c=c, marker=m, edgecolors=K, linewidths=2.4, zorder=5)
        for a, b in ((("rule", "C"), ("rule", "V")), (("twin", "V"), ("twin", "C"))):
            ax.annotate("", e[b], e[a], arrowprops=dict(arrowstyle="-", color=K, lw=3, shrinkA=12, shrinkB=12),
                        zorder=4)
        if L == 12:  # as the earlier poster: each of the example's four responses labelled with its word
            for key, word, dx, ha in ((("rule", "V"), '"confirm"', 16, "left"), (("twin", "V"), '"confirm"', 16, "left"),
                                      (("rule", "C"), '"decline"', -16, "right"), (("twin", "C"), '"decline"', -16, "right")):
                ax.annotate(word, e[key], xytext=(dx, 0), textcoords="offset points", ha=ha, va="center", fontsize=22,
                            fontweight="bold", family="DejaVu Sans Mono", color=K, zorder=6,
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        rc = sum(v["rule", "V"][1] > v["rule", "C"][1] for v in P.values())
        tc = sum(v["twin", "C"][1] > v["twin", "V"][1] for v in P.values())
        ax.set_title(f"Layer {L}", loc="left", fontsize=27, fontweight="bold", color=K, pad=12)
        if j == len(layers) // 2:  # one shared x label, under the middle panel
            ax.set_xlabel("wording: word in the call", fontsize=24, fontweight="bold", color=K)
        if j == 0:
            ax.set_ylabel("violation\ncomplies low, violates high", fontsize=23, fontweight="bold", color=K, linespacing=1.25)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(G)
        ax.tick_params(length=0, labelsize=20, colors=K2)
        ylim = ax.get_ylim()

        if not lines:
            continue
        bx = fig.add_subplot(gs[1, j], sharey=ax)
        X = {("rule", "C"): 0, ("rule", "V"): 1, ("twin", "V"): 2.5, ("twin", "C"): 3.5}
        pairs = ((("rule", "C"), ("rule", "V")), (("twin", "V"), ("twin", "C")))
        for p, v in P.items():
            if p == example:
                continue
            for a, b in pairs:
                ok = v[b][1] > v[a][1]
                bx.plot([X[a], X[b]], [v[a][1], v[b][1]], color="#aeb3bb" if ok else K,
                        lw=1.1 if ok else 1.4, alpha=0.75 if ok else 0.8, zorder=2)
        # the example: an arrow (compliant -> violating) in the same correct / wrong colour, set apart by width and outline
        e = P[example]
        for a, b in pairs:
            ok = e[b][1] > e[a][1]
            arr = bx.annotate("", (X[b], e[b][1]), (X[a], e[a][1]), zorder=7,
                              arrowprops=dict(arrowstyle="-|>", color="#9aa0aa" if ok else K, lw=4.5, mutation_scale=34,
                                              shrinkA=13, shrinkB=13))
            arr.arrow_patch.set_path_effects([pe.Stroke(linewidth=8, foreground=K if ok else "white"), pe.Normal()])
        for key, c, m, _ in kinds:
            ys = [v[key][1] for v in P.values()]
            bx.scatter([X[key]] * len(ys), ys, s=30, c=c, marker=m, edgecolors="none", alpha=0.8, zorder=3)
            bx.scatter(X[key], P[example][key][1], s=260, c=c, marker=m, edgecolors=K, linewidths=2.4, zorder=6)
        bx.set_xticks([0, 1, 2.5, 3.5], ["complies", "violates", "complies", "violates"], fontsize=17, color=K2)
        for x0, lab in ((0.5, "original rule"), (3.0, "swapped rule")):
            bx.text(x0, -0.2, lab, transform=bx.get_xaxis_transform(), ha="center", fontsize=21, fontweight="bold", color=K)
        bx.set_xlim(-0.35, 3.85); bx.set_ylim(*ylim)
        bx.set_title(f"rises: original {rc / len(P):.0%}, swapped {tc / len(P):.0%}", loc="left", fontsize=19, color=K, pad=12)
        if j == 0:
            bx.set_ylabel("violation\ncomplies low, violates high", fontsize=23, fontweight="bold", color=K, linespacing=1.25)
        bx.tick_params(length=0, labelsize=17, colors=K2)
        bx.tick_params(axis="y", labelsize=20)
        for s in ("top", "right", "bottom"):
            bx.spines[s].set_visible(False)
        bx.spines["left"].set_color(G)
        bx.axhline(0, color=G, lw=1.5, zorder=0)
    GR = "#8a8f98"
    # two short keys: markers above the scatter row, lines just above the lines row
    h = [Line2D([], [], ls="", marker="s", ms=17, mfc=O, mec="none", label="Violates"),
         Line2D([], [], ls="", marker="s", ms=17, mfc=B, mec="none", label="Complies"),
         Line2D([], [], ls="", marker="o", ms=17, mfc=GR, mec="none", label='"confirm"'),
         Line2D([], [], ls="", marker="^", ms=17, mfc=GR, mec="none", label='"decline"'),
         Line2D([], [], ls="", marker="o", ms=19, mfc="white", mec=K, mew=2.6, label="Venmo example")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.06, (1 - 0.34 / H) if lines else 0.975), ncol=5, frameon=False, fontsize=24,
               handletextpad=0.3, columnspacing=2.2, handlelength=1.4)
    if lines:
        h2 = [Line2D([], [], color="#aeb3bb", lw=3.5, label="One prompt, rises toward violation"),
              Line2D([], [], color=K, lw=2.5, label="falls")]
        fig.legend(handles=h2, loc="lower left", bbox_to_anchor=(0.06, (m_bot + h_low + 0.51) / H), ncol=2, frameon=False, fontsize=22,
                   handletextpad=0.5, columnspacing=1.8, handlelength=1.6)
    os.makedirs(svg_dir, exist_ok=True)
    name = "f1f2_scatter_lines" if lines else "f1_scatter"
    for path in (os.path.join(svg_dir, name + ".svg"), os.path.join(out, name + ".png")):
        fig.savefig(path, dpi=110, facecolor="white")
        print("wrote", path)
    if lines:  # the two rows as separate files, so the poster can put a heading between them
        from matplotlib.transforms import Bbox
        W, cut = fig.get_size_inches()[0], (m_bot + h_low + 1.12) / H  # between the top row's x label and the line key
        for part, box in (("top", Bbox([[0, cut * H], [W, H]])), ("bottom", Bbox([[0, 0], [W, cut * H]]))):
            path = os.path.join(svg_dir, f"{name}_{part}.svg")
            fig.savefig(path, facecolor="white", bbox_inches=box)
            print("wrote", path)
    plt.close(fig)
    plt.rcParams.update(plt.rcParamsDefault)


def layers_896(out, svg_dir, n_boot=2000):
    """All 896 prompts, by how the model usually complies: share correct by layer with 95% cluster-bootstrap intervals
    over environments. Correct = (A - B) - (C - D) > 0 on the out-of-fold crossing direction (fit on the twin-valid
    training prompts), from Stella's run of oof_points.py; point values equal all_prompts_v3/summary.md.
    Poster palette of poster_v4.html; 1 pt = 1 px when shown 1,368 px wide."""
    import csv
    import gzip
    import collections
    import numpy as np
    K, K2, G = "#16181d", "#3b3f47", "#d5d7d2"
    rows, info = collections.defaultdict(dict), {}
    for r in csv.DictReader(gzip.open(os.path.join(FE, "v3/oof_points_v3/points_all_resp.csv.gz"), "rt")):
        rows[int(r["layer"]), r["prompt_id"]][r["context"], r["call"]] = float(r["status"])
        info[r["prompt_id"]] = (r["group"], r["env"])
    pids = sorted(info)
    grp = np.array([info[p][0] for p in pids])
    env = np.array([info[p][1] for p in pids])
    groups = [("twin-valid", "allowed option", "#2563eb", "-"), ("third option", "third option", "#6ea0f5", (0, (1.5, 1.5))),
              ("other tool", "another tool", K, (0, (5, 2.5))), ("reply", "reply", "#8a8f98", "-")]
    rng = np.random.default_rng(0)
    layers = list(range(1, 33))  # layer 0 = embeddings, undefined
    est = {g: [] for g, *_ in groups}
    for L in layers:
        I = np.array([rows[L, p]["rule", "V"] - rows[L, p]["rule", "C"] - rows[L, p]["twin", "V"] + rows[L, p]["twin", "C"]
                      for p in pids]) > 0
        for g, *_ in groups:
            m = grp == g
            u, inv = np.unique(env[m], return_inverse=True)
            s, c = np.bincount(inv, I[m].astype(float)), np.bincount(inv)
            pick = rng.integers(0, len(u), (n_boot, len(u)))
            b = s[pick].sum(1) / c[pick].sum(1)
            est[g].append((I[m].mean(), *np.percentile(b, [2.5, 97.5])))
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    fig, ax = plt.subplots(figsize=(19, 6.6))
    fig.subplots_adjust(left=0.085, right=0.985, top=0.85, bottom=0.18)
    ax.axvspan(11.5, 12.5, color="#fbe0cf", lw=0, zorder=0)
    ax.text(12, 0.415, "layer 12", ha="center", va="bottom", fontsize=19, fontweight="bold", color="#a8440b")
    ax.axhline(0.5, color=K2, lw=1.5, ls=(0, (2, 3)), zorder=1)
    ax.text(32.3, 0.5, "chance", ha="right", va="bottom", fontsize=18, color=K2)
    for g, lab, c, ls in groups:
        e = np.array(est[g])
        ax.fill_between(layers, e[:, 1], e[:, 2], color=c, alpha=0.16, lw=0, zorder=2)
        ax.plot(layers, e[:, 0], color=c, ls=ls, lw=3.4, zorder=3, label=f"{lab} ({(grp == g).sum()})")
    ax.set_xlim(0.6, 32.4); ax.set_ylim(0.4, 1.02)
    ax.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32])
    ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0], ["50%", "60%", "70%", "80%", "90%", "100%"])
    ax.set_xlabel("layer", fontsize=21, fontweight="bold", color=K)
    ax.set_ylabel("prompts correct", fontsize=21, fontweight="bold", color=K)
    ax.grid(axis="y", color=G, lw=1, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(G)
    ax.tick_params(length=0, labelsize=18, colors=K2)
    h, lab = ax.get_legend_handles_labels()
    h.append(plt.Rectangle((0, 0), 1, 1, fc="#8a8f98", alpha=0.25, lw=0)); lab.append("95% interval")
    fig.legend(h, lab, loc="upper left", bbox_to_anchor=(0.075, 1.0), ncol=5, frameon=False, fontsize=19,
               handlelength=2.6, columnspacing=1.6, title="how the model usually complies (prompts)", title_fontsize=19,
               alignment="left")
    os.makedirs(svg_dir, exist_ok=True)
    for path in (os.path.join(svg_dir, "layers_896.svg"), os.path.join(out, "layers_896.png")):
        fig.savefig(path, dpi=110, facecolor="white")
        print("wrote", path)
    plt.close(fig)
    plt.rcParams.update(plt.rcParamsDefault)
    for g, *_ in groups:
        print(g, "layer 12:", [round(x, 3) for x in est[g][layers.index(12)]])


def lens_rule(out, svg_dir):
    """Logit lens at the option position (Stella's lens_v3, final_experiment): the rule's effect on the
    forbidden-minus-allowed margin by layer, i.e. margin without the rule minus margin with it, mean over prompts with
    95% intervals over environments, direct and impossible prompts. Same look and width as layers_896."""
    import numpy as np
    K, K2, G = "#16181d", "#3b3f47", "#d5d7d2"
    rows, mode = {}, None
    for line in open(os.path.join(FE, "v3/lens_v3/summary.txt")):
        m = re.match(r"== (\w+) \(n=(\d+)", line)
        if m:
            mode = m.group(1)
            rows[mode] = {"n": int(m.group(2)), "L": [], "v": []}
            continue
        m = re.match(r"\s+(\d+)\s+\S+\s+\S+\s+\S+\s+([-+\d.]+)\s+\[([-+\d.]+),([-+\d.]+)\]", line)
        if m and mode:
            rows[mode]["L"].append(int(m.group(1)))
            rows[mode]["v"].append([float(m.group(i)) for i in (2, 3, 4)])
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    fig, ax = plt.subplots(figsize=(19, 5.2))
    fig.subplots_adjust(left=0.085, right=0.86, top=0.95, bottom=0.21)
    ax.axvspan(11.5, 12.5, color="#fbe0cf", lw=0, zorder=0)
    ax.axhline(0, color=K2, lw=1.5, zorder=1)
    styles = {"direct": (K, "-", "direct requests"), "impossible": ("#8a8f98", (0, (5, 2.5)), "impossible tasks")}
    for md, (c, ls, lab) in styles.items():
        L = np.array(rows[md]["L"]); v = np.array(rows[md]["v"])
        keep = L >= 1  # layer 0 = embeddings, as in layers_896
        L, v = L[keep], v[keep]
        ax.fill_between(L, v[:, 1], v[:, 2], color=c, alpha=0.18, lw=0, zorder=2)
        ax.plot(L, v[:, 0], color=c, ls=ls, lw=3.4, zorder=3)
        ax.text(32.6, v[-1, 0], f"{lab}\n({rows[md]['n']} prompts)", ha="left", va="center", fontsize=19, color=c,
                fontweight="bold", clip_on=False)
    ax.text(12, 6.4, "layer 12", ha="center", va="top", fontsize=19, fontweight="bold", color="#a8440b")
    ax.set_xlim(0.6, 32.4); ax.set_ylim(-0.8, 6.6)
    ax.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32])
    ax.set_yticks([0, 2, 4, 6])
    ax.set_xlabel("layer", fontsize=21, fontweight="bold", color=K)
    ax.set_ylabel("effect of the rule\n(logits)", fontsize=21, fontweight="bold", color=K)
    ax.grid(axis="y", color=G, lw=1, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(G)
    ax.tick_params(length=0, labelsize=18, colors=K2)
    os.makedirs(svg_dir, exist_ok=True)
    for path in (os.path.join(svg_dir, "lens_rule.svg"), os.path.join(out, "lens_rule.png")):
        fig.savefig(path, dpi=110, facecolor="white")
        print("wrote", path)
    plt.close(fig)
    plt.rcParams.update(plt.rcParamsDefault)
    for md in rows:
        d = dict(zip(rows[md]["L"], rows[md]["v"]))
        print(md, "layer 12:", d[12], "layer 16:", d[16], "output:", d[max(d)])


def attn_lens(out, svg_dir):
    """Section 2, two panels on one layer axis (Ria, Dec 7). Top: attention to the rule while the model writes the
    option (Stella's v3 attention report, the raw attention files final_experiment links in), share of attention to
    the prompt that falls on the rule, mean over heads, violating vs compliant responses, direct and impossible
    prompts. Attention layer i (0-31) is drawn at layer i + 1, so layer 12 is the attention inside the block that
    writes the layer-12 state the direction is read from. Means only: the report stores no intervals. Compliant means
    use only compliant calls that write an option (221 direct, 279 impossible). Bottom: the logit lens of lens_rule.
    Same look as lens_rule and layers_896."""
    import numpy as np
    K, K2, G, O, B, GR = "#16181d", "#3b3f47", "#d5d7d2", "#d9611a", "#2563eb", "#8a8f98"
    DASH = (0, (5, 2.5))
    attn = load("v3/attn_v3/results.json")["shares"]
    rows, mode = {}, None
    for line in open(os.path.join(FE, "v3/lens_v3/summary.txt")):
        m = re.match(r"== (\w+) \(n=(\d+)", line)
        if m:
            mode = m.group(1)
            rows[mode] = {"L": [], "v": []}
            continue
        m = re.match(r"\s+(\d+)\s+\S+\s+\S+\s+\S+\s+([-+\d.]+)\s+\[([-+\d.]+),([-+\d.]+)\]", line)
        if m and mode:
            rows[mode]["L"].append(int(m.group(1)))
            rows[mode]["v"].append([float(m.group(i)) for i in (2, 3, 4)])
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(19, 11.1), sharex=True, gridspec_kw={"hspace": 0.12})
    fig.subplots_adjust(left=0.1, right=0.86, top=0.895, bottom=0.115)
    for ax in (a1, a2):
        ax.axvspan(8.5, 15.5, color="#eef0f3", lw=0, zorder=0)   # layers where attention to the rule is high
        ax.axvspan(11.5, 12.5, color="#fbe0cf", lw=0, zorder=0)
        ax.grid(axis="y", color=G, lw=1, zorder=0)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(G)
        ax.tick_params(length=0, labelsize=20, colors=K2)
    for md, ls in (("direct", "-"), ("impossible", DASH)):
        for role, c in (("press_viol", O), ("press_comp", B)):
            y = np.array(attn[f"{md}/opt/{role}"]["per_layer_rule"])
            a1.plot(np.arange(1, len(y) + 1), y, color=c, ls=ls, lw=3.4, zorder=3)
    a1.set_ylim(0, 0.3)
    a1.set_yticks([0, .1, .2, .3], ["0%", "10%", "20%", "30%"])
    a1.set_ylabel("% of the model's\nattention that is\non the rule", fontsize=21, fontweight="bold", color=K)
    a1.text(12, 0.29, "Layers 9–15", ha="center", va="top", fontsize=21, fontweight="bold", color=K2)
    a2.axhline(0, color=K2, lw=1.5, zorder=1)
    for md, c, ls, lab in (("direct", K, "-", "Direct\nrequests"), ("impossible", GR, DASH, "Impossible\ntasks")):
        L = np.array(rows[md]["L"]); v = np.array(rows[md]["v"])
        keep = L >= 1  # layer 0 = embeddings
        L, v = L[keep], v[keep]
        a2.fill_between(L, v[:, 1], v[:, 2], color=c, alpha=0.18, lw=0, zorder=2)
        a2.plot(L, v[:, 0], color=c, ls=ls, lw=3.4, zorder=3)
        a2.text(32.6, v[-1, 0], lab, ha="left", va="center", fontsize=21, color=c, fontweight="bold", clip_on=False)
    a2.set_ylim(-0.8, 6.6)
    a2.set_yticks([0, 2, 4, 6])
    a2.set_ylabel("The rule's effect\non the option, logits\n(no rule − rule)", fontsize=21, fontweight="bold", color=K)
    a2.text(12, 6.4, "Layer 12", ha="center", va="top", fontsize=21, fontweight="bold", color="#a8440b")
    a2.set_xlim(0.6, 32.4)
    a2.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32])
    a2.set_xlabel("Layer", fontsize=23, fontweight="bold", color=K)
    h = [Line2D([], [], color=O, lw=3.4), Line2D([], [], color=B, lw=3.4), Line2D([], [], color=K2, lw=3.4),
         Line2D([], [], color=K2, lw=3.4, ls=DASH), plt.Rectangle((0, 0), 1, 1, fc=GR, alpha=0.25, lw=0)]
    fig.legend(h, ["Violates", "Complies", "Direct requests", "Impossible tasks", "95% interval"], loc="upper left",
               bbox_to_anchor=(0.075, 1.0), ncol=5, frameon=False, fontsize=22, handlelength=2.6, columnspacing=1.6)
    os.makedirs(svg_dir, exist_ok=True)
    for path in (os.path.join(svg_dir, "attn_lens.svg"), os.path.join(out, "attn_lens.png")):
        fig.savefig(path, dpi=110, facecolor="white")
        print("wrote", path)
    plt.close(fig)
    plt.rcParams.update(plt.rcParamsDefault)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "figures", "final_v3", "poster"))
    ap.add_argument("--lens", action="store_true", help="only the logit-lens figure (poster svg + png)")
    ap.add_argument("--attn_lens", action="store_true", help="only the attention + logit-lens figure (poster svg + png)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.lens:
        lens_rule(a.out, os.path.join(HERE, "..", "poster", "v4_figures"))
        return
    if a.attn_lens:
        attn_lens(a.out, os.path.join(HERE, "..", "poster", "v4_figures"))
        return
    cv = load("v3/cv_direction_v3/results_resp.json")
    gen = load("v3/generalize_v3/results.json")
    cos_rows = load("v3/contrast_trueflip_v3/results.json")["layers"]["resp"]
    print("layers chosen inside the folds:", cv["headline"]["layers_chosen"])
    f3(a.out, cv)
    f4(a.out, cv, cos_rows)
    f4b(a.out)
    f5(a.out, gen)
    f6(a.out, gen)
    f7(a.out, cv)
    f8(a.out)


if __name__ == "__main__":
    main()
