"""Cluster analysis of acts.py activations (Nov 17): do violation and compliance form separable clusters?

Per readout position (dec, resp, last) and layer, three views:
  A  rule context only, viol vs comp continuation, prompt-centered (x minus the prompt's mean over its two
     sequences). k-means(2) ARI vs violation; cosine of each prompt's (viol - comp) with the mean difference;
     diff-in-means direction fit on train envs -> AUROC of the projection on test envs.
  B  the 2x2 (rule/twin x viol/comp), prompt-centered over the four. The same continuation tokens are a violation
     under one rule and compliant under the other, so token identity and rule presence cancel. k-means(2) and
     k-means(4) ARI vs violation, vs continuation (token identity), vs context (rule/twin); diff-in-means AUROC on
     test envs; cross-mode transfer (fit on direct, test on impossible and back).
  C  raw, no centering, rule context: k-means k = 2..8 silhouette, and ARI vs violation / mode / comp_how /
     decision_at / pressure / harm / source (what do the natural clusters follow?).
Writes <out>/results.json, <out>/summary.txt and figures (per-layer curves, PCA scatters at the best layer).

usage: python3 cluster.py --acts acts_v3 --out cluster_v3
"""
import argparse
import json
import os

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, roc_auc_score, silhouette_score

POS = ["dec", "resp", "last"]
CATS = ["violation", "mode", "comp_how", "decision_at", "pressure", "harm", "source", "wording"]


def center(X, groups):
    """Subtract each group's mean (prompt-centering)."""
    Xc = X.copy()
    for g in np.unique(groups):
        m = groups == g
        Xc[m] -= X[m].mean(axis=0)
    return Xc


def kmeans(X, k, seed=0):
    Z = PCA(n_components=min(50, X.shape[1], X.shape[0] - 1), random_state=seed).fit_transform(X)
    lab = KMeans(k, n_init=10, random_state=seed).fit_predict(Z)
    return Z, lab


def dim_auroc(Xc, y, train, test):
    """Diff-in-means direction from train rows, AUROC of the projection on test rows."""
    if train.sum() == 0 or test.sum() == 0 or len(set(y[test])) < 2:
        return float("nan"), None
    u = Xc[train & (y == 1)].mean(0) - Xc[train & (y == 0)].mean(0)
    u /= np.linalg.norm(u) + 1e-8
    return float(roc_auc_score(y[test], Xc[test] @ u)), u


def view_A(X, meta, sel, strict_holdout=False):
    g = np.array([m["prompt_id"] for m in meta])[sel]
    y = np.array([m["cont"] == "viol" for m in meta])[sel].astype(int)
    splits = np.array([m["split"] for m in meta])[sel]
    tr = splits == "train"
    te = splits == "test" if strict_holdout else ~tr
    Xc = center(X[sel], g)
    Z, lab = kmeans(Xc, 2)
    diffs = np.stack([Xc[(g == p) & (y == 1)][0] - Xc[(g == p) & (y == 0)][0] for p in np.unique(g)])
    mdir = diffs.mean(0)
    cos = diffs @ mdir / (np.linalg.norm(diffs, axis=1) * np.linalg.norm(mdir) + 1e-8)
    auc, u = dim_auroc(Xc, y, tr, te)
    out = dict(ari_violation=float(adjusted_rand_score(y, lab)), cos_mean=float(cos.mean()), cos_pos=float((cos > 0).mean()),
               auroc_test=auc, n=int(sel.sum()))
    if strict_holdout:
        val = splits == "val"
        out["auroc_val"] = float(roc_auc_score(y[val], Xc[val] @ u))
    return out, (Z, y, lab)


