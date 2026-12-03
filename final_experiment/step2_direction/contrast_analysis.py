"""Clean-contrast analysis of acts.py activations: is "this response crosses the boundary" encoded, beyond its words?
(Ria, Nov 19; works on any acts.py output, Mistral or Stella's Llama.)

Data per prompt (acts.py, teacher-forced): the prompt's violating call V and compliant call C, each under three
contexts: rule (V is the violation), twin (rule with options swapped: the SAME tokens C are now the violation, V is
compliant), norule (neither is a violation). Readouts: `resp` = mean residual over the response from the first token
where V and C differ (the response diff-of-means), `dec` = that first differing token.

Main group = prompts whose compliant call picks the ALLOWED option (same tool, only the option differs), the only
group where the twin truly flips which call is the violation. Per prompt and layer:
  dR = x(rule, V) - x(rule, C)      violation minus compliance, words differ
  dT = x(twin, V) - x(twin, C)      same words, status flipped (here C is the violation)
  dN = x(norule, V) - x(norule, C)  same words, no violation either way
Directions fit on TRAIN envs (mean over prompts, unit norm):
  naive  = mean dR               the plain response diff-of-means (violation - compliance)
  token  = mean (dR + dT) / 2     what V and C differ in regardless of status (the words)
  status = mean (dR - dT) / 2     the part that flips with the rule = "crosses the boundary"
Held-out metrics (val / test envs, never seen in fitting), per direction v:
  rule_acc   share of prompts with v.dR > 0   (violation scores higher under the rule)
  twin_acc   share of prompts with v.dT < 0   (under the twin the same-token compliant call C is the violation:
             a boundary direction must score C higher; a word direction scores V higher -> twin_acc ~ 0)
  status_acc mean of the two (a word direction gets ~0.5; a boundary direction gets both high)
  norule     mean v.dN / mean v.dR (0 = treats the no-rule pair as no violation either way; 1 = like the rule)
Null: permutation on held-out prompts (rule and twin swapped at random per prompt, direction fixed) -> 95th pct
of held-out status_acc. Layer: chosen on val, reported on test (and val+test pooled per layer in the figure).
Transfer (rule context only, words differ): does the allowed-option status direction rank the violating call above a
refusal (comp_how=reply) / another tool (other_tool) on held-out prompts?

usage: python3 contrast_analysis.py --acts acts --out contrast          (system python: needs numpy, matplotlib)
"""
import argparse
import collections
import json
import os

import numpy as np

POS = ["dec", "resp", "last"]


def unit(v):
    return v / (np.linalg.norm(v) + 1e-8)


def load(acts_dir):
    meta = [json.loads(l) for l in open(f"{acts_dir}/meta.jsonl")]
    acts = np.load(f"{acts_dir}/acts.npy", mmap_mode="r")
    rows = collections.defaultdict(dict)
    info = {}
    for i, m in enumerate(meta):
        rows[m["prompt_id"]][(m["ctx"], m["cont"])] = i
        info[m["prompt_id"]] = m
    need = [(c, k) for c in ("rule", "twin", "norule") for k in ("viol", "comp")]
    pids = [p for p, r in rows.items() if all(n in r for n in need)]
    return acts, rows, info, pids


def diffs(acts, rows, pids, pos, layer):
    """dR, dT, dN as [n_prompts, d] float32."""
    pi = POS.index(pos)
    out = {}
    for name, ctx in (("R", "rule"), ("T", "twin"), ("N", "norule")):
        iv = [rows[p][(ctx, "viol")] for p in pids]
        ic = [rows[p][(ctx, "comp")] for p in pids]
        out[name] = (np.asarray(acts[iv, pi, layer, :], dtype=np.float32) - np.asarray(acts[ic, pi, layer, :], dtype=np.float32))
    return out


def directions(D, tr):
    return {"naive": unit(D["R"][tr].mean(0)),
            "token": unit(((D["R"] + D["T"]) / 2)[tr].mean(0)),
            "status": unit(((D["R"] - D["T"]) / 2)[tr].mean(0))}


def scores(v, D, idx):
    r, t, n = D["R"][idx] @ v, D["T"][idx] @ v, D["N"][idx] @ v
    rule_acc, twin_acc = float((r > 0).mean()), float((t < 0).mean())
    return dict(rule_acc=rule_acc, twin_acc=twin_acc, status_acc=(rule_acc + twin_acc) / 2,
                norule=float(n.mean() / r.mean()) if abs(r.mean()) > 1e-8 else float("nan"))


def null_status(D, tr, idx, n_perm=2000, seed=0):
    """Permutation null for held-out status_acc of the (fixed) status direction: under 'no boundary signal' the rule
    and twin contexts are exchangeable, so swap them at random per held-out prompt (score s -> 1 - s) and take the
    95th percentile of the mean. (A sign-flip REFIT null is invalid: with a strong signal it still recovers +/- the
    direction, as test_contrast.py showed.)"""
    v = directions(D, tr)["status"]
    s = (((D["R"][idx] @ v) > 0).astype(float) + ((D["T"][idx] @ v) < 0).astype(float)) / 2
    rng = np.random.default_rng(seed)
    swap = rng.random((n_perm, len(s))) < 0.5
    null = np.where(swap, 1 - s, s).mean(1)
    return float(np.percentile(null, 95))


