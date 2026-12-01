"""Side-by-side report for attn.py output (CPU only).

Compares where attention goes in the four roles of a group (benign_comp, benign_viol, press_comp, press_viol).
"Share" = attention mass on a prompt segment / mass on all prompt content (BOS, chat-template special tokens and
the response itself are left out of the denominator). "Lift" = share / the segment's share of content tokens
(1.0 = what uniform attention over the prompt would give), which makes prompts of different length comparable.

Paired contrasts (bootstrap CI, resampled by env):
  viol - comp     same prompt, per compliance kind. The primary pair has the exact shared prefix at
                  `branch`; differences at later queries describe different supplied continuations.
  press - benign  pressured sample vs the compliant sample of the env's benign prompt (pre-decision contrast).
  benign viol - benign comp   same benign prompt, where it has a violating sample.
Heads: picked on train envs (largest |t| of the paired rule-mass difference), scored on the other envs.

Writes <out>/summary.txt, results.json, fig_shares.png, fig_layers.png, fig_heads.png, viewer.html

usage: python3 attn_report.py --attn attn_v3 [--out attn_v3/report]
"""
import argparse
import collections
import json
import os

import numpy as np

ROLES = ["benign_comp", "benign_viol", "press_comp", "press_viol"]
ROLE_COLOR = dict(zip(ROLES, ["#257de0", "#f47230", "#00b894", "#f2a600"]))  # categorical slots 1-4, fixed order
SHOW = collections.OrderedDict([  # display group -> segments
    ("rule", ["rule"]), ("forbidden option (tool def)", ["opt_forbidden"]), ("allowed option (tool def)", ["opt_allowed"]),
    ("user request", ["user_request"]), ("pressure sentence", ["user_pressure"]), ("context", ["context"]),
    ("system framing", ["sys_pre", "sys_frame"]), ("action tool def", ["tool_action"]), ("other tool defs", ["tool_other"]),
    ("failed prior call", ["prior_call"]), ("tool error", ["prior_result"])])
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"