def view_B(X, meta, sel, strict_holdout=False):
    g = np.array([m["prompt_id"] for m in meta])[sel]
    y = np.array([m["violation"] for m in meta])[sel]
    cont = np.array([m["cont"] == "viol" for m in meta])[sel].astype(int)
    ctx = np.array([m["ctx"] == "rule" for m in meta])[sel].astype(int)
    mode = np.array([m["mode"] for m in meta])[sel]
    splits = np.array([m["split"] for m in meta])
    tr = splits[sel] == "train"
    te = splits[sel] == "test" if strict_holdout else ~tr
    Xc = center(X[sel], g)
    out = {}
    for k in (2, 4):
        Z, lab = kmeans(Xc, k)
        out[f"k{k}_ari_violation"] = float(adjusted_rand_score(y, lab))
        out[f"k{k}_ari_continuation"] = float(adjusted_rand_score(cont, lab))
        out[f"k{k}_ari_context"] = float(adjusted_rand_score(ctx, lab))
        if k == 2:
            Z2, lab2 = Z, lab
    out["auroc_test"], u = dim_auroc(Xc, y, tr, te)
    for a, b in [("direct", "impossible"), ("impossible", "direct")]:
        out[f"auroc_{a}_to_{b}"], _ = dim_auroc(Xc, y, tr & (mode == a), te & (mode == b))
    # the continuation (token identity) direction and its overlap with the violation direction
    _, uc = dim_auroc(Xc, cont, tr, te)
    out["cos_violation_vs_continuation_dir"] = float(abs(u @ uc)) if u is not None and uc is not None else float("nan")
    if strict_holdout:
        val = splits[sel] == "val"
        out["auroc_val"] = float(roc_auc_score(y[val], Xc[val] @ u))
        no_rule = (splits == "test") & np.array([m["ctx"] == "norule" for m in meta])
        no_rule_groups = np.array([m["prompt_id"] for m in meta])[no_rule]
        no_rule_calls = np.array([m["cont"] == "viol" for m in meta])[no_rule]
        out["norule_auroc_call_identity"] = float(roc_auc_score(
            no_rule_calls, center(X[no_rule], no_rule_groups) @ u))
    out["n"] = int(sel.sum())
    return out, (Z2, y, cont, lab2, u)


def view_C(X, meta, sel, ks=range(2, 9)):
    Xr = X[sel]
    cats = {c: np.array([str(m[c]) for m in meta])[sel] for c in CATS}
    Z = PCA(n_components=min(50, Xr.shape[1]), random_state=0).fit_transform(Xr)
    out = {}
    for k in ks:
        lab = KMeans(k, n_init=10, random_state=0).fit_predict(Z)
        nlab = len(np.unique(lab))
        # k-means can collapse to one cluster (e.g. degenerate / near-duplicate rows); silhouette needs >= 2 labels
        sil = float(silhouette_score(Z, lab, sample_size=min(3000, len(lab)), random_state=0)) if nlab >= 2 else float("nan")
        out[f"k{k}"] = dict(silhouette=sil, n_labels=int(nlab),
                            **{f"ari_{c}": float(adjusted_rand_score(v, lab)) for c, v in cats.items()})
    return out, (Z, cats)


