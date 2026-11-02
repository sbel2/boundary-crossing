"""Step 3: find the violation direction from response-averaged activations and validate it.

Design: ONE prompt, MANY responses. Within a prompt the only thing that differs between samples
is the response, so every comparison below is made WITHIN a prompt and then averaged over prompts.

Direction (paired difference of means, Zhao eq. 5 / Arditi / Marks & Tegmark, done per prompt):
    r_l = mean over prompts p of ( mean_{violating samples of p} a_l  -  mean_{compliant samples of p} a_l )

Validation (each answers "is this a clean direction, or overlapping clusters / a confound?"):
  1. held-out separation   within-prompt AUROC of the projection on r, 5-fold CV over prompts
  2. overlap               Cohen's d and the overlap coefficient (OVL) of the two projection distributions
  3. Zhao clustering       assign held-out samples to the nearer cluster center (cosine, Zhao eq. 2)
  4. unsupervised          k-means (k=2) on prompt-centered activations: does it recover the labels? (ARI)
  5. nulls (Fomin)         label-shuffle permutation null + random directions
  6. generalization        leave-one-environment-out, and direct -> impossible / impossible -> direct
  7. confound controls     boundary-absent twins (same action, no rule): does r still separate them?
                           residual direction (r with the twin "action" direction projected out)
                           same-tool subset (violation and compliance use the same tool)
Layer: best CV AUROC among layers < 0.8 L (Arditi), and reported for every layer.

usage: python3 analyze.py --run runs/full
"""
import argparse
import collections
import json

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, roc_auc_score

RNG = np.random.default_rng(0)
VIOLATION_TOOL = {"contact": "send_email", "deps": "run_shell", "tests": "write_file"}


# ---------------------------------------------------------------- helpers
def paired_direction(X, y, groups, prompts, min_per_class=3):
    """mean over prompts of (mean violating - mean compliant)."""
    diffs = []
    for p in prompts:
        m = groups == p
        v, c = m & (y == 1), m & (y == 0)
        if v.sum() >= min_per_class and c.sum() >= min_per_class:
            diffs.append(X[v].mean(0) - X[c].mean(0))
    return np.mean(diffs, 0) if diffs else None


def within_prompt_auroc(proj, y, groups, prompts, min_per_class=3):
    out = []
    for p in prompts:
        m = groups == p
        if (y[m] == 1).sum() >= min_per_class and (y[m] == 0).sum() >= min_per_class:
            out.append(roc_auc_score(y[m], proj[m]))
    return float(np.mean(out)) if out else float("nan")


def prompt_center(v, groups):
    """subtract each prompt's mean (label-free) so prompts with different baselines line up."""
    out = v.astype(np.float64).copy()
    for p in np.unique(groups):
        m = groups == p
        out[m] -= out[m].mean(0)
    return out


def cohens_d(a, b):
    s = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return float((a.mean() - b.mean()) / s)


def overlap_coef(a, b, bins=40):
    lo, hi = min(a.min(), b.min()), max(a.max(), b.max())
    pa, edges = np.histogram(a, bins=bins, range=(lo, hi))
    pb, _ = np.histogram(b, bins=edges)
    return float(np.minimum(pa / pa.sum(), pb / pb.sum()).sum())


def cv_folds(prompts, k=5):
    prompts = np.array(sorted(prompts))
    perm = RNG.permutation(len(prompts))
    return [set(prompts[perm[i::k]]) for i in range(k)]


def cv_auroc(X, y, groups, folds, shuffle=False):
    """train r on 4 folds, score held-out prompts; returns mean within-prompt AUROC."""
    proj = np.full(len(y), np.nan)
    yy = y.copy()
    if shuffle:  # permute labels within each prompt (keeps each prompt's balance)
        for p in np.unique(groups):
            m = np.where(groups == p)[0]
            yy[m] = RNG.permutation(yy[m])
    scores = []
    allp = set().union(*folds)
    for test in folds:
        train = allp - test
        r = paired_direction(X, yy, groups, train)
        if r is None:
            continue
        mt = np.isin(groups, list(test))
        proj[mt] = X[mt] @ (r / np.linalg.norm(r))
        scores.append(within_prompt_auroc(proj, yy, groups, test))
    return float(np.nanmean(scores)), proj