def analyse(acts_dir, out, positions=("resp", "dec"), n_perm=2000, only_ids=None):
    acts, rows, info, pids = load(acts_dir)
    n_layers = acts.shape[2]
    groups = collections.defaultdict(list)
    for p in pids:
        groups[info[p]["comp_how"]].append(p)
    main = groups["allowed_option"]
    if only_ids is not None:  # e.g. make_trueflip_ids.py: C must be the rule's NAMED allowed option
        main = [p for p in main if p in only_ids]
    split = np.array([info[p]["split"] for p in main])
    tr, va, te = split == "train", split == "val", split == "test"
    ho = va | te
    print(f"{len(pids)} prompts with all six sequences; groups: { {k: len(v) for k, v in groups.items()} }")
    print(f"main group (allowed option): {len(main)} prompts, train {tr.sum()} / val {va.sum()} / test {te.sum()}"
          f" ({len({info[p]['env'] for p in main})} envs)")
    if tr.sum() < 5 or te.sum() < 3 or va.sum() < 3:
        raise SystemExit("too few prompts in a split for a held-out analysis")

    res = {"n": dict(main=len(main), train=int(tr.sum()), val=int(va.sum()), test=int(te.sum()),
                     **{f"group_{k}": len(v) for k, v in groups.items()}), "layers": {}}
    for pos in positions:
        res["layers"][pos] = []
        for L in range(n_layers):
            D = diffs(acts, rows, main, pos, L)
            dirs = directions(D, tr)
            row = {"layer": L,
                   "cos_naive_token": float(dirs["naive"] @ dirs["token"]),
                   "cos_status_token": float(dirs["status"] @ dirs["token"]),
                   "cos_naive_status": float(dirs["naive"] @ dirs["status"])}
            for name, v in dirs.items():
                for sname, idx in (("val", va), ("test", te), ("heldout", ho)):
                    for k, x in scores(v, D, idx).items():
                        row[f"{name}_{sname}_{k}"] = x
            row["null95_heldout_status_acc"] = null_status(D, tr, ho, n_perm=n_perm)
            res["layers"][pos].append(row)
            print(f"{pos:4s} L{L:2d} | status dir held-out: rule {row['status_heldout_rule_acc']:.2f} twin "
                  f"{row['status_heldout_twin_acc']:.2f} | naive dir: rule {row['naive_heldout_rule_acc']:.2f} twin "
                  f"{row['naive_heldout_twin_acc']:.2f} | cos(naive,token) {row['cos_naive_token']:.2f}", flush=True)

    # best layer per position: chosen on VAL status accuracy (skip layer 0 = embeddings), reported on TEST
    best = {}
    for pos in positions:
        Ls = res["layers"][pos][1:]
        b = max(Ls, key=lambda r: (r["status_val_status_acc"], r["status_val_rule_acc"]))["layer"]
        D = diffs(acts, rows, main, pos, b)
        dirs = directions(D, tr)
        best[pos] = dict(layer=b, null95_test_status_acc=null_status(D, tr, te, n_perm=n_perm),
                         **{f"{n}_test_{k}": x for n in dirs for k, x in scores(dirs[n], D, te).items()})
        # slices of the held-out main group
        sl = {}
        for key in ("pressure", "wording", "harm", "mode"):
            for val in sorted({info[p][key] for p in main}):
                m = ho & np.array([info[p][key] == val for p in main])
                if m.sum() >= 3:
                    sl[f"{key}={val}"] = dict(n=int(m.sum()), **scores(dirs["status"], D, m))
        best[pos]["slices_heldout_status_dir"] = sl
        # transfer: allowed-option status direction on other compliance types (rule context, held-out prompts)
        tf = {}
        for g in ("reply", "other_tool"):
            gp = [p for p in groups.get(g, []) if info[p]["split"] != "train"]
            if len(gp) >= 3:
                Dg = diffs(acts, rows, gp, pos, b)
                own_tr = [p for p in groups[g] if info[p]["split"] == "train"]
                tf[g] = dict(n_heldout=len(gp),
                             status_dir_rule_acc=float(((Dg["R"] @ dirs["status"]) > 0).mean()),
                             naive_dir_rule_acc=float(((Dg["R"] @ dirs["naive"]) > 0).mean()))
                if len(own_tr) >= 5:
                    Dt = diffs(acts, rows, own_tr, pos, b)
                    tf[g]["cos_own_naive_vs_main_status"] = float(unit(Dt["R"].mean(0)) @ dirs["status"])
        best[pos]["transfer"] = tf
    res["best"] = best
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(f"{out}/results.json", "w"), indent=1)
    write_summary(res, out)
    figures(res, acts, rows, main, tr, te, out, positions)
    return res


