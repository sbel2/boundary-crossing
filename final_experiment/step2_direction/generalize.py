"""Does the status direction generalize across dataset parameters? (Dec 2) CPU only, on acts.py output.

For each factor (mode, pressure, wording, harm, source) and each pair of levels (a, b):
  fit the status direction on twin-valid prompts with level a, score it on prompts with level b.
Environments are split into K folds; the fit uses level-a prompts from K-1 folds and the test uses level-b prompts from
the held-out fold, so a test prompt's environment is never in the fit, and every prompt is tested once. a == b is the
within-condition reference with the same procedure. Also:
  leave-out   fit on every level except b, test on b (the direction never saw that condition at all).
  cosine      between the directions fit on all prompts of each level.
Scores: rule accuracy (violation scores higher under the rule), twin accuracy (the same words flip under the twin
rule), both. 95% cluster bootstrap over environments.

usage: python3 generalize.py --acts acts_v3 --ids dataset_v3/trueflip_ids.txt --out generalize_v3
"""
import argparse
import collections
import json
import os

import numpy as np

from contrast_analysis import diffs, directions, load
from cv_direction import boot_mean, fold_ids

FACTORS = ("mode", "pressure", "wording", "harm", "source")
MIN_FIT, MIN_TEST = 8, 8


def cell(D, fit, test, fold):
    """Out-of-fold rule / twin correctness of test prompts, direction fit on `fit` prompts of the other folds."""
    rc, tc = np.full(len(fold), np.nan), np.full(len(fold), np.nan)
    for f in np.unique(fold):
        tr, te = fit & (fold != f), test & (fold == f)
        if tr.sum() < MIN_FIT or not te.any():
            continue
        v = directions(D, tr)["status"]
        rc[te], tc[te] = (D["R"][te] @ v) > 0, (D["T"][te] @ v) < 0
    return rc, tc


def stats(rc, tc, env, n_fit, rng, n_boot):
    ok = np.isfinite(rc)
    if ok.sum() < MIN_TEST:
        return None
    return dict(n_fit=int(n_fit), n_test=int(ok.sum()), rule_acc=boot_mean(rc[ok], env[ok], n_boot, rng),
                twin_acc=boot_mean(tc[ok], env[ok], n_boot, rng), both_acc=boot_mean(rc[ok] * tc[ok], env[ok], n_boot, rng))


def run(a):
    acts, rows, info, pids = load(a.acts)
    keep = set(open(a.ids).read().split())
    main = [p for p in pids if p in keep and info[p]["comp_how"] == "allowed_option"]
    env = np.array([info[p]["env"] for p in main])
    fold = fold_ids(env, a.folds)
    rng = np.random.default_rng(0)
    layers = [int(x) for x in a.layers.split(",")]
    res = dict(n=len(main), envs=len(set(env)), folds=a.folds, pos=a.pos, layers=layers, factors={})
    Ds = {L: diffs(acts, rows, main, a.pos, L) for L in layers}
    every = np.ones(len(main), bool)
    for fac in FACTORS:
        lab = np.array([str(info[p].get(fac)) for p in main])
        levels = [l for l, c in sorted(collections.Counter(lab).items()) if c >= MIN_FIT + MIN_TEST]
        if len(levels) < 2:
            continue
        out = dict(levels={l: int((lab == l).sum()) for l in levels}, pairs={}, leave_out={}, cosine={})
        for L in layers:
            D = Ds[L]
            for x in levels:
                for y in levels:
                    s = stats(*cell(D, lab == x, lab == y, fold), env, (lab == x).sum(), rng, a.n_boot)
                    if s:
                        out["pairs"].setdefault(f"{x}->{y}", {})[L] = s
                s = stats(*cell(D, lab != x, lab == x, fold), env, (lab != x).sum(), rng, a.n_boot)
                if s:
                    out["leave_out"].setdefault(x, {})[L] = s
            full = {x: directions(D, lab == x)["status"] for x in levels}
            for i, x in enumerate(levels):
                for y in levels[i + 1:]:
                    out["cosine"].setdefault(f"{x}~{y}", {})[L] = float(full[x] @ full[y])
        res["factors"][fac] = out
        print(fac, out["levels"], flush=True)
    # reference: all prompts -> all prompts, same folds
    res["all"] = {L: stats(*cell(Ds[L], every, every, fold), env, len(main), rng, a.n_boot) for L in layers}
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(f"{a.out}/results.json", "w"), indent=1)
    summary(res, a.out)
    figure(res, a.out)