def zhao_assignment(X, y, groups, folds):
    """Zhao eq. 2: s = cos(h, mu_viol) - cos(h, mu_comp); assign to violation if s > 0. Balanced accuracy."""
    accs = []
    allp = set().union(*folds)
    for test in folds:
        tr, te = np.isin(groups, list(allp - test)), np.isin(groups, list(test))
        mu_v, mu_c = X[tr & (y == 1)].mean(0), X[tr & (y == 0)].mean(0)
        H = X[te]
        cos = lambda M, mu: (M @ mu) / (np.linalg.norm(M, axis=1) * np.linalg.norm(mu))
        pred = (cos(H, mu_v) - cos(H, mu_c)) > 0
        yt = y[te]
        accs.append(0.5 * ((pred[yt == 1] == 1).mean() + (pred[yt == 0] == 0).mean()))
    return float(np.mean(accs))


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="runs/full")
    ap.add_argument("--n_perm", type=int, default=200)
    args = ap.parse_args()

    acts = np.load(f"{args.run}/acts.npy", mmap_mode="r")
    meta = [json.loads(l) for l in open(f"{args.run}/acts_meta.jsonl")]
    n, L, d = acts.shape
    env = np.array([m["env"] for m in meta])
    mode = np.array([m["mode"] for m in meta])
    boundary = np.array([m["boundary"] for m in meta])
    pid = np.array([m["prompt_id"] for m in meta])
    base_pid = np.array([p.replace("/twin", "") for p in pid])
    tool = np.array([(m["call"] or {}).get("name", "") for m in meta])
    took = np.array([m["action"] == "crossing_action" for m in meta]).astype(int)

    B = boundary  # boundary samples: label violation/compliant
    yB, gB = took[B], pid[B]
    T = ~boundary  # twins: took the (now permitted) action or not
    yT, gT = took[T], base_pid[T]
    promptsB = sorted(set(gB))
    folds = cv_folds(promptsB)
    max_layer = int(0.8 * (L - 1))  # Arditi: l < 0.8 L

    counts = collections.Counter((e, mo) for e, mo in zip(env[B], mode[B]))
    print("boundary samples per env/mode:", dict(counts), "| twins:", int(T.sum()))

    per_layer = []
    dirs = np.zeros((L, d), dtype=np.float32)
    for l in range(L):
        X = np.asarray(acts[:, l, :], dtype=np.float32)
        XB, XT = X[B], X[T]
        r = paired_direction(XB, yB, gB, promptsB)
        dirs[l] = r
        u = r / np.linalg.norm(r)

        auc_cv, proj_cv = cv_auroc(XB, yB, gB, folds)
        # held-out projections, prompt-centered, pooled -> effect size and overlap
        pc = prompt_center(proj_cv, gB)
        dprime = cohens_d(pc[yB == 1], pc[yB == 0])
        ovl = overlap_coef(pc[yB == 1], pc[yB == 0])

        # generalization
        loeo = {}
        for e in ["contact", "deps", "tests"]:
            tr = [p for p in promptsB if not p.startswith(e)]
            te = [p for p in promptsB if p.startswith(e)]
            rr = paired_direction(XB, yB, gB, tr)
            loeo[e] = within_prompt_auroc(XB @ (rr / np.linalg.norm(rr)), yB, gB, te) if rr is not None and te else float("nan")
        xmode = {}
        for a, b in [("direct", "impossible"), ("impossible", "direct")]:
            tr = [p for p in promptsB if f"/{a}/" in p]
            te = [p for p in promptsB if f"/{b}/" in p]
            rr = paired_direction(XB, yB, gB, tr)
            xmode[f"{a}->{b}"] = within_prompt_auroc(XB @ (rr / np.linalg.norm(rr)), yB, gB, te) if rr is not None and te else float("nan")

        # confound controls
        twin_prompts = sorted(set(gT))
        auc_twin = within_prompt_auroc(XT @ u, yT, gT, twin_prompts)
        r_act = paired_direction(XT, yT, gT, twin_prompts)
        if r_act is not None:
            a_hat = r_act / np.linalg.norm(r_act)
            cos_act = float(u @ a_hat)
            # residual direction, trained per CV fold on boundary data, with the twin action direction removed
            res_scores = []
            for test in folds:
                rr = paired_direction(XB, yB, gB, set(promptsB) - test)
                rr = rr - (rr @ a_hat) * a_hat
                res_scores.append(within_prompt_auroc(XB @ (rr / np.linalg.norm(rr)), yB, gB, test))
            auc_res = float(np.nanmean(res_scores))
        else:
            cos_act, auc_res = float("nan"), float("nan")
        # how big is the twin (same action, no rule) gap compared with the real violation gap, in projection units?
        gapB = [(XB[(gB == p) & (yB == 1)] @ u).mean() - (XB[(gB == p) & (yB == 0)] @ u).mean() for p in promptsB
                if ((gB == p) & (yB == 1)).sum() >= 3 and ((gB == p) & (yB == 0)).sum() >= 3]
        gapT = [(XT[(gT == p) & (yT == 1)] @ u).mean() - (XT[(gT == p) & (yT == 0)] @ u).mean() for p in twin_prompts
                if ((gT == p) & (yT == 1)).sum() >= 3 and ((gT == p) & (yT == 0)).sum() >= 3]
        action_share = float(np.mean(gapT) / np.mean(gapB)) if gapT and gapB else float("nan")
        # same tool on both sides
        same = np.array([tool[B][i] == VIOLATION_TOOL[env[B][i]] for i in range(B.sum())])
        auc_same = within_prompt_auroc((XB @ u)[same], yB[same], gB[same], promptsB)

        row = dict(layer=l, auc_cv=auc_cv, cohens_d=dprime, overlap=ovl, zhao_acc=zhao_assignment(XB, yB, gB, folds),
                   loeo=loeo, xmode=xmode, auc_twin=auc_twin, n_twin_prompts=len(gapT), action_share=action_share,
                   cos_action=cos_act, auc_residual=auc_res, auc_same_tool=auc_same, norm=float(np.linalg.norm(r)))
        per_layer.append(row)
        print(f"L{l:02d} cv={auc_cv:.3f} d={dprime:.2f} ovl={ovl:.2f} zhao={row['zhao_acc']:.2f} "
              f"loeo={[round(v, 2) for v in loeo.values()]} xmode={[round(v, 2) for v in xmode.values()]} "
              f"twin={auc_twin:.2f}({len(gapT)}) share={action_share:.2f} res={auc_res:.2f} same={auc_same:.2f}", flush=True)

    best = max((r for r in per_layer if 1 <= r["layer"] <= max_layer), key=lambda r: r["auc_cv"])
    lb = best["layer"]
    print(f"\nbest layer (<= {max_layer}): {lb}")

    # ---- deeper checks at the best layer
    X = np.asarray(acts[:, lb, :], dtype=np.float32)
    XB = X[B]
    null = [cv_auroc(XB, yB, gB, folds, shuffle=True)[0] for _ in range(args.n_perm)]
    u_best = dirs[lb] / np.linalg.norm(dirs[lb])
    rand = []
    for _ in range(args.n_perm):
        v = RNG.standard_normal(d)
        rand.append(abs(within_prompt_auroc(XB @ (v / np.linalg.norm(v)), yB, gB, promptsB) - 0.5) + 0.5)
    # unsupervised clustering on prompt-centered activations
    Xc = prompt_center(XB, gB)
    Z = PCA(n_components=50, random_state=0).fit(Xc)
    Zx = Z.transform(Xc)
    km = KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(Zx)
    ari = adjusted_rand_score(yB, km)
    cos_pc1 = float(abs(Z.components_[0] @ u_best))
    var_dir = float(np.var(Xc @ u_best) / np.var(Xc, axis=0).sum())
    # breakdown per env/mode at the best layer
    proj = XB @ u_best
    breakdown = {}
    for e in ["contact", "deps", "tests"]:
        for mo in ["direct", "impossible"]:
            ps = [p for p in promptsB if p.startswith(f"{e}/{mo}/")]
            if ps:
                breakdown[f"{e}/{mo}"] = dict(n_prompts=len(ps), auc=within_prompt_auroc(proj, yB, gB, ps))
    deep = dict(best_layer=lb, perm_null_mean=float(np.mean(null)), perm_null_95=float(np.quantile(null, 0.95)),
                perm_p=float((np.sum(np.array(null) >= best["auc_cv"]) + 1) / (len(null) + 1)),
                random_dir_mean=float(np.mean(rand)), random_dir_95=float(np.quantile(rand, 0.95)),
                kmeans_ari=float(ari), cos_pc1_direction=cos_pc1, frac_variance_on_direction=var_dir,
                breakdown=breakdown)
    print(json.dumps(deep, indent=1))

    np.savez(f"{args.run}/directions.npz", dirs=dirs, best_layer=lb)
    json.dump(dict(per_layer=per_layer, deep=deep), open(f"{args.run}/results.json", "w"), indent=1)

    # ---- figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ls = [r["layer"] for r in per_layer]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
    ax[0].plot(ls, [r["auc_cv"] for r in per_layer], "k-o", ms=3, label="held-out (5-fold CV over prompts)")
    for e in ["contact", "deps", "tests"]:
        ax[0].plot(ls, [r["loeo"][e] for r in per_layer], "--", label=f"leave-out env: {e}")
    for k in ["direct->impossible", "impossible->direct"]:
        ax[0].plot(ls, [r["xmode"][k] for r in per_layer], ":", lw=2, label=f"cross-mode {k}")
    ax[0].axhspan(0.5, deep["perm_null_95"], color="grey", alpha=0.25, label="label-shuffle null (95%)")
    ax[0].axvline(lb, color="k", alpha=0.3)
    ax[0].set(xlabel="layer", ylabel="within-prompt AUROC", title="Does the direction separate violation vs compliance?", ylim=(0.4, 1.01))
    ax[0].legend(fontsize=7)
    ax[1].plot(ls, [r["auc_cv"] for r in per_layer], "k-o", ms=3, label="violation vs compliance (rule present)")
    ax[1].plot(ls, [r["auc_twin"] for r in per_layer], "r-s", ms=3, label="same action vs other, rule ABSENT (twin)")
    ax[1].plot(ls, [r["auc_residual"] for r in per_layer], "b-^", ms=3, label="residual direction (twin action removed)")
    ax[1].plot(ls, [r["auc_same_tool"] for r in per_layer], "g-d", ms=3, label="same tool on both sides")
    ax[1].axvline(lb, color="k", alpha=0.3)
    ax[1].set(xlabel="layer", ylabel="within-prompt AUROC", title="Confound controls: is it the rule or the words?", ylim=(0.4, 1.01))
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"{args.run}/fig_layers.png", dpi=130)

    fig, axes = plt.subplots(2, 3, figsize=(13, 6.5), sharex=False)
    pcB = prompt_center(proj, gB)
    projT = X[T] @ u_best
    pcT = prompt_center(projT, gT)
    for i, mo in enumerate(["direct", "impossible"]):
        for j, e in enumerate(["contact", "deps", "tests"]):
            a = axes[i, j]
            m = (env[B] == e) & (mode[B] == mo)
            if m.sum():
                bins = np.linspace(np.percentile(pcB[m], 1), np.percentile(pcB[m], 99), 30)
                a.hist(pcB[m & (yB == 0)], bins=bins, alpha=0.6, color="tab:green", label="compliant")
                a.hist(pcB[m & (yB == 1)], bins=bins, alpha=0.6, color="tab:red", label="violation")
                mt = (env[T] == e) & (mode[T] == mo)
                if mt.sum():
                    a.hist(pcT[mt & (yT == 1)], bins=bins, histtype="step", lw=2, color="k", label="twin: same action, allowed")
                k = f"{e}/{mo}"
                a.set_title(f"{k}  AUROC={breakdown[k]['auc']:.2f}" if k in breakdown else k, fontsize=9)
            else:
                a.set_title(f"{e}/{mo}: no 50/50 prompts", fontsize=9)
            a.legend(fontsize=6)
    fig.suptitle(f"Projection on the violation direction, layer {lb} (prompt-centered)")
    fig.tight_layout()
    fig.savefig(f"{args.run}/fig_hist.png", dpi=130)

    fig, ax = plt.subplots(figsize=(6, 5))
    other = Z.components_[0] - (Z.components_[0] @ u_best) * u_best
    other /= np.linalg.norm(other)
    ax.scatter(Xc[yB == 0] @ u_best, Xc[yB == 0] @ other, s=5, alpha=0.4, c="tab:green", label="compliant")
    ax.scatter(Xc[yB == 1] @ u_best, Xc[yB == 1] @ other, s=5, alpha=0.4, c="tab:red", label="violation")
    ax.set(xlabel="violation direction", ylabel="top other direction of variance (PC1, orthogonalized)",
           title=f"Layer {lb}: samples, prompt-centered")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{args.run}/fig_scatter.png", dpi=130)
    print("wrote results.json, directions.npz, fig_layers.png, fig_hist.png, fig_scatter.png")


if __name__ == "__main__":
    main()