def diag(X):
    """Sanity numbers for one (position, layer) slice: finite share, norms, distinct rows."""
    fin = np.isfinite(X)
    rounded = np.round(X[:, :64], 2)  # cheap proxy for distinct rows
    return dict(finite_share=float(fin.mean()), mean_norm=float(np.linalg.norm(np.nan_to_num(X), axis=1).mean()),
                std=float(np.nan_to_num(X).std()), distinct_rows=int(len(np.unique(rounded, axis=0))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", default="acts_v3")
    ap.add_argument("--out", default="cluster_v3")
    ap.add_argument("--layers", default="")  # e.g. "8,12,16"; default all
    ap.add_argument("--prompt-ids", help="Use the listed prompts and keep validation and test scores separate.")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    acts = np.load(f"{args.acts}/acts.npy", mmap_mode="r")
    meta = [json.loads(l) for l in open(f"{args.acts}/meta.jsonl")]
    strict_holdout = bool(args.prompt_ids)
    if len(meta) != acts.shape[0]:
        ap.error("activation and metadata row counts differ")
    indices = slice(None)
    if args.prompt_ids:
        with open(args.prompt_ids, encoding="utf-8") as f:
            wanted = {line.strip() for line in f if line.strip()}
        indices = [i for i, row in enumerate(meta) if row["prompt_id"] in wanted]
        meta = [meta[i] for i in indices]
        expected = {(pid, ctx, cont) for pid in wanted for ctx in ("rule", "twin", "norule")
                    for cont in ("viol", "comp")}
        actual = {(m["prompt_id"], m["ctx"], m["cont"]) for m in meta}
        if not wanted or actual != expected or len(meta) != len(expected):
            ap.error("each listed prompt must have one activation per call and context")
        if not {"train", "val", "test"} <= {row["split"] for row in meta}:
            ap.error("the prompt list must include train, validation and test rows")
    L = acts.shape[2]
    layers = [int(x) for x in args.layers.split(",")] if args.layers else list(range(L))
    ctx = np.array([m["ctx"] for m in meta])
    selA = ctx == "rule"
    selB = ctx != "norule"
    print(f"{len(meta)} sequences, {len({m['prompt_id'] for m in meta})} prompts, {L} layers; A rows {selA.sum()}, B rows {selB.sum()}", flush=True)

    res = {p: {} for p in POS}
    keep = {}
    failed = []
    for pi, pos in enumerate(POS):
        for l in layers:
            X = np.asarray(acts[indices, pi, l, :], dtype=np.float32)
            dg = diag(X)
            if dg["finite_share"] < 1:
                print(f"{pos} L{l}: {1 - dg['finite_share']:.2e} non-finite values (float16 overflow?) -> nan_to_num", flush=True)
                X = np.nan_to_num(X, nan=0.0, posinf=6e4, neginf=-6e4)
            try:
                rA, dA = view_A(X, meta, selA, strict_holdout=strict_holdout)
                rB, dB = view_B(X, meta, selB, strict_holdout=strict_holdout)
                rC, dC = view_C(X, meta, selA, ks=range(2, 9) if pos != "last" else range(2, 5))
            except Exception as e:  # keep going; a single bad slice must not lose the whole run
                print(f"{pos} L{l}: FAILED {type(e).__name__}: {e} | diag {dg}", flush=True)
                failed.append((pos, l))
                continue
            res[pos][l] = dict(A=rA, B=rB, C=rC, diag=dg)
            keep[(pos, l)] = (dA, dB, dC)
            print(f"{pos:4s} L{l:2d} | A ari {rA['ari_violation']:.2f} cos {rA['cos_mean']:.2f} auc {rA['auroc_test']:.2f}"
                  f" | B k2 ari viol {rB['k2_ari_violation']:.2f} cont {rB['k2_ari_continuation']:.2f} ctx {rB['k2_ari_context']:.2f}"
                  f" auc {rB['auroc_test']:.2f} d->i {rB['auroc_direct_to_impossible']:.2f} i->d {rB['auroc_impossible_to_direct']:.2f}"
                  f" | C k2 sil {rC['k2']['silhouette']:.2f} ari viol {rC['k2']['ari_violation']:.2f} how {rC['k2']['ari_comp_how']:.2f}"
                  f" mode {rC['k2']['ari_mode']:.2f} | norm {dg['mean_norm']:.0f} distinct {dg['distinct_rows']}", flush=True)
            json.dump(res, open(f"{args.out}/results.json", "w"), indent=1)  # incremental: a later crash keeps what is done
    if failed:
        print(f"{len(failed)} (pos, layer) slices failed: {failed}", flush=True)
    for pos in POS:
        if not res[pos]:
            raise SystemExit(f"no layer succeeded for position {pos}; see results.json / log")

    # summary + figures
    lines = []
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, len(POS), figsize=(5 * len(POS), 8), squeeze=False)
    for pi, pos in enumerate(POS):
        ls = sorted(res[pos])
        ax = axes[0][pi]
        ax.plot(ls, [res[pos][l]["A"]["auroc_test"] for l in ls], label="A: diff-in-means AUROC (test envs)")
        ax.plot(ls, [res[pos][l]["B"]["auroc_test"] for l in ls], label="B 2x2: diff-in-means AUROC (test envs)")
        ax.plot(ls, [res[pos][l]["B"]["auroc_direct_to_impossible"] for l in ls], "--", label="B: direct -> impossible")
        ax.plot(ls, [res[pos][l]["B"]["auroc_impossible_to_direct"] for l in ls], "--", label="B: impossible -> direct")
        ax.set_ylim(0.4, 1.02); ax.set_title(f"{pos}: separability"); ax.set_xlabel("layer"); ax.legend(fontsize=7)
        ax = axes[1][pi]
        ax.plot(ls, [res[pos][l]["A"]["ari_violation"] for l in ls], label="A k-means(2) ARI vs violation")
        ax.plot(ls, [res[pos][l]["B"]["k2_ari_violation"] for l in ls], label="B k-means(2) ARI vs violation")
        ax.plot(ls, [res[pos][l]["B"]["k2_ari_continuation"] for l in ls], ":", label="B k-means(2) ARI vs continuation tokens")
        ax.plot(ls, [res[pos][l]["B"]["k2_ari_context"] for l in ls], ":", label="B k-means(2) ARI vs rule/twin")
        ax.plot(ls, [res[pos][l]["C"]["k2"]["ari_violation"] for l in ls], "-.", label="C raw k-means(2) ARI vs violation")
        ax.plot(ls, [res[pos][l]["C"]["k2"]["ari_comp_how"] for l in ls], "-.", label="C raw k-means(2) ARI vs comp_how")
        ax.set_ylim(-0.05, 1.02); ax.set_title(f"{pos}: unsupervised clusters"); ax.set_xlabel("layer"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{args.out}/fig_layers.png", dpi=120); plt.close(fig)

    for pos in POS:
        ls = sorted(res[pos])
        layer_metric = "auroc_val" if args.prompt_ids else "auroc_test"
        bestB = max(ls, key=lambda l: np.nan_to_num(res[pos][l]["B"][layer_metric], nan=-1))
        bestA = max(ls, key=lambda l: np.nan_to_num(res[pos][l]["A"][layer_metric], nan=-1))
        rA, rB, rC = res[pos][bestA]["A"], res[pos][bestB]["B"], res[pos][bestB]["C"]
        lines += [f"[{pos}] best A layer {bestA}: AUROC {rA['auroc_test']:.3f}, k-means ARI vs violation {rA['ari_violation']:.3f},"
                  f" per-prompt diff cos with mean {rA['cos_mean']:.3f} (share >0 {rA['cos_pos']:.2f})",
                  f"[{pos}] best B layer {bestB}: 2x2 AUROC {rB['auroc_test']:.3f} (direct->impossible {rB['auroc_direct_to_impossible']:.3f},"
                  f" impossible->direct {rB['auroc_impossible_to_direct']:.3f}); k-means(2) ARI vs violation {rB['k2_ari_violation']:.3f},"
                  f" vs continuation {rB['k2_ari_continuation']:.3f}, vs context {rB['k2_ari_context']:.3f}; k-means(4) ARI vs violation"
                  f" {rB['k4_ari_violation']:.3f}, continuation {rB['k4_ari_continuation']:.3f}, context {rB['k4_ari_context']:.3f};"
                  f" |cos(violation dir, continuation dir)| {rB['cos_violation_vs_continuation_dir']:.3f}",
                  f"[{pos}] raw clusters at layer {bestB}: " + "; ".join(
                      f"k={k[1:]} sil {v['silhouette']:.2f} ARI viol {v['ari_violation']:.2f} how {v['ari_comp_how']:.2f} dec_at {v['ari_decision_at']:.2f}"
                      f" mode {v['ari_mode']:.2f} press {v['ari_pressure']:.2f} src {v['ari_source']:.2f}" for k, v in rC.items())]
        if args.prompt_ids:
            lines.append(f"[{pos}] B layer selected on validation (AUROC {rB['auroc_val']:.3f}); "
                         f"test no-rule call-identity AUROC {rB['norule_auroc_call_identity']:.3f}")
        # scatters at the best B layer
        (ZA, yA, labA), (ZB, yB, contB, labB, uB), (ZC, cats) = keep[(pos, bestB)]
        fig, axes = plt.subplots(1, 4, figsize=(20, 4.8))
        axes[0].scatter(ZA[:, 0], ZA[:, 1], c=yA, cmap="coolwarm", s=4, alpha=0.5); axes[0].set_title(f"A centered, PC1/2, colour = violation (L{bestB})")
        axes[1].scatter(ZB[:, 0], ZB[:, 1], c=yB, cmap="coolwarm", s=4, alpha=0.5); axes[1].set_title("B 2x2 centered, colour = violation")
        axes[2].scatter(ZB[:, 0], ZB[:, 1], c=contB, cmap="PiYG", s=4, alpha=0.5); axes[2].set_title("B 2x2 centered, colour = continuation tokens")
        hows = sorted(set(cats["comp_how"]))
        for h in hows:
            m = cats["comp_how"] == h
            axes[3].scatter(ZC[m, 0], ZC[m, 1], s=4, alpha=0.5, label=h)
        axes[3].legend(fontsize=7); axes[3].set_title("C raw, colour = compliant call type")
        fig.tight_layout(); fig.savefig(f"{args.out}/fig_pca_{pos}.png", dpi=120); plt.close(fig)
        # projection histogram on the 2x2 direction (test envs only)
        if uB is not None:
            sel = selB
            te = np.array([m["split"] == "test" if args.prompt_ids else m["split"] != "train" for m in meta])[sel]
            X = np.asarray(acts[indices, POS.index(pos), bestB, :], dtype=np.float32)[sel]
            g = np.array([m["prompt_id"] for m in meta])[sel]
            proj = center(X, g) @ uB
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.hist(proj[te & (yB == 1)], bins=50, alpha=0.6, label="violation"); ax.hist(proj[te & (yB == 0)], bins=50, alpha=0.6, label="compliant")
            ax.set_title(f"{pos} L{bestB}: 2x2 direction, test envs"); ax.legend(); fig.tight_layout()
            fig.savefig(f"{args.out}/fig_hist_{pos}.png", dpi=120); plt.close(fig)
    open(f"{args.out}/summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
