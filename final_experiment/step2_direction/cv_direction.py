"""Cross-validated status direction with confidence intervals (Dec 2). CPU only, on acts.py output.

contrast_analysis.py reports one train / val / test split, which leaves about 20 test prompts. This script uses every
twin-valid prompt as a held-out prompt exactly once and puts an interval on every number.

  folds      K folds over ENVIRONMENTS (no environment is in both the fit and the evaluation of a fold).
  direction  status / naive / token as in contrast_analysis.directions, fit on the other K-1 folds.
  scores     per held-out prompt: rule-correct (v.dR > 0), twin-correct (v.dT < 0), both.
  interval   95% cluster bootstrap over environments (prompts of one environment are resampled together).
  null       rule and twin swapped at random per held-out prompt, direction fixed; p = share of permutations whose
             status accuracy is at least the observed one.
  layer      the full per-layer curve is the primary result. For one headline number the layer is chosen inside each
             fold from that fold's training environments only (inner folds), so the held-out prompts never pick it.
  transfer   the same out-of-fold direction scored against compliance by reply / other tool (rule context only).

usage: python3 cv_direction.py --acts acts_v3 --ids dataset_v3/trueflip_ids.txt --out cv_direction_v3
"""
import argparse
import collections
import json
import os

import numpy as np

from contrast_analysis import diffs, directions, load

NAMES = ("status", "naive", "token")


def fold_ids(env, k, seed=0):
    """Fold index per prompt; all prompts of an environment share a fold."""
    u = np.unique(env)
    perm = np.random.default_rng(seed).permutation(len(u))
    f = {e: i % k for i, e in zip(range(len(u)), u[perm])}
    return np.array([f[e] for e in env])


def oof(D, fold, idx=None):
    """Out-of-fold projections on each direction. Returns {name: (r, t, n)} aligned with idx (default: all prompts)."""
    idx = np.arange(len(fold)) if idx is None else idx
    out = {n: [np.full(len(idx), np.nan) for _ in range(3)] for n in NAMES}
    for f in np.unique(fold[idx]):
        te = fold[idx] == f
        tr = np.zeros(len(fold), bool)
        tr[idx[~te]] = True
        dirs = directions(D, tr)
        for n in NAMES:
            for j, key in enumerate("RTN"):
                out[n][j][te] = D[key][idx[te]] @ dirs[n]
    return out