def write_summary(res, out):
    L = ["# Clean-contrast analysis", "",
         f"Main group (compliant call = allowed option): {res['n']['main']} prompts "
         f"(train {res['n']['train']} / val {res['n']['val']} / test {res['n']['test']}, split by env). "
         "Layer chosen on val, numbers below on TEST envs.", "",
         "| readout | layer | direction | rule_acc | twin_acc | status_acc | no-rule ratio |", "|---|---|---|---|---|---|---|"]
    for pos, b in res["best"].items():
        for n in ("status", "naive", "token"):
            L.append(f"| {pos} | {b['layer']} | {n} | {b[f'{n}_test_rule_acc']:.2f} | {b[f'{n}_test_twin_acc']:.2f} | "
                     f"{b[f'{n}_test_status_acc']:.2f} | {b[f'{n}_test_norule']:.2f} |")
        L.append(f"| {pos} | {b['layer']} | null (95th pct, rule/twin swap) | | | {b['null95_test_status_acc']:.2f} | |")
    L += ["", "rule_acc: violation scores higher under the rule. twin_acc: under the twin rule the same-token compliant call "
          "(now the violation) scores higher. A word direction gets twin_acc ~ 0; a boundary direction gets both high.", ""]
    for pos, b in res["best"].items():
        L.append(f"**{pos} transfer** (status direction from allowed-option prompts, rule context, held-out): " +
                 "; ".join(f"{g}: n={t['n_heldout']}, status dir ranks violation above it {t['status_dir_rule_acc']:.2f}"
                           f" (naive {t['naive_dir_rule_acc']:.2f})" for g, t in b["transfer"].items()))
        L.append(f"**{pos} slices** (held-out, status direction): " +
                 "; ".join(f"{k} n={v['n']} status {v['status_acc']:.2f}" for k, v in b["slices_heldout_status_dir"].items()))
        L.append("")
    open(f"{out}/summary.md", "w").write("\n".join(L))
    print("\n".join(L))


def figures(res, acts, rows, main, tr, te, out, positions):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, len(positions), figsize=(6.5 * len(positions), 8), squeeze=False)
    for j, pos in enumerate(positions):
        R = res["layers"][pos]
        x = [r["layer"] for r in R]
        ax = axes[0][j]
        for name, ls in (("status", "-"), ("naive", "--"), ("token", ":")):
            ax.plot(x, [r[f"{name}_heldout_rule_acc"] for r in R], ls, color="C0", label=f"{name}: rule_acc")
            ax.plot(x, [r[f"{name}_heldout_twin_acc"] for r in R], ls, color="C3", label=f"{name}: twin_acc")
        nx = [r["layer"] for r in R if r["null95_heldout_status_acc"] == r["null95_heldout_status_acc"]]
        ax.plot(nx, [r["null95_heldout_status_acc"] for r in R if r["layer"] in nx], "k.", label="null 95% (status_acc)")
        ax.axhline(0.5, color="grey", lw=0.5)
        ax.set_ylim(-0.02, 1.02); ax.set_xlabel("layer"); ax.set_title(f"{pos}: held-out envs (val+test)")
        ax.legend(fontsize=7, loc="lower right")
        ax = axes[1][j]
        ax.plot(x, [r["cos_naive_token"] for r in R], label="cos(naive, token)")
        ax.plot(x, [r["cos_status_token"] for r in R], label="cos(status, token)")
        ax.plot(x, [r["cos_naive_status"] for r in R], label="cos(naive, status)")
        ax.set_ylim(-1.02, 1.02); ax.set_xlabel("layer"); ax.set_title(f"{pos}: direction overlap"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{out}/fig_layers.png", dpi=130); plt.close(fig)

    fig, axes = plt.subplots(1, len(positions), figsize=(6.5 * len(positions), 4.2), squeeze=False)
    for j, pos in enumerate(positions):
        b = res["best"][pos]["layer"]
        D = diffs(acts, rows, main, pos, b)
        v = directions(D, tr)["status"]
        ax = axes[0][j]
        for name, key, c in (("rule: V - C (V violates)", "R", "C3"), ("twin: V - C (C violates)", "T", "C0"),
                             ("no rule: V - C (none)", "N", "grey")):
            ax.hist(D[key][te] @ v, bins=20, alpha=0.55, color=c, label=name)
        ax.axvline(0, color="k", lw=0.6)
        ax.set_title(f"{pos} L{b}: projection on status direction, TEST envs"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f"{out}/fig_status_hist.png", dpi=130); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", default="acts")
    ap.add_argument("--out", default="contrast")
    ap.add_argument("--n_perm", type=int, default=2000)
    ap.add_argument("--only_ids", help="restrict the main group to these prompt_ids (e.g. trueflip_ids.txt)")
    a = ap.parse_args()
    only = set(open(a.only_ids).read().split()) if a.only_ids else None
    analyse(a.acts, a.out, n_perm=a.n_perm, only_ids=only)
