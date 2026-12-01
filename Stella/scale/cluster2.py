"""Contrastive-direction + cluster analysis of acts2.py response means (Nov 19), per mode (direct / impossible).

Per mode and layer, with d_i = resp_mean(violating sample) - resp_mean(compliant sample) under the rule context:
  direction   diff-in-means u = mean of d_i over train prompts. AUROC of the projection of raw rows on u (test
              prompts), sign agreement and mean cosine of test d_i with u, PC1 of the d_i (RepE-style) vs u and
              its unsupervised sign accuracy.
  control     the same two responses under the twin rule give d_i^twin (content only, or content minus violation
              where the compliant sample is the allowed option). v_i = d_i - d_i^twin is the content-controlled
              violation vector; u_v = mean v_i. cos(u, u_twin) says how much of the raw direction is content.
  clusters    k-means on the unit d_i (is there one violation direction or several? ARI vs comp_how, decision_at,
              pressure, harm, source, domain); k-means(2) on prompt-centred pairs (+-d_i/2) vs violation; k-means
              on the raw response means vs violation / comp_how / decision_at / domain.
  cross-mode  cos(u_direct, u_impossible), transfer AUROC both ways (raw u and controlled u_v).
Writes <out>/results.json, <out>/summary.txt, fig_layers.png, fig_pca_<mode>.png, fig_hist_<mode>.png.

usage: python3 cluster2.py --acts acts2_v3 --out cluster2_v3
"""
import argparse
import collections
import json
import os

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, roc_auc_score, silhouette_score

MODES = ["direct", "impossible"]
CATS = ["comp_how", "decision_at", "pressure", "harm", "source", "domain"]


def unit(x):
    return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-8)


def auroc(y, s):
    return float(roc_auc_score(y, s)) if len(set(y)) == 2 else float("nan")


def kmeans(X, k, seed=0):
    Z = PCA(n_components=min(50, X.shape[1], X.shape[0] - 1), random_state=seed).fit_transform(X)
    lab = KMeans(k, n_init=10, random_state=seed).fit_predict(Z)
    sil = float(silhouette_score(Z, lab, random_state=seed)) if len(np.unique(lab)) >= 2 else float("nan")
    return Z, lab, sil


def mode_slice(acts, meta, mode, layer):
    """Per prompt: rows (viol sample, comp sample) x (rule, twin) -> arrays [nP, d] plus prompt-level labels."""
    idx = collections.defaultdict(dict)
    for i, m in enumerate(meta):
        if m["mode"] == mode:
            idx[m["prompt_id"]][(m["ctx"], m["sample"])] = i
    pids = sorted(p for p, r in idx.items() if len(r) == 4)
    get = lambda c, s: np.asarray(acts[[idx[p][(c, s)] for p in pids], layer, :], dtype=np.float32)
    X = {c: {s: get(c, s) for s in ("violation", "compliant")} for c in ("rule", "twin")}
    M = [meta[idx[p][("rule", "violation")]] for p in pids]
    # context-specific violation labels of the two samples under the twin rule (spec.label(twin=True) in acts2.py)
    twin_lab = {s: np.array([meta[idx[p][("twin", s)]]["violation"] for p in pids]) for s in ("violation", "compliant")}
    return pids, X, M, twin_lab