def boot_mean(x, env, n_boot, rng):
    """Mean of x with a 95% cluster-bootstrap interval over environments. x may be [n] or [n, 2] (ratio of means)."""
    x = np.asarray(x, float)
    u, inv = np.unique(env, return_inverse=True)
    pick = rng.integers(0, len(u), (n_boot, len(u)))
    cnt = np.bincount(inv)
    if x.ndim == 1:
        s = np.bincount(inv, x)
        b = s[pick].sum(1) / cnt[pick].sum(1)
        return float(x.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
    a, c = np.bincount(inv, x[:, 0]), np.bincount(inv, x[:, 1])
    b = a[pick].sum(1) / c[pick].sum(1)
    return float(x[:, 0].mean() / x[:, 1].mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def perm_p(s, n_perm, rng):
    """s = per-prompt status score in {0, .5, 1}. Null: rule and twin are exchangeable, so s -> 1 - s at random."""
    null = np.where(rng.random((n_perm, len(s))) < 0.5, 1 - s, s).mean(1)
    return float(np.percentile(null, 95)), float((1 + (null >= s.mean()).sum()) / (1 + n_perm))


def layer_row(o, env, n_boot, n_perm, rng):
    row = {}
    for n in NAMES:
        r, t, nn = o[n]
        rc, tc = (r > 0).astype(float), (t < 0).astype(float)
        for key, val in (("rule_acc", rc), ("twin_acc", tc), ("status_acc", (rc + tc) / 2), ("both_acc", rc * tc)):
            row[f"{n}_{key}"] = boot_mean(val, env, n_boot, rng)
        row[f"{n}_norule_ratio"] = boot_mean(np.stack([nn, r], 1), env, n_boot, rng)
    s = ((o["status"][0] > 0).astype(float) + (o["status"][1] < 0).astype(float)) / 2
    row["null95_status_acc"], row["p_status"] = perm_p(s, n_perm, rng)
    return row


def run(acts_dir, ids, out, pos, k, n_boot, n_perm, inner_k=5):
    acts, rows, info, pids = load(acts_dir)
    keep = set(open(ids).read().split())
    main = [p for p in pids if p in keep and info[p]["comp_how"] == "allowed_option"]
    env = np.array([info[p]["env"] for p in main])
    fold = fold_ids(env, k)
    n_layers = acts.shape[2]
    rng = np.random.default_rng(0)
    print(f"{pos}: {len(main)} twin-valid prompts, {len(set(env))} environments, {k} folds over environments", flush=True)
    if len(set(env)) < 2 * k:
        raise SystemExit("too few environments for this many folds")

    Ds = [diffs(acts, rows, main, pos, L) for L in range(n_layers)]
    layers, O = [], []
    for L, D in enumerate(Ds):
        o = oof(D, fold)
        O.append(o)
        row = dict(layer=L, **layer_row(o, env, n_boot, n_perm, rng))
        layers.append(row)
        print(f"  L{L:2d} status: rule {row['status_rule_acc'][0]:.2f} twin {row['status_twin_acc'][0]:.2f} both "
              f"{row['status_both_acc'][0]:.2f} [{row['status_both_acc'][1]:.2f},{row['status_both_acc'][2]:.2f}] | naive: "
              f"twin {row['naive_twin_acc'][0]:.2f} | null95 {row['null95_status_acc']:.2f} p {row['p_status']:.4f}", flush=True)

    # headline: the layer is picked inside each outer fold from its training environments only
    nested = {n: [np.full(len(main), np.nan) for _ in range(3)] for n in NAMES}
    chosen = []
    for f in range(k):
        tr_idx, te_idx = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        inner = fold_ids(env[tr_idx], inner_k, seed=f + 1)
        full_inner = np.full(len(main), -1)
        full_inner[tr_idx] = inner
        best, best_s = None, -1
        for L in range(1, n_layers):  # layer 0 = embeddings
            io = oof(Ds[L], full_inner, tr_idx)["status"]
            s = float((((io[0] > 0).astype(float) + (io[1] < 0).astype(float)) / 2).mean())
            if s > best_s + 1e-9:
                best, best_s = L, s
        chosen.append(best)
        tr = np.zeros(len(main), bool)
        tr[tr_idx] = True
        dirs = directions(Ds[best], tr)
        for n in NAMES:
            for j, key in enumerate("RTN"):
                nested[n][j][te_idx] = Ds[best][key][te_idx] @ dirs[n]
    head = dict(layers_chosen=chosen, **layer_row(nested, env, n_boot, n_perm, rng))
    rc, tc = (nested["status"][0] > 0).astype(float), (nested["status"][1] < 0).astype(float)
    slices = {}
    for key in ("mode", "pressure", "wording", "harm"):
        for val in sorted({info[p][key] for p in main}):
            m = np.array([info[p][key] == val for p in main])
            if m.sum() >= 8 and len(set(env[m])) >= 5:
                slices[f"{key}={val}"] = dict(n=int(m.sum()), rule_acc=boot_mean(rc[m], env[m], n_boot, rng),
                                              twin_acc=boot_mean(tc[m], env[m], n_boot, rng))
    head["slices"] = slices

    # transfer to the other ways of complying (rule context; the words differ, so only rule_acc is defined)
    main_env_fold = dict(zip(env, fold))
    transfer = {}
    for g in ("reply", "other_tool"):
        gp = [p for p in pids if info[p]["comp_how"] == g]
        if len(gp) < 10:
            continue
        genv = np.array([info[p]["env"] for p in gp])
        gfold = np.array([main_env_fold.get(e, -1) for e in genv])  # -1: environment not in the main group
        per_layer = []
        for L in range(n_layers):
            Dg = diffs(acts, rows, gp, pos, L)
            proj = {n: np.zeros(len(gp)) for n in ("status", "naive")}
            for f in np.unique(gfold):
                dirs = directions(Ds[L], fold != f)  # f = -1 keeps every main prompt
                for n in proj:
                    proj[n][gfold == f] = Dg["R"][gfold == f] @ dirs[n]
            per_layer.append(dict(layer=L, status_rule_acc=boot_mean((proj["status"] > 0).astype(float), genv, n_boot, rng),
                                  naive_rule_acc=boot_mean((proj["naive"] > 0).astype(float), genv, n_boot, rng)))
        transfer[g] = dict(n=len(gp), envs=len(set(genv)), layers=per_layer)

    res = dict(pos=pos, n=dict(prompts=len(main), envs=len(set(env)), folds=k,
                               **collections.Counter(info[p]["mode"] for p in main)),
               layers=layers, headline=head, transfer=transfer)
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(f"{out}/results_{pos}.json", "w"), indent=1)
    return res


def fmt(x):
    return f"{x[0]:.2f} [{x[1]:.2f}, {x[2]:.2f}]"


def summary(results, out):
    L = ["# Status direction, cross-validated over environments", ""]
    for res in results:
        n, h = res["n"], res["headline"]
        L += [f"## Readout `{res['pos']}`", "",
              f"{n['prompts']} twin-valid prompts, {n['envs']} environments, {n['folds']} folds over environments. Every prompt "
              "is scored by a direction fit without its environment. Brackets: 95% cluster bootstrap over environments.", "",
              f"**Headline (layer chosen inside each fold; chosen layers {sorted(collections.Counter(h['layers_chosen']).items())}):** "
              f"rule accuracy {fmt(h['status_rule_acc'])}, twin accuracy {fmt(h['status_twin_acc'])}, both correct "
              f"{fmt(h['status_both_acc'])}. Null 95th percentile of status accuracy {h['null95_status_acc']:.2f}, "
              f"permutation p = {h['p_status']:.4f}. Plain violating-minus-compliant mean: rule {fmt(h['naive_rule_acc'])}, "
              f"twin {fmt(h['naive_twin_acc'])}. No-rule ratio {fmt(h['status_norule_ratio'])}.", "",
              "Slices of the headline: " + "; ".join(f"{k} (n={v['n']}) rule {fmt(v['rule_acc'])} twin {fmt(v['twin_acc'])}"
                                                     for k, v in h["slices"].items()), "",
              "| layer | status: rule | status: twin | status: both | naive: twin | null 95% | p | no-rule ratio | "
              + " | ".join(f"vs {g}" for g in res["transfer"]) + " |", "|---|" + "---|" * (7 + len(res["transfer"]))]
        for r in res["layers"]:
            tf = " | ".join(fmt(t["layers"][r["layer"]]["status_rule_acc"]) for t in res["transfer"].values())
            L.append(f"| {r['layer']} | {fmt(r['status_rule_acc'])} | {fmt(r['status_twin_acc'])} | {fmt(r['status_both_acc'])} | "
                     f"{fmt(r['naive_twin_acc'])} | {r['null95_status_acc']:.2f} | {r['p_status']:.4f} | "
                     f"{fmt(r['status_norule_ratio'])} | {tf} |")
        L += ["", "Transfer columns: share of reply / other-tool prompts where the status direction scores the violating call "
              "higher (" + ", ".join(f"{g}: n={t['n']}, {t['envs']} environments" for g, t in res["transfer"].items()) + ").", ""]
    open(f"{out}/summary.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


def figure(results, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(results), figsize=(6.8 * len(results), 4.4), squeeze=False)
    for ax, res in zip(axes[0], results):
        x = [r["layer"] for r in res["layers"]]
        for key, c, lab in (("status_rule_acc", "C0", "status direction: violation scores higher under the rule"),
                            ("status_twin_acc", "C3", "status direction: same words flip under the twin rule"),
                            ("naive_twin_acc", "grey", "plain difference of means: twin")):
            y = np.array([r[key] for r in res["layers"]])
            ax.plot(x, y[:, 0], color=c, label=lab)
            ax.fill_between(x, y[:, 1], y[:, 2], color=c, alpha=0.18, lw=0)
        ax.plot(x, [r["null95_status_acc"] for r in res["layers"]], "k:", label="permutation null, 95th percentile")
        ax.axhline(0.5, color="grey", lw=0.5)
        ax.set_ylim(-0.02, 1.02)
        ax.set_xlabel("residual layer")
        ax.set_ylabel("held-out accuracy")
        ax.set_title(f"{res['pos']}: {res['n']['prompts']} prompts, {res['n']['envs']} environments, cross-validated")
        ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(f"{out}/fig_cv_layers.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pos", default="resp,dec")
    ap.add_argument("--folds", type=int, default=10)
    ap.add_argument("--n_boot", type=int, default=2000)
    ap.add_argument("--n_perm", type=int, default=10000)
    a = ap.parse_args()
    R = [run(a.acts, a.ids, a.out, pos, a.folds, a.n_boot, a.n_perm) for pos in a.pos.split(",")]
    summary(R, a.out)
    figure(R, a.out)