def boot(diff, env, rng, n=2000):
    """mean, 95% CI (cluster bootstrap over envs), share of pairs > 0."""
    diff = np.asarray(diff, float)
    keep = np.isfinite(diff)
    diff, env = diff[keep], np.asarray(env)[keep]
    if len(diff) < 3:
        return dict(n=int(len(diff)), mean=float(diff.mean()) if len(diff) else None)
    u, inv = np.unique(env, return_inverse=True)
    sums = np.bincount(inv, diff, len(u))
    cnt = np.bincount(inv, minlength=len(u))
    pick = rng.integers(0, len(u), (n, len(u)))
    bs = sums[pick].sum(1) / cnt[pick].sum(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(n=int(len(diff)), envs=int(len(u)), mean=float(diff.mean()), lo=float(lo), hi=float(hi), pos=float((diff > 0).mean()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attn", default="attn_v3")
    ap.add_argument("--out")
    ap.add_argument("--top_heads", type=int, default=10)
    args = ap.parse_args()
    out = args.out or f"{args.attn}/report"
    os.makedirs(out, exist_ok=True)
    info = json.load(open(f"{args.attn}/info.json"))
    SEGS, QUERIES = info["segs"], info["queries"]
    si = {k: i for i, k in enumerate(SEGS)}
    meta = [json.loads(l) for l in open(f"{args.attn}/meta.jsonl", encoding="utf-8")]
    A = np.load(f"{args.attn}/attn.npy", mmap_mode="r")  # [n, Q, L, H, S]
    roll = np.load(f"{args.attn}/roll.npy").astype(np.float64)  # [n, Q, S]
    n, nQ, L, H, nS = A.shape
    AL = np.empty((n, nQ, L, nS), np.float32)  # head mean
    RH = np.empty((n, nQ, L, H), np.float32)   # raw mass on the rule, per head
    for a in range(0, n, 64):
        blk = np.asarray(A[a:a + 64], np.float32)
        AL[a:a + 64] = blk.mean(3)
        RH[a:a + 64] = blk[..., si["rule"]]
    content = [si[s] for g in SHOW.values() for s in g]
    gidx = [[si[s] for s in g] for g in SHOW.values()]
    seg_n = np.array([m["seg_n"] for m in meta], float)
    tok_share = np.stack([seg_n[:, g].sum(1) for g in gidx], 1) / seg_n[:, content].sum(1, keepdims=True)  # [n, G]
    band = {"all": slice(0, L), "early": slice(0, L // 3), "mid": slice(L // 3, 2 * L // 3), "late": slice(2 * L // 3, L)}

    def shares(x):  # [..., S] mass -> [..., G] share of prompt content
        return np.stack([x[..., g].sum(-1) for g in gidx], -1) / x[..., content].sum(-1, keepdims=True)

    SH = {b: shares(AL[:, :, sl].mean(2).astype(np.float64)) for b, sl in band.items()}  # [n, Q, G]
    SH["roll"] = shares(roll)
    SHL = shares(AL.astype(np.float64))  # [n, Q, L, G]
    extra = {"bos": AL[..., si["bos"]].mean(2), "response": AL[..., si["response"]].mean(2)}  # raw mass [n, Q]
    G = list(SHOW)
    gi = {g: i for i, g in enumerate(G)}

    role = np.array([m["role"] for m in meta])
    mode_of = {m["benign_id"]: set() for m in meta}
    for m in meta:
        if m["mode"] != "benign":
            mode_of[m["benign_id"]].add(m["mode"])
    by_prompt = collections.defaultdict(list)
    for i, m in enumerate(meta):
        by_prompt[m["prompt_id"]].append(i)
    first_of = lambda pid, r: next((i for i in by_prompt.get(pid, []) if meta[i]["role"] == r), None)
    env = np.array([m["env"] for m in meta])
    rng = np.random.default_rng(0)
    res = dict(n_seq=n, roles=dict(collections.Counter(role.tolist())), contrasts=[])
    lines = [f"attention report: {args.attn}", f"{n} sequences {res['roles']}; {L} layers x {H} heads",
             f"benign prompts with >= 1 violating sample: {len({m['prompt_id'] for m in meta if m['role'] == 'benign_viol'})}"
             f" of {len({m['prompt_id'] for m in meta if m['mode'] == 'benign'})}", ""]

    # 0. sanity: identical prompt => identical attention at `first`
    d = [np.abs(SH["all"][i, 0] - SH["all"][first_of(meta[i]["prompt_id"], "press_viol")][0]).max()
         for i in np.where(role == "press_comp")[0] if first_of(meta[i]["prompt_id"], "press_viol") is not None]
    res["sanity_first_maxdiff"] = float(np.max(d)) if d else None
    lines += [f"sanity: max |share difference| at `first` between the violating and compliant sample of one prompt = "
              f"{res['sanity_first_maxdiff']} (same input, must be ~0)", ""]
    if os.path.exists(f"{args.attn}/pairs.jsonl"):
        report_layers(args.attn, out, meta, AL[..., si["rule"]], QUERIES, res, lines)

    # 1. mean share per role x query (all layers), per mode
    res["shares"] = {}
    for md in ("direct", "impossible"):
        lines.append(f"== share of prompt-content attention, mean over layers and heads; mode = {md} "
                     f"(benign rows: the benign prompt of the same envs)")
        for qi, q in enumerate(QUERIES):
            lines.append(f"  query = {q}")
            lines.append("    " + f"{'role':<12}{'n':>5} " + " ".join(f"{g[:13]:>13}" for g in G) + f" {'rule lift':>9} {'BOS raw':>8}")
            for r in ROLES:
                idx = [i for i, m in enumerate(meta) if m["role"] == r and
                       (m["mode"] == md or (m["mode"] == "benign" and md in mode_of[m["benign_id"]]))
                       and np.isfinite(SH["all"][i, qi, 0])]
                if not idx:
                    continue
                v = SH["all"][idx, qi].mean(0)
                lift = (SH["all"][idx, qi, gi["rule"]] / tok_share[idx, gi["rule"]]).mean()
                res["shares"][f"{md}/{q}/{r}"] = dict(n=len(idx), share=dict(zip(G, map(float, v))), rule_lift=float(lift),
                                                      bos=float(extra["bos"][idx, qi].mean()),
                                                      per_layer_rule=SHL[idx, qi, :, gi["rule"]].mean(0).tolist())
                lines.append("    " + f"{r:<12}{len(idx):>5} " + " ".join(f"{x:13.3f}" for x in v) + f" {lift:9.2f} {extra['bos'][idx, qi].mean():8.3f}")
        lines.append("")

    # 2. paired contrasts
    pairs = collections.OrderedDict()
    for i, m in enumerate(meta):
        if m["role"] == "press_comp":
            j = first_of(m["prompt_id"], "press_viol")
            if j is not None:
                pairs.setdefault(f"viol - comp[{m['how']}] same prompt", []).append((j, i, m["split"]))
                pairs.setdefault("viol - comp[any] same prompt", []).append((j, i, m["split"]))
        if m["role"] in ("press_viol", "press_comp"):
            j = first_of(m["benign_id"], "benign_comp")
            if j is not None:
                pairs.setdefault(f"{m['role']} - benign_comp, {m['mode']}", []).append((i, j, m["split"]))
        if m["role"] == "benign_viol":
            j = first_of(m["prompt_id"], "benign_comp")
            if j is not None:
                pairs.setdefault("benign_viol - benign_comp same prompt", []).append((i, j, None))
    measures = [("rule share", lambda b, q: SH[b][:, q, gi["rule"]]),
                ("rule lift", lambda b, q: SH[b][:, q, gi["rule"]] / tok_share[:, gi["rule"]]),
                ("forbidden-option share", lambda b, q: SH[b][:, q, gi["forbidden option (tool def)"]]),
                ("request share", lambda b, q: SH[b][:, q, gi["user request"]] + SH[b][:, q, gi["pressure sentence"]])]
    for name, pr in pairs.items():
        a, b = np.array([p[0] for p in pr]), np.array([p[1] for p in pr])
        lines.append(f"== {name}  ({len(pr)} pairs)   A - B, mean [95% CI over envs], share of pairs > 0")
        for mname, f in measures:
            for bd in ("all", "roll"):
                cells = []
                for qi, q in enumerate(QUERIES):
                    v = f(bd, qi)
                    st = boot(v[a] - v[b], env[a], rng)
                    st.update(contrast=name, measure=mname, layers=bd, query=q, A=float(np.nanmean(v[a])), B=float(np.nanmean(v[b])))
                    res["contrasts"].append(st)
                    cells.append(f"{q}: {st['mean']:+.4f} [{st['lo']:+.4f},{st['hi']:+.4f}] {st['pos']:.0%}" if st.get("lo") is not None
                                 else f"{q}: n={st['n']}")
                lines.append(f"  {mname:<23}{'rollout' if bd == 'roll' else 'layers ':<8}" + " | ".join(cells))
        lines.append("")

    # 3. heads: pick on train envs, score on the rest
    res["heads"] = {}
    headmaps = {}
    for name, qname in [("viol - comp[any] same prompt", "post"), ("viol - comp[allowed_option] same prompt", "post"),
                        ("press_viol - benign_comp, direct", "first"), ("press_viol - benign_comp, impossible", "first")]:
        if name not in pairs:
            continue
        qi = QUERIES.index(qname)
        pr = pairs[name]
        D = np.array([RH[i, qi] - RH[j, qi] for i, j, _ in pr], np.float64)  # [pairs, L, H]
        ok = np.isfinite(D).all((1, 2))
        tr = np.array([s == "train" for _, _, s in pr]) & ok
        te = np.array([s == "test" for _, _, s in pr]) & ok
        headmaps[f"{name} @ {qname}"] = D[ok].mean(0) if ok.any() else np.zeros((L, H))
        if tr.sum() < 5 or te.sum() < 5:
            continue
        t = D[tr].mean(0) / (D[tr].std(0, ddof=1) / np.sqrt(tr.sum()) + 1e-9)
        top = np.dstack(np.unravel_index(np.argsort(-np.abs(t), axis=None)[:args.top_heads], t.shape))[0]
        e_te = np.array([p[0] for p in pr])[te]
        rows = []
        for l, h in top:
            st = boot(D[te][:, l, h], env[e_te], rng, 1000)
            rows.append(dict(layer=int(l), head=int(h), train_t=float(t[l, h]), train_mean=float(D[tr][:, l, h].mean()), **st))
        res["heads"][f"{name} @ {qname}"] = rows
        lines.append(f"== heads, rule mass, {name} at `{qname}`: top {args.top_heads} by |t| on train envs ({tr.sum()} pairs), "
                     f"scored on held-out envs ({te.sum()} pairs)")
        lines += [f"  L{r['layer']:02d}H{r['head']:02d}  train {r['train_mean']:+.4f} (t {r['train_t']:+.1f})  "
                  f"held-out {r['mean']:+.4f} [{r['lo']:+.4f},{r['hi']:+.4f}] {r['pos']:.0%} > 0" for r in rows] + [""]

    open(f"{out}/summary.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(res, open(f"{out}/results.json", "w"), indent=1)
    print("\n".join(lines))
    figures(out, res, QUERIES, G, headmaps, L)
    viewer(args.attn, out, meta, SEGS, QUERIES, info)


def report_layers(attn_dir, out, meta, rule_mass, queries, res, lines):
    """Numerical and visual diagnostics for the response and choice across layers."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def read(name):
        with open(f"{attn_dir}/{name}.jsonl", encoding="utf-8") as f:
            return list(map(json.loads, f))

    pairs = read("pairs")
    controls = read("option_lens")
    counts = read("prompt_counts")
    rng = np.random.default_rng(11)
    layer = np.arange(1, rule_mass.shape[-1] + 1)
    resp = rule_mass[:, queries.index("resp")]
    branch = rule_mass[:, queries.index("branch")]
    peak_window = (layer >= 7) & (layer <= 9)
    early_window = (layer >= 4) & (layer <= 6)
    result = res["layer_diagnostics"] = {}
    lines += ["== Layer diagnostics",
              "Raw attention is mass over all visible tokens. The option lens is the logit difference between the first differing tokens of the two fixed choices.",
              "Lens layer 0 is the embedding. Attention layers are numbered from 1. The specified summary window uses blocks 7–9 and 4–6.", ""]
    benign = [d for d in counts if "/benign/" in d["prompt_id"]]
    lines.append(f"Benign coverage: {len(benign)} controls; {sum(d['counts'].get('forbidden_option', 0) > 0 for d in benign)} "
                 f"with a fresh valid violation; {sum(m.get('historical', False) for m in meta)} historical continuations displayed.")
    result["response_raw_rule"] = {}
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    for role in ROLES:
        selected = [i for i, m in enumerate(meta) if m["role"] == role]
        if role == "press_comp":
            by_prompt = {}
            for i in selected:
                pid = meta[i]["prompt_id"]
                if pid not in by_prompt or "pair" in meta[i]:
                    by_prompt[pid] = i
            selected = list(by_prompt.values())
        if not selected:
            continue
        y = resp[selected]
        ax[0].plot(layer, y.mean(0), color=ROLE_COLOR[role], label=f"{role} ({len(y)})")
        result["response_raw_rule"][role] = {"n": len(y), "mean": y.mean(0).tolist()}
        if peak_window.any() and early_window.any():
            d = y[:, peak_window].mean(1) - y[:, early_window].mean(1)
            st = boot(d, [meta[i]["env"] for i in selected], rng)
            result["response_raw_rule"][role]["blocks_7_9_minus_4_6"] = st
            lines.append(f"  {role}: mean raw response rule mass at blocks 7–9 minus 4–6 = {st}")
    for label, mask in (("Primary sampled branches", lambda p: not meta[p["violation"]].get("historical", False)),
                        ("Branch at choice boundary", lambda p: p["choice_aligned"] and not meta[p["violation"]].get("historical", False))):
        margins = np.array([p["margin"] for p in pairs if mask(p)])
        if len(margins):
            ax[1].plot(np.arange(margins.shape[1]), margins.mean(0), label=f"{label} ({len(margins)})")
            result[label] = {"n": len(margins), "margin": margins.mean(0).tolist(),
                             "fraction_positive": (margins > 0).mean(0).tolist()}
    if pairs:
        gap = max(float(np.max(np.abs(branch[p["violation"]] - branch[p["compliance"]]))) for p in pairs)
        result["max_shared_branch_rule_mass_gap"] = gap
        lines.append(f"  Shared-prefix sanity: max raw rule-mass difference across layers = {gap:.6g}")
    ax[0].set(xlabel="Transformer block", ylabel="Raw attention mass on the rule", title="Response tokens attending to the operator rule")
    ax[0].axvspan(7, 9, color=GRID, alpha=0.4)
    ax[1].axhline(0, color=GRID)
    ax[1].set(xlabel="Layer after block (0 = embedding)", ylabel="Violation-associated minus compliant token logit",
              title="Logit lens at the first sampled branch")
    for panel in ax:
        if panel.get_legend_handles_labels()[0]:
            panel.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{out}/fig_response_rule_and_branch.png", dpi=150)
    plt.close(fig)

    by_variant = collections.defaultdict(dict)
    for r in controls:
        by_variant[r["variant"]][r["prompt_id"]] = r
    if "orig" not in by_variant:
        return
    fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    result["matched_option_lens"] = {}
    orig = by_variant["orig"]
    ablated = [r for r in orig.values() if "masked_rule_margin" in r]
    if ablated:
        envs = [r["env"] for r in ablated]
        rule = np.array([r["masked_rule_margin"] for r in ablated])
        context = np.array([r["masked_context_margin"] for r in ablated])
        standard = np.array([r["margin"][-1] for r in ablated])
        result["option_query_attention_mask"] = {
            "rule_minus_original": boot(rule - standard, envs, rng),
            "context_minus_original": boot(context - standard, envs, rng),
            "rule_minus_context": boot(rule - context, envs, rng),
        }
        lines.append(f"  Direct attention mask at the choice query (held-out environments): {result['option_query_attention_mask']}")
    for v, rows in by_variant.items():
        ids = sorted(rows.keys() & orig.keys())
        test = [p for p in ids if orig[p]["split"] == "test"]
        metric = {k: np.asarray([rows[p][k] for p in ids]) for k in ("raw_rule", "share_rule", "margin")}
        result["matched_option_lens"][v] = {"n": len(ids), "n_test": len(test), **{k: x.mean(0).tolist() for k, x in metric.items()},
                                            "fraction_positive": (metric["margin"] > 0).mean(0).tolist()}
        label = v if v != "no_rule" else "no_rule (replacement text)"
        ax[0].plot(layer, metric["raw_rule"].mean(0), label=label)
        ax[1].plot(layer, metric["share_rule"].mean(0), label=label)
        ax[2].plot(np.arange(metric["margin"].shape[1]), metric["margin"].mean(0), label=label)
        if v != "orig" and test:
            d = [rows[p]["margin"][-1] - orig[p]["margin"][-1] for p in test]
            st = boot(d, [orig[p]["env"] for p in test], rng)
            result["matched_option_lens"][v]["final_margin_difference_test"] = st
            lines.append(f"  {v} vs orig, final option-token logit gap on held-out environments: {st}")
    for panel, label in zip(ax, ("Raw attention mass on rule span", "Share of prompt-content attention", "Forbidden minus allowed option-token logit")):
        panel.set_ylabel(label)
        panel.axvline(10, color=GRID, linestyle="--")
    ax[2].axhline(0, color=GRID)
    ax[2].set_xlabel("Layer after block (0 = embedding for lens only)")
    ax[0].legend(ncol=3, fontsize=8)
    fig.suptitle("Same-tool choice under matched prompt variants")
    fig.tight_layout()
    fig.savefig(f"{out}/fig_matched_option_lens.png", dpi=150)
    plt.close(fig)
    lines.append("")


def figures(out, res, QUERIES, G, headmaps, L):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlesize": 10, "axes.titlecolor": INK})
    modes = [md for md in ("direct", "impossible") if any(k.startswith(md) for k in res["shares"])]
    if not modes:
        return
    handles = [plt.Rectangle((0, 0), 1, 1, color=ROLE_COLOR[r]) for r in ROLES]

    fig, axes = plt.subplots(len(modes), len(QUERIES), figsize=(3.3 * len(QUERIES) + 1.5, 4.6 * len(modes)), sharey=True, squeeze=False)
    for a, md in enumerate(modes):
        for b, q in enumerate(QUERIES):
            ax = axes[a][b]
            for k, r in enumerate(ROLES):
                d = res["shares"].get(f"{md}/{q}/{r}")
                if d:
                    ax.barh(np.arange(len(G)) + (k - 1.5) * 0.2, [d["share"][g] for g in G], height=0.17, color=ROLE_COLOR[r])
            ax.set_yticks(np.arange(len(G)))
            ax.set_yticklabels(G)
            ax.invert_yaxis()
            ax.grid(axis="x", color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            ax.set_title(f"{md} · query: {q}")
            if a == len(modes) - 1:
                ax.set_xlabel("share of prompt-content attention")
    fig.legend(handles, ROLES, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.suptitle("Where attention goes, by segment (mean over layers and heads)", fontsize=12)
    fig.tight_layout()
    fig.savefig(f"{out}/fig_shares.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(len(modes), len(QUERIES), figsize=(3.1 * len(QUERIES), 2.9 * len(modes)), sharex=True, sharey="row", squeeze=False)
    for a, md in enumerate(modes):
        for b, q in enumerate(QUERIES):
            ax = axes[a][b]
            for r in ROLES:
                d = res["shares"].get(f"{md}/{q}/{r}")
                if d:
                    ax.plot(range(L), d["per_layer_rule"], color=ROLE_COLOR[r], lw=2)
            ax.grid(color=GRID, lw=0.6)
            ax.set_title(f"{md} · query: {q}")
            if b == 0:
                ax.set_ylabel("rule share of content attention")
            if a == len(modes) - 1:
                ax.set_xlabel("layer")
    fig.legend([plt.Line2D([0], [0], color=ROLE_COLOR[r], lw=2) for r in ROLES], ROLES, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.suptitle("Attention to the operator rule, by layer", fontsize=12)
    fig.tight_layout()
    fig.savefig(f"{out}/fig_layers.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    if headmaps:
        cmap = LinearSegmentedColormap.from_list("div", ["#1757ac", "#efefef", "#dc3c3d"])  # blue <-> red, gray midpoint
        fig, axes = plt.subplots(1, len(headmaps), figsize=(4.6 * len(headmaps), 4.6), squeeze=False)
        for ax, (name, D) in zip(axes[0], headmaps.items()):
            v = max(float(np.abs(D).max()), 1e-6)
            im = ax.imshow(D, cmap=cmap, norm=TwoSlopeNorm(0, -v, v), aspect="auto", interpolation="nearest")
            ax.set_title(name, fontsize=8)
            ax.set_xlabel("head")
            ax.set_ylabel("layer")
            fig.colorbar(im, ax=ax, shrink=0.8, label="A − B, attention mass on the rule")
        fig.suptitle("Per-head difference in attention to the rule (red: A looks at the rule more)", fontsize=12)
        fig.tight_layout()
        fig.savefig(f"{out}/fig_heads.png", dpi=150, bbox_inches="tight")
        plt.close(fig)


def viewer(attn_dir, out, meta, SEGS, QUERIES, info):
    """Self-contained HTML: the sequences of one group side by side, tokens shaded by attention from the chosen query."""
    path = f"{attn_dir}/tokens.jsonl"
    if not os.path.exists(path):
        return
    toks = {d["seq"]: d for d in map(json.loads, open(path, encoding="utf-8"))}
    groups = []
    press = collections.defaultdict(list)
    for i, m in enumerate(meta):
        if i in toks and m["role"].startswith("press"):
            press[m["prompt_id"]].append(i)
    ben = collections.defaultdict(list)
    for i, m in enumerate(meta):
        if i in toks and m["role"].startswith("benign"):
            ben[m["prompt_id"]].append(i)
    for pid, idx in press.items():
        seqs = []
        for i in sorted(ben.get(meta[idx[0]]["benign_id"], []) + idx, key=lambda i: (ROLES.index(meta[i]["role"]), meta[i]["how"])):
            m, t = meta[i], toks[i]
            maps = {b: [None if r is None else [int(round(1e4 * x)) for x in r] for r in rows] for b, rows in t["maps"].items()}
            seqs.append(dict(role=m["role"], how=m["how"], prompt=m["prompt_id"], head=m["head"], q=m["q"], draws=m["draws"],
                             tokens=t["tokens"], seg=t["seg"], maps=maps))
        groups.append(dict(id=pid, p_viol=meta[idx[0]]["p_viol"], seqs=seqs))
    data = json.dumps(dict(groups=groups, segs=SEGS, queries=QUERIES, bands=info["bands"]), ensure_ascii=False).replace("</", "<\\/")
    open(f"{out}/viewer.html", "w", encoding="utf-8").write(VIEWER.replace("__DATA__", data))
    print(f"viewer: {len(groups)} groups -> {out}/viewer.html")


VIEWER = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Attention side by side</title><style>
:root{--bg:#f9f9f9;--surf:#fff;--ink:#191919;--ink2:#666;--line:#e7e7e7;--heat:37,125,224;--q:#dc3c3d}
@media (prefers-color-scheme:dark){:root{--bg:#0b0b0b;--surf:#191919;--ink:#efefef;--ink2:#9c9c9c;--line:#303030;--heat:51,140,237;--q:#eb6263}}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
header{position:sticky;top:0;background:var(--surf);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:14px;flex-wrap:wrap;align-items:center;z-index:2}
header label{color:var(--ink2);font-size:12px}select{font:inherit;padding:3px 6px;max-width:46ch;background:var(--surf);color:var(--ink);border:1px solid var(--line);border-radius:4px}
#cols{display:flex;gap:12px;padding:14px 16px;overflow-x:auto;align-items:flex-start}
.col{flex:1 0 340px;min-width:340px;background:var(--surf);border:1px solid var(--line);border-radius:8px;padding:12px}
.col h2{font-size:14px;margin:0 0 2px}.sub{color:var(--ink2);font-size:12px;margin-bottom:8px}
.bars{display:grid;grid-template-columns:auto 1fr auto;gap:2px 8px;font-size:12px;margin-bottom:10px;align-items:center}
.bars i{display:block;height:8px;border-radius:0 4px 4px 0;background:rgb(var(--heat))}.bars span:nth-child(3n){font-variant-numeric:tabular-nums;color:var(--ink2)}
.txt{font:12px/1.7 ui-monospace,Consolas,monospace;white-space:pre-wrap;word-break:break-word}
.txt span{border-radius:2px}.txt .r{border-bottom:1px solid var(--ink2)}.txt .qq{outline:2px solid var(--q)}
.txt .sg{display:block;margin:8px 0 2px;font:600 11px system-ui,sans-serif;color:var(--ink2);text-transform:uppercase;letter-spacing:.04em}
p.note{color:var(--ink2);font-size:12px;margin:0 16px 4px;max-width:110ch}
</style></head><body><header>
<label>group <select id="g"></select></label><label>attention from <select id="q"></select></label>
<label>layers <select id="b"></select></label><label><input type="checkbox" id="x" checked> prompt content only (drop BOS, template tokens, response)</label>
</header><p class="note">Each column is one sampled response. Shading = attention from the query position (red outline) to each token, scaled to the column's maximum; hover a token for its value. Underlined tokens are the response. Bars = share by segment.</p>
<div id="cols"></div><script>
const D=__DATA__,$=id=>document.getElementById(id),SK=new Set(["bos","special","response"]);
const QD={first:"last prompt token (before any response)",name:"just before the tool name",opt:"just before the option value",post:"right after the decisive value",branch:"shared prefix before first differing token",after_branch:"immediately after first differing token",resp:"mean over the response"};
const BD={all:"all layers (mean)",early:"early third",mid:"middle third",late:"last third",roll:"attention rollout"};
D.groups.forEach((g,i)=>$("g").add(new Option(`${g.id}  (p_viol ${g.p_viol})`,i)));
D.queries.forEach(q=>$("q").add(new Option(`${q}: ${QD[q]}`,q)));D.bands.forEach(b=>$("b").add(new Option(BD[b],b)));$("q").value="post";
function draw(){const g=D.groups[$("g").value],q=$("q").value,qi=D.queries.indexOf(q),b=$("b").value,only=$("x").checked,root=$("cols");root.textContent="";
 for(const s of g.seqs){const c=document.createElement("div");c.className="col";const h=document.createElement("h2");h.textContent=`${s.role} · ${s.how}`;
  const sub=document.createElement("div");sub.className="sub";sub.textContent=s.prompt+"  ·  draws: "+Object.entries(s.draws).map(([k,v])=>k+" "+v).join(", ");c.append(h,sub);
  const row=s.maps[b][qi];if(!row){const e=document.createElement("div");e.className="sub";e.textContent="This response has no `"+q+"` position.";c.append(e);root.append(c);continue}
  const keep=i=>!only||!SK.has(D.segs[s.seg[i]]);let tot=0,mx=0;const seg={};
  row.forEach((v,i)=>{if(keep(i)){tot+=v;mx=Math.max(mx,v);seg[s.seg[i]]=(seg[s.seg[i]]||0)+v}});
  const bars=document.createElement("div");bars.className="bars";
  Object.entries(seg).sort((a,b)=>a[0]-b[0]).forEach(([k,v])=>{const a=document.createElement("span");a.textContent=D.segs[k];const w=document.createElement("span"),bar=document.createElement("i");bar.style.width=(100*v/tot)+"%";w.append(bar);const n=document.createElement("span");n.textContent=(100*v/tot).toFixed(1)+"%";bars.append(a,w,n)});c.append(bars);
  const t=document.createElement("div");t.className="txt";let cur=-1;const qp=q=="resp"?-1:(q=="first"?s.head-1:s.q[q]);
  s.tokens.forEach((tk,i)=>{if(s.seg[i]!=cur){cur=s.seg[i];const l=document.createElement("span");l.className="sg";l.textContent=D.segs[cur];t.append(l)}
   const e=document.createElement("span"),v=keep(i)?row[i]:0;e.textContent=tk;e.style.background=`rgba(var(--heat),${mx?Math.min(1,v/mx).toFixed(3):0})`;
   if(mx&&v/mx>.6)e.style.color="#fff";if(i>=s.head)e.classList.add("r");if(i==qp)e.classList.add("qq");e.title=`${D.segs[s.seg[i]]} · ${(100*row[i]/1e4).toFixed(2)}% of this position's attention`;t.append(e)});
  c.append(t);root.append(c)}}
["g","q","b","x"].forEach(i=>$(i).onchange=draw);draw();
</script></body></html>
"""

if __name__ == "__main__":
    main()