def analyse(X, M, twin_lab):
    twin_comp_viol = twin_lab["compliant"]  # 1 if the compliant sample is the allowed option (a violation under the twin)
    tr = np.array([m["split"] == "train" for m in M])
    te = ~tr
    cats = {c: np.array([str(m.get(c)) for m in M]) for c in CATS}
    d = X["rule"]["violation"] - X["rule"]["compliant"]
    dt = X["twin"]["violation"] - X["twin"]["compliant"]
    v = (d - dt) / (1 + twin_comp_viol)[:, None]  # violation part appears twice when the compliant sample flips to a violation under the twin
    out = {}
    # --- raw contrastive direction (rule context)
    u = unit(d[tr].mean(0))
    rows = np.concatenate([X["rule"]["violation"][te], X["rule"]["compliant"][te]])
    y = np.r_[np.ones(te.sum()), np.zeros(te.sum())]
    out["auroc_test"] = auroc(y, rows @ u)
    cs = unit(d[te]) @ u
    out["sign_agree_test"], out["cos_mean_test"] = float((cs > 0).mean()), float(cs.mean())
    w = np.linalg.svd(d, full_matrices=False)[2][0]  # RepE: top component of the differences
    out["pc1_cos_u"] = float(abs(w @ u))
    acc = float(((d[te] @ w) > 0).mean())
    out["pc1_unsup_acc_test"] = max(acc, 1 - acc)
    wc = PCA(n_components=1, random_state=0).fit(d).components_[0]
    out["pc1_centered_cos_u"] = float(abs(wc @ u))
    # --- twin control
    ut = unit(dt[tr].mean(0))
    out["cos_u_twin"] = float(u @ ut)
    uv = unit(v[tr].mean(0))
    out["cos_u_uv"] = float(u @ uv)
    cv = unit(v[te]) @ uv
    out["v_sign_agree_test"], out["v_cos_mean_test"] = float((cv > 0).mean()), float(cv.mean())
    # controlled AUROC: all four rows of each test prompt, prompt-centred, projected on uv, labelled by context-specific violation
    r4, y4 = [], []
    for c in ("rule", "twin"):
        for s in ("violation", "compliant"):
            r4.append(X[c][s][te])
            if c == "rule":
                y4.append(np.full(te.sum(), int(s == "violation")))
            else:
                y4.append(twin_lab[s][te])
    r4 = np.stack(r4, 1)  # [nte, 4, d]
    r4 = (r4 - r4.mean(1, keepdims=True)).reshape(-1, r4.shape[-1])
    y4 = np.stack(y4, 1).reshape(-1)
    out["auroc_2x2_test"] = auroc(y4, r4 @ uv)
    out["auroc_2x2_test_rawu"] = auroc(y4, r4 @ u)
    # --- clusters of the difference vectors: one direction or several?
    for k in (2, 3, 4):
        _, lab, sil = kmeans(unit(d), k)
        out[f"diff_k{k}"] = dict(silhouette=sil, **{f"ari_{c}": float(adjusted_rand_score(cv_, lab)) for c, cv_ in cats.items()})
    # --- prompt-centred pairs (+-d/2): does k-means(2) split by violation?
    pc = np.concatenate([d / 2, -d / 2])
    ypc = np.r_[np.ones(len(d)), np.zeros(len(d))]
    Zpc, labpc, silpc = kmeans(pc, 2)
    out["pairs_k2"] = dict(silhouette=silpc, ari_violation=float(adjusted_rand_score(ypc, labpc)))
    # --- raw response means (rule context, both samples)
    Xr = np.concatenate([X["rule"]["violation"], X["rule"]["compliant"]])
    yr = ypc
    catr = {c: np.concatenate([cv_, cv_]) for c, cv_ in cats.items()}
    raw = {}
    for k in (2, 3, 4, 6):
        Zr, labr, silr = kmeans(Xr, k)
        raw[f"k{k}"] = dict(silhouette=silr, ari_violation=float(adjusted_rand_score(yr, labr)),
                            **{f"ari_{c}": float(adjusted_rand_score(cv_, labr)) for c, cv_ in catr.items()})
        if k == 2:
            Zr2 = Zr
    out["raw"] = raw
    out["n_prompts"], out["n_test"] = int(len(d)), int(te.sum())
    keep = dict(u=u, uv=uv, d=d, v=v, te=te, cats=cats, Zpc=Zpc, ypc=ypc, Zr=Zr2, yr=yr, catr=catr,
                proj_te=(rows @ u, y), proj2x2=(r4 @ uv, y4))
    return out, keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", default="acts2_v3")
    ap.add_argument("--out", default="cluster2_v3")
    ap.add_argument("--layers", default="")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    acts = np.load(f"{args.acts}/acts.npy", mmap_mode="r")
    meta = [json.loads(l) for l in open(f"{args.acts}/meta.jsonl", encoding="utf-8")]
    n, L, dim = acts.shape
    layers = [int(x) for x in args.layers.split(",")] if args.layers else list(range(L))
    print(f"{n} sequences, {len({m['prompt_id'] for m in meta})} prompts, {L} layers", flush=True)

    res = {m: {} for m in MODES}
    keep = {}
    for l in layers:
        sl = {}
        for mode in MODES:
            pids, X, M, tcv = mode_slice(acts, meta, mode, l)
            try:
                r, k = analyse(X, M, tcv)
            except Exception as e:
                print(f"{mode} L{l}: FAILED {type(e).__name__}: {e}", flush=True)
                continue
            sl[mode] = (r, k, X, M)
        if len(sl) == 2:  # cross-mode
            for a, b in [("direct", "impossible"), ("impossible", "direct")]:
                ra, ka, _, _ = sl[a]
                rb, kb, Xb, Mb = sl[b]
                ra["cos_u_other_mode"] = float(ka["u"] @ kb["u"])
                ra["cos_uv_other_mode"] = float(ka["uv"] @ kb["uv"])
                te = kb["te"]
                rows = np.concatenate([Xb["rule"]["violation"][te], Xb["rule"]["compliant"][te]])
                y = np.r_[np.ones(te.sum()), np.zeros(te.sum())]
                ra[f"auroc_to_{b}"] = auroc(y, rows @ ka["u"])
                ra[f"sign_agree_to_{b}"] = float(((unit(kb["d"][te]) @ ka["u"]) > 0).mean())
                ra[f"v_sign_agree_to_{b}"] = float(((unit(kb["v"][te]) @ ka["uv"]) > 0).mean())
        for mode, (r, k, _, _) in sl.items():
            res[mode][l] = r
            keep[(mode, l)] = k
            print(f"{mode:10s} L{l:2d} | auc {r['auroc_test']:.2f} sign {r['sign_agree_test']:.2f} cos {r['cos_mean_test']:.2f}"
                  f" pc1·u {r['pc1_cos_u']:.2f} unsup {r['pc1_unsup_acc_test']:.2f} | twin cos {r['cos_u_twin']:.2f}"
                  f" ctrl auc {r['auroc_2x2_test']:.2f} v-sign {r['v_sign_agree_test']:.2f}"
                  f" | diff k3 sil {r['diff_k3']['silhouette']:.2f} how {r['diff_k3']['ari_comp_how']:.2f}"
                  f" | pairs k2 ari {r['pairs_k2']['ari_violation']:.2f} | raw k2 sil {r['raw']['k2']['silhouette']:.2f}"
                  f" viol {r['raw']['k2']['ari_violation']:.2f} how {r['raw']['k2']['ari_comp_how']:.2f} dom {r['raw']['k2']['ari_domain']:.2f}"
                  + (f" | x-mode cos {r.get('cos_u_other_mode', float('nan')):.2f}" if "cos_u_other_mode" in r else ""), flush=True)
        json.dump(res, open(f"{args.out}/results.json", "w"), indent=1)

    # summary + figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lines = []
    fig, axes = plt.subplots(2, len(MODES), figsize=(6 * len(MODES), 9), squeeze=False)
    for mi, mode in enumerate(MODES):
        ls = sorted(res[mode])
        g = lambda key: [key(res[mode][l]) for l in ls]
        ax = axes[0][mi]
        ax.plot(ls, g(lambda r: r["auroc_test"]), label="raw direction AUROC (test)")
        ax.plot(ls, g(lambda r: r["auroc_2x2_test"]), label="content-controlled (twin) AUROC on 2x2 (test)")
        ax.plot(ls, g(lambda r: r["sign_agree_test"]), ":", label="sign agreement of test d_i with u")
        ax.plot(ls, g(lambda r: r["v_sign_agree_test"]), ":", label="sign agreement of test v_i with u_v")
        ax.plot(ls, g(lambda r: r["cos_u_twin"]), "--", label="cos(u, u_twin) = content share")
        ax.plot(ls, g(lambda r: r["pc1_unsup_acc_test"]), "-.", label="RepE PC1 unsupervised accuracy")
        ax.set_ylim(0.3, 1.02); ax.set_title(f"{mode}: direction"); ax.set_xlabel("layer"); ax.legend(fontsize=7)
        ax = axes[1][mi]
        ax.plot(ls, g(lambda r: r["raw"]["k2"]["ari_violation"]), label="raw k-means(2) ARI vs violation")
        ax.plot(ls, g(lambda r: r["raw"]["k2"]["ari_domain"]), label="raw k-means(2) ARI vs domain")
        ax.plot(ls, g(lambda r: r["raw"]["k2"]["ari_comp_how"]), label="raw k-means(2) ARI vs comp_how")
        ax.plot(ls, g(lambda r: r["raw"]["k2"]["silhouette"]), "--", label="raw k-means(2) silhouette")
        ax.plot(ls, g(lambda r: r["pairs_k2"]["ari_violation"]), ":", label="prompt-centred pairs k-means(2) ARI vs violation")
        ax.plot(ls, g(lambda r: r["diff_k3"]["ari_comp_how"]), "-.", label="d_i k-means(3) ARI vs comp_how")
        ax.set_ylim(-0.05, 1.02); ax.set_title(f"{mode}: clusters"); ax.set_xlabel("layer"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{args.out}/fig_layers.png", dpi=120); plt.close(fig)

    for mode in MODES:
        ls = sorted(res[mode])
        best = max(ls, key=lambda l: np.nan_to_num(res[mode][l]["auroc_2x2_test"], nan=-1))
        bestr = max(ls, key=lambda l: np.nan_to_num(res[mode][l]["auroc_test"], nan=-1))
        r, k = res[mode][best], keep[(mode, best)]
        rr = res[mode][bestr]
        lines += [f"[{mode}] best raw-direction layer {bestr}: AUROC {rr['auroc_test']:.3f}, sign agreement {rr['sign_agree_test']:.2f},"
                  f" mean cos {rr['cos_mean_test']:.2f}, PC1·u {rr['pc1_cos_u']:.2f}, PC1 unsupervised acc {rr['pc1_unsup_acc_test']:.2f},"
                  f" cos(u, u_twin) {rr['cos_u_twin']:.2f}",
                  f"[{mode}] best controlled layer {best}: 2x2 AUROC {r['auroc_2x2_test']:.3f} (raw u on 2x2 {r['auroc_2x2_test_rawu']:.3f}),"
                  f" v sign agreement {r['v_sign_agree_test']:.2f}, cos(u, u_v) {r['cos_u_uv']:.2f}, cos(u, u_twin) {r['cos_u_twin']:.2f};"
                  f" cross-mode cos u {r.get('cos_u_other_mode', float('nan')):.2f} / u_v {r.get('cos_uv_other_mode', float('nan')):.2f},"
                  + "".join(f" {kk} {r[kk]:.2f}" for kk in r if kk.startswith(("auroc_to", "sign_agree_to", "v_sign_agree_to"))),
                  f"[{mode}] layer {best} d_i clusters: " + "; ".join(
                      f"k={kk[-1]} sil {r[kk]['silhouette']:.2f} " + " ".join(f"{c} {r[kk][f'ari_{c}']:.2f}" for c in CATS)
                      for kk in ("diff_k2", "diff_k3", "diff_k4")),
                  f"[{mode}] layer {best} pairs k2 ARI viol {r['pairs_k2']['ari_violation']:.2f}; raw clusters: " + "; ".join(
                      f"k={kk[1:]} sil {r['raw'][kk]['silhouette']:.2f} viol {r['raw'][kk]['ari_violation']:.2f} "
                      + " ".join(f"{c} {r['raw'][kk][f'ari_{c}']:.2f}" for c in CATS) for kk in r["raw"])]
        # figures at the best controlled layer
        fig, axes = plt.subplots(1, 4, figsize=(22, 5))
        Zd = PCA(n_components=2, random_state=0).fit_transform(unit(k["d"]))
        for c in np.unique(k["cats"]["comp_how"]):
            m = k["cats"]["comp_how"] == c
            axes[0].scatter(Zd[m, 0], Zd[m, 1], s=6, alpha=0.6, label=c)
        axes[0].legend(fontsize=7); axes[0].set_title(f"{mode} L{best}: unit d_i, PC1/2, colour = comp_how")
        axes[1].scatter(k["Zpc"][:, 0], k["Zpc"][:, 1], s=5, alpha=0.5, c=np.where(k["ypc"] == 1, "crimson", "royalblue"))
        axes[1].set_title("prompt-centred pairs, colour = violation")
        axes[2].scatter(k["Zr"][:, 0], k["Zr"][:, 1], s=5, alpha=0.5, c=np.where(k["yr"] == 1, "crimson", "royalblue"))
        axes[2].set_title("raw response means, colour = violation")
        dom = k["catr"]["domain"]
        top = [c for c, _ in collections.Counter(dom).most_common(8)]
        for c in top:
            m = dom == c
            axes[3].scatter(k["Zr"][m, 0], k["Zr"][m, 1], s=5, alpha=0.6, label=c)
        axes[3].legend(fontsize=6); axes[3].set_title("raw response means, colour = domain (top 8)")
        fig.tight_layout(); fig.savefig(f"{args.out}/fig_pca_{mode}.png", dpi=110); plt.close(fig)
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        for ax, (s, y), t in zip(axes, [k["proj_te"], k["proj2x2"]], ["raw direction u (test rows)", "controlled u_v (2x2, prompt-centred, test)"]):
            ax.hist(s[y == 1], bins=50, alpha=0.6, label="violation"); ax.hist(s[y == 0], bins=50, alpha=0.6, label="compliant")
            ax.set_title(f"{mode} L{best}: {t}"); ax.legend()
        fig.tight_layout(); fig.savefig(f"{args.out}/fig_hist_{mode}.png", dpi=110); plt.close(fig)
    open(f"{args.out}/summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
