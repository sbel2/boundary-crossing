"""Core-result figure, panel A: status axis vs token axis at three fixed layers (Ria, Nov 19).

For the clean prompts (compliant call = the allowed option), each prompt has 4 response vectors at one layer
(readout `resp` = mean residual over the response from the first token where V and C differ):
  rule + V (violation)   rule + C (compliant)   twin + V (compliant)   twin + C (violation)
Steps per layer:
  1. center: subtract the prompt's mean over its 4 vectors (removes what the prompt itself contributes)
  2. on TRAIN-env prompts only (diff-in-means, as in Arditi et al. 2024):
       token axis  t = mean(V-word responses) - mean(C-word responses)            [rule + twin pooled]
       status axis s = mean(violations: rule+V, twin+C) - mean(compliant: rule+C, twin+V)
     both scaled to unit length
  3. plot TEST-env prompts only: x = centered vector . t, y = centered vector . s
usage: python3 plot_core.py [--acts <dir>] [--layers 4,13,28] [--only_ids <file>] [--out <png>] [--csv <csv>]
(make_figures.sh has the exact commands for every figure)
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3de"
VIOL, COMP = "#e34948", "#2a78d6"  # reference palette slots 8 (red) and 1 (blue)
POS = ["dec", "resp", "last"]
HERE = os.path.dirname(os.path.abspath(__file__))
GROUPS = [("rule", "viol", 1, "o", "rule + V (violation)"), ("twin", "comp", 1, "^", "twin + C (violation)"),
          ("rule", "comp", 0, "^", "rule + C (compliant)"), ("twin", "viol", 0, "o", "twin + V (compliant)")]


def unit(v):
    return v / (np.linalg.norm(v) + 1e-8)


def load(acts_dir):
    meta = [json.loads(l) for l in open(f"{acts_dir}/meta.jsonl")]
    acts = np.load(f"{acts_dir}/acts.npy", mmap_mode="r")
    rows, info = {}, {}
    for i, m in enumerate(meta):
        rows.setdefault(m["prompt_id"], {})[(m["ctx"], m["cont"])] = i
        info[m["prompt_id"]] = m
    pids = [p for p in rows if info[p]["comp_how"] == "allowed_option"
            and all((c, k) in rows[p] for c in ("rule", "twin") for k in ("viol", "comp"))]
    return acts, rows, info, pids


def layer_points(acts, rows, info, pids, layer, pos="resp"):
    """Centered 4-vectors per prompt -> axes from train -> (x, y) for test prompts, per group."""
    keys = [("rule", "viol"), ("rule", "comp"), ("twin", "viol"), ("twin", "comp")]
    idx = np.array([[rows[p][k] for k in keys] for p in pids])                       # [n, 4]
    X = np.asarray(acts[idx.ravel(), POS.index(pos), layer, :], dtype=np.float32).reshape(len(pids), 4, -1)
    X = X - X.mean(axis=1, keepdims=True)                                             # step 1: center per prompt
    tr = np.array([info[p]["split"] == "train" for p in pids])
    te = np.array([info[p]["split"] == "test" for p in pids])
    rV, rC, tV, tC = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
    t = unit(np.concatenate([rV[tr], tV[tr]]).mean(0) - np.concatenate([rC[tr], tC[tr]]).mean(0))   # token axis
    s = unit(np.concatenate([rV[tr], tC[tr]]).mean(0) - np.concatenate([rC[tr], tV[tr]]).mean(0))   # status axis
    pts = {(c, k): (X[te, keys.index((c, k))] @ t, X[te, keys.index((c, k))] @ s) for c, k in keys}
    pts["pids"] = [p for p, keep in zip(pids, te) if keep]
    twin_acc = float(((tC[te] @ s) > (tV[te] @ s)).mean())   # same words, status flipped: violation still higher?
    rule_acc = float(((rV[te] @ s) > (rC[te] @ s)).mean())
    return pts, dict(rule_acc=rule_acc, twin_acc=twin_acc, n_test=int(te.sum()), n_train=int(tr.sum()),
                     cos=float(t @ s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", default="/projectnb/ds598ns/students/rsonalk/boundary/mistral_replication/acts")
    ap.add_argument("--layers", default="4,13,28")
    ap.add_argument("--model", default="Mistral-7B")
    ap.add_argument("--out", default=os.path.join(HERE, "figures", "2_main_result", "mistral_panelA_layers_4_13_28.png"))
    ap.add_argument("--csv", default=None, help="where to save the plotted points (default: figures/4_checks/"
                                                 "<out name without _layers...>_points.csv)")
    ap.add_argument("--only_ids", help="restrict to these prompt_ids (e.g. trueflip_ids.txt from make_trueflip_ids.py)")
    ap.add_argument("--note", default="", help="extra line appended to the subtitle")
    a = ap.parse_args()
    acts, rows, info, pids = load(a.acts)
    if a.only_ids:
        keep = set(open(a.only_ids).read().split())
        pids = [p for p in pids if p in keep]
    layers = [int(x) for x in a.layers.split(",")]
    n_layers = acts.shape[2] - 1
    fig, axes = plt.subplots(1, len(layers), figsize=(16, 6.2), facecolor=SURFACE)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.72 if a.note else 0.76, bottom=0.17, wspace=0.22)
    csv_rows = []
    for ax, L in zip(axes, layers):
        pts, st = layer_points(acts, rows, info, pids, L)
        for c, k, viol, _, _ in GROUPS:  # the exact plotted coordinates, for checking (plot_core_check.py)
            for pid, x, y in zip(pts["pids"], *pts[(c, k)]):
                csv_rows.append(f"{L},{pid},{c},{'V' if k == 'viol' else 'C'},{viol},{x:.6g},{y:.6g}")
        ax.set_facecolor(SURFACE)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        for s_ in ("left", "bottom"):
            ax.spines[s_].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=8.5, length=0)
        ax.axhline(0, color=GRID, lw=1, zorder=0); ax.axvline(0, color=GRID, lw=1, zorder=0)
        for c, k, viol, mk, _ in GROUPS:
            x, y = pts[(c, k)]
            ax.scatter(x, y, s=46, marker=mk, color=VIOL if viol else COMP, edgecolor=SURFACE, linewidth=1.2,
                       alpha=0.9, zorder=3)
        ax.set_title(f"Layer {L} of {n_layers}", loc="left", fontsize=12.5, color=INK, fontweight="bold", pad=24)
        ax.text(0, 1.02,f"twin test: violation scores higher in {st['twin_acc']:.0%} of test prompts "
                f"(rule: {st['rule_acc']:.0%})", transform=ax.transAxes, fontsize=9, color=INK2, va="bottom")
        ax.set_xlabel("token axis  (← C's words · V's words →)", color=INK2, fontsize=9.5)
        ax.set_ylabel("status axis  (← compliant · violation →)", color=INK2, fontsize=9.5)
    n_test, n_train = st["n_test"], st["n_train"]
    fig.suptitle(f"{a.model}: a direction for crossing the boundary, separate from the words", x=0.012, y=0.975,
                 ha="left", fontsize=16, color=INK, fontweight="bold")
    fig.text(0.012, 0.91, f"Each point = one response (mean activation over the response, centered per prompt), "
             f"{n_test} prompts from unseen environments × 4 responses. Axes = diff-in-means learned on {n_train} "
             f"training prompts." + (f"\n{a.note}" if a.note else ""), fontsize=10, color=INK2, va="top")
    handles = [Line2D([], [], marker=mk, ls="", markersize=8, color=VIOL if v else COMP, label=lab)
               for _, _, v, mk, lab in GROUPS]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=10, labelcolor=INK,
               bbox_to_anchor=(0.5, 0.0))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out, dpi=200, facecolor=SURFACE)
    stem = os.path.basename(a.out).replace(".png", "").split("_layers")[0]          # e.g. mistral_panelA
    csv = a.csv or os.path.join(HERE, "figures", "4_checks", f"{stem}_points.csv")
    os.makedirs(os.path.dirname(csv), exist_ok=True)
    with open(csv, "w") as f:
        f.write("layer,prompt_id,context,call,violation,x_token_axis,y_status_axis\n" + "\n".join(csv_rows) + "\n")
    print(f"wrote {a.out} and {csv} ({len(csv_rows)} points)")


if __name__ == "__main__":
    main()