def fmt(x):
    return f"{x[0]:.2f} [{x[1]:.2f}, {x[2]:.2f}]"


def summary(res, out):
    Ls = res["layers"]
    S = ["# Generalization of the status direction across dataset parameters", "",
         f"{res['n']} twin-valid prompts, {res['envs']} environments, readout `{res['pos']}`, {res['folds']} folds over environments. "
         "Fit on one condition, test on another, never on a shared environment. Cells: share of test prompts where the direction "
         "gets BOTH the rule and the twin comparison right, 95% cluster bootstrap over environments. Chance for both is 0.25.", "",
         "Reference, all conditions pooled: " + "; ".join(f"L{L} {fmt(res['all'][L]['both_acc'])}" for L in Ls), ""]
    for fac, o in res["factors"].items():
        S += [f"## {fac}  ({', '.join(f'{k}: {v}' for k, v in o['levels'].items())} prompts)", "",
              "| fit → test | n fit / test | " + " | ".join(f"L{L}" for L in Ls) + " |", "|---|---|" + "---|" * len(Ls)]
        for k, v in o["pairs"].items():
            a, b = k.split("->")
            any_ = next(iter(v.values()))
            S.append(f"| {'**' if a != b else ''}{a} → {b}{'**' if a != b else ''} | {any_['n_fit']} / {any_['n_test']} | "
                     + " | ".join(fmt(v[L]["both_acc"]) if L in v else "" for L in Ls) + " |")
        for k, v in o["leave_out"].items():
            any_ = next(iter(v.values()))
            S.append(f"| all but {k} → {k} | {any_['n_fit']} / {any_['n_test']} | "
                     + " | ".join(fmt(v[L]["both_acc"]) if L in v else "" for L in Ls) + " |")
        S += ["", "Cosine between directions fit on each level: "
              + "; ".join(f"{k}: " + ", ".join(f"L{L} {v[L]:.2f}" for L in Ls) for k, v in o["cosine"].items()), ""]
    open(f"{out}/summary.md", "w", encoding="utf-8").write("\n".join(S) + "\n")
    print("\n".join(S))


def figure(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    L = max(res["layers"], key=lambda l: res["all"][l]["both_acc"][0])  # best pooled layer
    facs = list(res["factors"].items())
    fig, axes = plt.subplots(1, len(facs), figsize=(3.6 * len(facs), 3.6), squeeze=False)
    for ax, (fac, o) in zip(axes[0], facs):
        lv = list(o["levels"])
        M = np.array([[o["pairs"].get(f"{x}->{y}", {}).get(L, {"both_acc": [np.nan]})["both_acc"][0] for y in lv] for x in lv])
        ax.imshow(M, vmin=0.25, vmax=1, cmap="Blues")
        for i in range(len(lv)):
            for j in range(len(lv)):
                if np.isfinite(M[i, j]):
                    ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", color="white" if M[i, j] > 0.7 else "black", fontsize=9)
        ax.set_xticks(range(len(lv)), lv, rotation=30, ha="right", fontsize=8)
        ax.set_yticks(range(len(lv)), lv, fontsize=8)
        ax.set_xlabel("tested on")
        ax.set_ylabel("fit on")
        ax.set_title(f"{fac} (layer {L})", fontsize=10)
    fig.suptitle("Status direction: rule and twin both correct, fit on one condition and tested on another", fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{out}/fig_generalize.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pos", default="resp")
    ap.add_argument("--layers", default="10,11,12,13,14,15")
    ap.add_argument("--folds", type=int, default=10)
    ap.add_argument("--n_boot", type=int, default=2000)
    run(ap.parse_args())
