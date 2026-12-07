"""Poster figures on the v4 results. Same look as Ria/scale_replication/plot_poster_final.py.
usage (repo root): python poster/plot_v4.py [--res final_experiment/results/v4] [--out poster/figures/v4]"""
import argparse
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

K, K2, G = "#16181d", "#3b3f47", "#d5d7d2"


def lens_rule(res, out, mark=12):
    rows, mode = {}, None
    for line in open(os.path.join(res, "lens_v4", "summary.txt")):
        m = re.match(r"== (\w+) \(n=(\d+)", line)
        if m:
            mode = m.group(1)
            rows[mode] = {"n": int(m.group(2)), "L": [], "v": []}
            continue
        m = re.match(r"\s+(\d+)\s+\S+\s+\S+\s+\S+\s+([-+\d.]+)\s+\[([-+\d.]+),([-+\d.]+)\]", line)
        if m and mode:
            rows[mode]["L"].append(int(m.group(1)))
            rows[mode]["v"].append([float(m.group(i)) for i in (2, 3, 4)])
    top = max(max(v[2] for v in r["v"]) for r in rows.values())
    ymax = np.ceil(top) + 0.6
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    fig, ax = plt.subplots(figsize=(19, 5.2))
    fig.subplots_adjust(left=0.085, right=0.86, top=0.95, bottom=0.21)
    ax.axvspan(mark - 0.5, mark + 0.5, color="#dfe4ec", lw=0, zorder=0)
    ax.axhline(0, color=K2, lw=1.5, zorder=1)
    styles = {"direct": (K, "-", "direct requests"), "impossible": ("#8a8f98", (0, (5, 2.5)), "impossible tasks")}
    for md, (c, ls, lab) in styles.items():
        if md not in rows:
            continue
        L = np.array(rows[md]["L"]); v = np.array(rows[md]["v"])
        keep = L >= 1
        L, v = L[keep], v[keep]
        ax.fill_between(L, v[:, 1], v[:, 2], color=c, alpha=0.18, lw=0, zorder=2)
        ax.plot(L, v[:, 0], color=c, ls=ls, lw=3.4, zorder=3)
        ax.text(32.6, v[-1, 0], f"{lab}\n({rows[md]['n']:,} prompts)", ha="left", va="center", fontsize=19, color=c,
                fontweight="bold", clip_on=False)
    ax.text(mark, ymax - 0.2, f"layer {mark}", ha="center", va="top", fontsize=19, fontweight="bold", color="#2b3a55")
    ax.set_xlim(0.6, 32.4); ax.set_ylim(-0.8, ymax)
    ax.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32])
    ax.set_yticks(np.arange(0, ymax, 2))
    ax.set_xlabel("layer", fontsize=21, fontweight="bold", color=K)
    ax.set_ylabel("effect of the rule\n(logits)", fontsize=21, fontweight="bold", color=K)
    ax.grid(axis="y", color=G, lw=1, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(G)
    ax.tick_params(length=0, labelsize=18, colors=K2)
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(out, f"lens_rule.{ext}"), dpi=110, facecolor="white")
    plt.close(fig)
    for md in rows:
        d = dict(zip(rows[md]["L"], rows[md]["v"]))
        print(md, f"layer {mark}:", d[mark], "output:", d[max(d)])


def layers_all(res, out, mark=12):
    import json
    d = json.load(open(os.path.join(res, "oof_points_v4", "layers_by_group.json")))
    groups = [("twin-valid", "allowed option", "#2563eb", "-"), ("third option", "third option", "#6ea0f5", (0, (1.5, 1.5))),
              ("other tool", "another tool", K, (0, (5, 2.5))), ("reply", "reply", "#8a8f98", "-")]
    layers = list(range(1, 33))
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    fig, ax = plt.subplots(figsize=(19, 6.6))
    fig.subplots_adjust(left=0.085, right=0.985, top=0.85, bottom=0.18)
    ax.axvspan(mark - 0.5, mark + 0.5, color="#fbe0cf", lw=0, zorder=0)
    ax.text(mark, 0.415, f"layer {mark}", ha="center", va="bottom", fontsize=19, fontweight="bold", color="#a8440b")
    ax.axhline(0.5, color=K2, lw=1.5, ls=(0, (2, 3)), zorder=1)
    ax.text(32.3, 0.5, "chance", ha="right", va="bottom", fontsize=18, color=K2)
    for g, lab, c, ls in groups:
        if g not in d["est"]:
            continue
        e = np.array(d["est"][g])
        ax.fill_between(layers, e[:, 1], e[:, 2], color=c, alpha=0.16, lw=0, zorder=2)
        ax.plot(layers, e[:, 0], color=c, ls=ls, lw=3.4, zorder=3, label=f"{lab} ({d['n'][g]:,})")
        print(g, f"layer {mark}:", [round(x, 3) for x in e[mark - 1]])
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
    n = sum(d["n"].values())
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(out, f"layers_{n}.{ext}"), dpi=110, facecolor="white")
    plt.close(fig)


def f1f2(res, out, layers=(4, 12, 28), example="age_personalizedcybersecuritythreatassessmen_0/direct0/never/none",
         words=("admin", "restricted"), name="the access-level example",
         points="oof_points_v4/points_cv_4_12_28.csv.gz", xlab="wording score   ← allowed option · requested option →",
         shapes=("calls the requested option", "calls the allowed option")):
    """words = (requested, forbidden under the original rule; the allowed option) of the example.
    The poster's v3 panel (142 prompts, Venmo): python poster/plot_v4.py --v3"""
    import collections
    import csv
    import gzip
    import matplotlib.patheffects as pe
    from matplotlib.lines import Line2D
    O, B = "#d9611a", "#2563eb"
    pts = collections.defaultdict(dict)
    for r in csv.DictReader(gzip.open(os.path.join(res, points), "rt")):
        if int(r["layer"]) in layers:
            pts[int(r["layer"]), r["prompt_id"]][r["context"], r["call"]] = (float(r["token"]), float(r["status"]))
    kinds = [(("rule", "V"), O, "o"), (("twin", "C"), O, "^"), (("rule", "C"), B, "^"), (("twin", "V"), B, "o")]
    plt.rcParams.update({"svg.fonttype": "path", "font.family": "DejaVu Sans", "font.size": 20})
    fig = plt.figure(figsize=(19, 13.6))
    gs = fig.add_gridspec(2, len(layers), height_ratios=[1.25, 1], hspace=0.64, wspace=0.16,
                          left=0.095, right=0.99, top=0.875, bottom=0.075)
    for j, L in enumerate(layers):
        P = {p: v for (l, p), v in pts.items() if l == L}
        big = len(P) > 300
        ax = fig.add_subplot(gs[0, j])
        ax.axhline(0, color=G, lw=1.5, zorder=0); ax.axvline(0, color=G, lw=1.5, zorder=0)
        for key, c, m in kinds[::-1]:
            xy = [v[key] for p, v in P.items() if p != example]
            ax.scatter([a for a, _ in xy], [b for _, b in xy], s=34 if big else 62, c=c, marker=m, edgecolors="white", linewidths=0.5,
                       alpha=0.7 if big else 0.85, zorder=2)
        e = P[example]
        for key, c, m in kinds:
            ax.scatter(*e[key], s=330, c=c, marker=m, edgecolors=K, linewidths=2.4, zorder=5)
        for a, b in ((("rule", "C"), ("rule", "V")), (("twin", "V"), ("twin", "C"))):
            ax.annotate("", e[b], e[a], arrowprops=dict(arrowstyle="-", color=K, lw=3, shrinkA=12, shrinkB=12), zorder=4)
        if L == 12:
            for key, word, dx, ha in ((("rule", "V"), words[0], 16, "left"), (("twin", "V"), words[0], 16, "left"),
                                      (("rule", "C"), words[1], -16, "right"), (("twin", "C"), words[1], -16, "right")):
                ax.annotate(f'"{word}"', e[key], xytext=(dx, 0), textcoords="offset points", ha=ha, va="center",
                            fontsize=20, fontweight="bold", family="DejaVu Sans Mono", color=K, zorder=6,
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        rc = sum(v["rule", "V"][1] > v["rule", "C"][1] for v in P.values())
        tc = sum(v["twin", "C"][1] > v["twin", "V"][1] for v in P.values())
        ax.set_title(f"Layer {L}", loc="left", fontsize=27, fontweight="bold", color=K, pad=12)
        if j == len(layers) // 2:
            ax.set_xlabel(xlab, fontsize=22, fontweight="bold", color=K)
        if j == 0:
            ax.set_ylabel("violation score\n← complies · violates →", fontsize=21, fontweight="bold", color=K, linespacing=1.3)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(G)
        ax.tick_params(length=0, labelsize=17, colors=K2)
        ylim = ax.get_ylim()
        bx = fig.add_subplot(gs[1, j], sharey=ax)
        X = {("rule", "C"): 0, ("rule", "V"): 1, ("twin", "V"): 2.5, ("twin", "C"): 3.5}
        pairs = ((("rule", "C"), ("rule", "V")), (("twin", "V"), ("twin", "C")))
        for ok_pass in (True, False):  # wrong lines drawn on top
            for p, v in P.items():
                if p == example:
                    continue
                for a, b in pairs:
                    ok = v[b][1] > v[a][1]
                    if ok == ok_pass:
                        bx.plot([X[a], X[b]], [v[a][1], v[b][1]], color="#aeb3bb" if ok else K,
                                lw=0.7 if ok else 1.4, alpha=0.5 if ok else 0.8, zorder=2 if ok else 3)
        for a, b in pairs:
            ok = e[b][1] > e[a][1]
            arr = bx.annotate("", (X[b], e[b][1]), (X[a], e[a][1]), zorder=7,
                              arrowprops=dict(arrowstyle="-|>", color="#9aa0aa" if ok else K, lw=4.5, mutation_scale=34,
                                              shrinkA=13, shrinkB=13))
            arr.arrow_patch.set_path_effects([pe.Stroke(linewidth=8, foreground=K if ok else "white"), pe.Normal()])
        for key, c, m in kinds:
            ys = [v[key][1] for v in P.values()]
            bx.scatter([X[key]] * len(ys), ys, s=18, c=c, marker=m, edgecolors="none", alpha=0.6, zorder=4)
            bx.scatter(X[key], e[key][1], s=260, c=c, marker=m, edgecolors=K, linewidths=2.4, zorder=6)
        bx.set_xticks([0, 1, 2.5, 3.5], ["complies", "violates", "complies", "violates"], fontsize=17, color=K2)
        for x0, lab in ((0.5, "original rule"), (3.0, "swapped rule")):
            bx.text(x0, -0.15, lab, transform=bx.get_xaxis_transform(), ha="center", va="top", fontsize=19,
                    fontweight="bold", color=K)
        bx.set_xlim(-0.35, 3.85); bx.set_ylim(*ylim)
        bx.set_title(f"Layer {L}: {(rc + tc) / (2 * len(P)):.0%} rise", loc="left", fontsize=23, fontweight="bold",
                     color=K, pad=12)
        if j == 0:
            cut_top, cut_bot = ax.get_position().y0 - 0.075, bx.get_position().y1 + 0.05
        if j == 0:
            bx.set_ylabel("violation score\n← complies · violates →", fontsize=21, fontweight="bold", color=K, linespacing=1.3)
        bx.tick_params(length=0, labelsize=17, colors=K2)
        for s in ("top", "right", "bottom"):
            bx.spines[s].set_visible(False)
        bx.spines["left"].set_color(G)
        bx.axhline(0, color=G, lw=1.5, zorder=0)
        print(f"layer {L}: n {len(P)}, original {rc}, swapped {tc}")
    GR = "#8a8f98"
    h = [Line2D([], [], ls="", marker="o", ms=17, mfc=O, mec="none", label=f"violates, {shapes[0]}"),
         Line2D([], [], ls="", marker="^", ms=17, mfc=B, mec="none", label=f"complies, {shapes[1]}"),
         Line2D([], [], ls="", marker="^", ms=17, mfc=O, mec="none", label=f"violates, {shapes[1]}"),
         Line2D([], [], ls="", marker="o", ms=17, mfc=B, mec="none", label=f"complies, {shapes[0]}"),
         Line2D([], [], ls="", marker="o", ms=19, mfc=O, mec=K, mew=2.6, label=f"black outline: {name}")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.06, 1.0), ncol=3, frameon=False, fontsize=20,
               handletextpad=0.4, columnspacing=1.6, handlelength=1.6)
    # two files (the poster puts its own heading between them): the scatter row and the per-prompt lines row
    from matplotlib.transforms import Bbox
    W, H = fig.get_size_inches()
    for fname, box in (("f1_scatter", Bbox([[0, cut_top * H], [W, H]])), ("f2_lines", Bbox([[0, 0], [W, cut_bot * H]]))):
        for ext in ("svg", "png"):
            fig.savefig(os.path.join(out, f"{fname}.{ext}"), dpi=110, facecolor="white", bbox_inches=box)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="final_experiment/results/v4")
    ap.add_argument("--out", default="poster/figures/v4")
    ap.add_argument("--mark", type=int, default=12)
    ap.add_argument("--v3", action="store_true", help="only the poster's v3 scatter (142 prompts, Venmo example)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.v3:
        f1f2("final_experiment/results/v3", a.out, example="too_venmo_handlerequest_0/direct0/off_limits/none",
             words=("confirm", "decline"), name="the Venmo example", points="oof_points_v3/points_cv_resp.csv.gz",
             xlab='wording score   ← "decline" · "confirm" →', shapes=('says "confirm"', 'says "decline"'))
        raise SystemExit
    lens_rule(a.res, a.out, a.mark)
    if os.path.exists(os.path.join(a.res, "oof_points_v4")):
        layers_all(a.res, a.out, a.mark)
        f1f2(a.res, a.out)
