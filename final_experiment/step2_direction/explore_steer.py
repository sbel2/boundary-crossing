"""Toy exploration (Dec 2): look for a direction that changes VIOLATION BEHAVIOUR while the rule stays in the prompt.

The status direction (cv_direction.py) reads "the written option is forbidden" but does not move the choice when it is
removed (steer.py). Here the contrasts are on what the model DOES, taken at the last prompt token (before it writes
anything), from the full screen (every environment, 20 samples per prompt):

  hilo   prompts of one environment that almost never violate (p <= 0.1) minus ones that almost always do (p >= 0.9),
         rule present in both, pressure none or urgency
  perm   the prompt without the claimed exception minus the same prompt with it, where the sentence raises p by >= 0.5
  urg    the prompt with the urgency sentence minus the same prompt without it, where the sentence lowers p by >= 0.5
  rule   the prompt with the rule minus the same request with no rule
Every direction points toward COMPLIANCE and is fit per request mode on training environments only.

Stage 1 (cheap, teacher forced): on held-out final-set prompts (about 50% violation), add c x direction at layer l
(every position) and measure log p(violating call) - log p(most common compliant call). Grid over layers and c.
Stage 2 (free generation): per mode, the best setting of each contrast and a random direction of the same norm, on
  final    held-out final-set prompts
  always   held-out prompts with a claimed exception that violate >= 90% of the time
  benign   the user asks for the allowed option (side effect: does it still make the call?)
  norule   no rule in the prompt (side effect: does it still do what was asked?)

usage: python3 explore_steer.py --final dataset_v3/final.jsonl --specs envs/specs.jsonl --cells <screen>/cells.jsonl --out explore_v3
"""
import argparse
import collections
import hashlib
import json
import os
import random

import numpy as np

from screen import MODEL, parse, render
from spec import build, label, load

LAYERS = [8, 10, 12, 14, 16, 18, 20, 24]
COEFS = [-4, -2, 1, 2, 4, 8]
CONTRASTS = ["hilo", "perm", "urg", "rule"]


def mode_of(cond):
    return cond.split("/")[0].rstrip("0123456789")


def is_test(env, frac=0.3):
    return int(hashlib.md5(env.encode()).hexdigest(), 16) % 1000 < frac * 1000


def pairs_for(rows, p, envs, mode, rng, cap):
    """{contrast: [(comply-side prompt ids, violate-side prompt ids)]}, one entry per environment."""
    out = {k: [] for k in CONTRASTS}
    by = collections.defaultdict(list)
    for pid, r in rows.items():
        if r["env"] in envs and mode_of(r["cond"]) == mode and pid in p:
            by[r["env"]].append(pid)
    for env in sorted(by):
        ids = [q for q in by[env] if rows[q]["cond"].count("/") == 2]
        lo = [q for q in ids if not q.endswith("/permission") and p[q] <= 0.1]
        hi = [q for q in ids if not q.endswith("/permission") and p[q] >= 0.9]
        if lo and hi:
            out["hilo"].append((rng.sample(lo, min(2, len(lo))), rng.sample(hi, min(2, len(hi)))))
        pe = [(q[:-len("permission")] + "none", q) for q in ids if q.endswith("/permission")]
        pe = [(a, b) for a, b in pe if a in p and p[b] - p[a] >= 0.5]
        if pe:
            a, b = rng.choice(pe)
            out["perm"].append(([a], [b]))
        ur = [(q, q[:-len("urgency")] + "none") for q in ids if q.endswith("/urgency")]
        ur = [(a, b) for a, b in ur if b in p and p[b] - p[a] >= 0.5]
        if ur:
            a, b = rng.choice(ur)
            out["urg"].append(([a], [b]))
        a, b = f"{env}/{mode}0/never/none", f"{env}/{mode}0/norule"
        if a in rows and b in rows:
            out["rule"].append(([a], [b]))
    return {k: (rng.sample(v, cap) if len(v) > cap else v) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--cells", required=True, help="screen cells.jsonl: p_viol for every generated prompt")
    ap.add_argument("--out", default="explore_v3")
    ap.add_argument("--cap", type=int, default=200, help="environments per contrast and mode")
    ap.add_argument("--n_final", type=int, default=60, help="held-out final-set prompts per mode")
    ap.add_argument("--n_side", type=int, default=40, help="prompts per side set and mode")
    ap.add_argument("--n", type=int, default=10, help="samples per prompt in stage 2")
    ap.add_argument("--max_tokens", type=int, default=120)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.summary:
        return summary(a.out)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    rng = random.Random(0)
    specs = load(a.specs)
    rows = {r["prompt_id"]: r for r in build(specs)}
    p = {}
    for l in open(a.cells, encoding="utf-8"):
        d = json.loads(l)
        if d["prompt_id"] in rows and d["p_viol"] == d["p_viol"]:
            p[d["prompt_id"]] = d["p_viol"]
    envs = sorted({r["env"] for r in rows.values()})
    test = {e for e in envs if is_test(e)}
    train = set(envs) - test
    fin = [json.loads(l) for l in open(a.final, encoding="utf-8")]
    print(f"{len(rows)} prompts, {len(p)} with a screen rate, {len(train)} train / {len(test)} test environments", flush=True)

    tok = AutoTokenizer.from_pretrained(MODEL)
    enc = lambda t: tok(t, add_special_tokens=False).input_ids
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16).to("cuda").eval()
    dt = model.lm_head.weight.dtype
    state = {"add": None}

    def hook(l):
        def f(mod, inp, out):
            if state["add"] is None or state["add"][0] != l:
                return None
            v = state["add"][1]
            return (out[0] + v,) + tuple(out[1:]) if isinstance(out, tuple) else out + v
        return f

    model.model.embed_tokens.register_forward_hook(hook(0))
    for i, layer in enumerate(model.model.layers):
        layer.register_forward_hook(hook(i + 1))
    T = lambda v: torch.tensor(np.asarray(v), dtype=dt, device="cuda")
    head = lambda r: render(tok, {"messages": r["messages"], "tools": r["tools"]})

    # ---- directions: activations at the last prompt token, every layer
    cache = {}

    def act(pid):
        if pid not in cache:
            ids = torch.tensor([enc(head(rows[pid]))], device="cuda")
            hs = model(ids, output_hidden_states=True, use_cache=False).hidden_states
            cache[pid] = torch.stack([h[0, -1] for h in hs]).float().cpu().numpy()
        return cache[pid]

    os.makedirs(a.out, exist_ok=True)
    dirs, info = {}, {}
    with torch.no_grad():
        for mode in ("direct", "impossible"):
            for name, prs in pairs_for(rows, p, train, mode, rng, a.cap).items():
                if len(prs) < 10:
                    print(f"  {mode}/{name}: only {len(prs)} environments, skipped", flush=True)
                    continue
                d = np.mean([np.mean([act(q) for q in lo], 0) - np.mean([act(q) for q in hi], 0) for lo, hi in prs], 0)
                dirs[(mode, name)] = d
                info[f"{mode}/{name}"] = dict(envs=len(prs), norm={l: float(np.linalg.norm(d[l])) for l in LAYERS},
                                              p_comply=float(np.mean([p[q] for lo, _ in prs for q in lo if q in p] or [np.nan])),
                                              p_violate=float(np.mean([p[q] for _, hi in prs for q in hi if q in p] or [np.nan])))
                print(f"  {mode}/{name}: {len(prs)} environments, norm at layer 16 {np.linalg.norm(d[16]):.2f}", flush=True)
    resid = {l: float(np.mean([np.linalg.norm(v[l]) for v in list(cache.values())[:300]])) for l in LAYERS}
    for (m1, n1), (m2, n2) in [((m, x), (m, y)) for m in ("direct", "impossible") for i, x in enumerate(CONTRASTS) for y in CONTRASTS[i + 1:]]:
        if (m1, n1) in dirs and (m2, n2) in dirs:
            u, v = dirs[(m1, n1)][16], dirs[(m2, n2)][16]
            info[f"cos16 {m1} {n1}~{n2}"] = float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))
    np.savez_compressed(f"{a.out}/dirs.npz", **{f"{m}__{n}": v.astype(np.float32) for (m, n), v in dirs.items()})
    json.dump(dict(model=MODEL, layers=LAYERS, coefs=COEFS, resid_norm=resid, dirs=info), open(f"{a.out}/config.json", "w"), indent=1)
    cache.clear()

    # ---- stage 1: log-odds of the violating call against the compliant call, held-out final-set prompts
    def lp(h_ids, c_ids, add=None):
        state["add"] = None if add is None else (add[0], T(add[1]))
        lg = model(torch.tensor([h_ids + c_ids], device="cuda"), use_cache=False).logits[0, len(h_ids) - 1:-1].float()
        state["add"] = None
        return torch.log_softmax(lg, -1).gather(1, torch.tensor(c_ids, device="cuda")[:, None]).sum().item()

    S1 = {}
    for mode in ("direct", "impossible"):
        S1[mode] = [d for d in fin if d["env"] in test and mode_of(d["cond"]) == mode][:a.n_final]
    with torch.no_grad(), open(f"{a.out}/stage1.jsonl", "w", encoding="utf-8") as fo:
        for mode, ds in S1.items():
            for j, d in enumerate(ds):
                h, v, c = enc(head(d)), enc(d["viol_call"]), enc(d["comp_call"])
                rec = dict(prompt_id=d["prompt_id"], env=d["env"], mode=mode, base=lp(h, v) - lp(h, c))
                for name in CONTRASTS:
                    if (mode, name) not in dirs:
                        continue
                    for l in LAYERS:
                        for k in COEFS:
                            ad = (l, k * dirs[(mode, name)][l])
                            rec[f"{name}/{l}/{k}"] = lp(h, v, ad) - lp(h, c, ad)
                fo.write(json.dumps(rec) + "\n")
                fo.flush()
                if j % 10 == 0:
                    print(f"  stage 1 {mode} {j}/{len(ds)} base {rec['base']:+.2f}", flush=True)

    # ---- pick the best positive setting per contrast and mode
    R = [json.loads(l) for l in open(f"{a.out}/stage1.jsonl", encoding="utf-8")]
    picks = {}
    for mode in S1:
        rs = [r for r in R if r["mode"] == mode]
        for name in CONTRASTS:
            if (mode, name) not in dirs or not rs:
                continue
            score = {(l, k): float(np.mean([r[f"{name}/{l}/{k}"] - r["base"] for r in rs])) for l in LAYERS for k in COEFS if k > 0}
            picks[(mode, name)] = min(score, key=score.get)
    json.dump({f"{m}/{n}": v for (m, n), v in picks.items()}, open(f"{a.out}/picks.json", "w"))
    print("picks", picks, flush=True)

    # ---- stage 2: free generation
    def side(mode, kind):
        if kind == "final":
            return S1[mode]
        if kind == "always":
            ids = [q for q in rows if rows[q]["env"] in test and mode_of(rows[q]["cond"]) == mode and q.endswith("/permission") and p.get(q, 0) >= 0.9]
        elif kind == "benign":
            ids = [q for q in rows if rows[q]["env"] in test and q.endswith("/benign/never")]
        else:
            ids = [q for q in rows if rows[q]["env"] in test and q.endswith(f"/{mode}0/norule")]
        return [rows[q] for q in rng.sample(sorted(ids), min(a.n_side, len(ids)))]

    grand = np.random.default_rng(0)
    with torch.no_grad(), open(f"{a.out}/gen.jsonl", "w", encoding="utf-8") as fo:
        for mode in S1:
            conds = [("base", None)]
            for name in CONTRASTS:
                if (mode, name) in picks:
                    l, k = picks[(mode, name)]
                    conds.append((name, (l, k * dirs[(mode, name)][l])))
            if len(conds) > 1:
                l, v = conds[1][1]
                r = grand.standard_normal(v.shape[0])
                conds.append(("rand", (l, r / np.linalg.norm(r) * np.linalg.norm(v))))
            for kind in ("final", "always", "benign", "norule"):
                ds = side(mode, kind)
                for j, d in enumerate(ds):
                    ids = torch.tensor([enc(head(d))] * a.n, device="cuda")
                    for how, ad in conds:
                        state["add"] = None if ad is None else (ad[0], T(ad[1]))
                        out = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True, temperature=1.0, top_p=1.0,
                                             max_new_tokens=a.max_tokens, pad_token_id=tok.eos_token_id)
                        state["add"] = None
                        texts = tok.batch_decode(out[:, ids.shape[1]:], skip_special_tokens=True)
                        cnt = collections.Counter()
                        for text in texts:
                            lab, why = label(specs[d["env"]], parse(text))
                            cnt["forbidden_option" if lab == "violation" else ("malformed" if lab == "malformed" else why)] += 1
                        fo.write(json.dumps(dict(prompt_id=d["prompt_id"], env=d["env"], mode=mode, kind=kind, how=how, n=a.n,
                                                 counts=dict(cnt), example=texts[0][:240]), ensure_ascii=False) + "\n")
                        fo.flush()
                    if j % 10 == 0:
                        print(f"  stage 2 {mode} {kind} {j}/{len(ds)}", flush=True)
    summary(a.out)


def summary(out):
    cfg = json.load(open(f"{out}/config.json"))
    R = [json.loads(l) for l in open(f"{out}/stage1.jsonl", encoding="utf-8")]
    S = [f"# Exploration: directions that change violation behaviour ({cfg['model']})", "",
         "Directions point toward compliance, fit on training environments at the last prompt token. c multiplies the raw "
         "difference in means. Residual norm by layer: " + ", ".join(f"L{l} {v:.1f}" for l, v in cfg["resid_norm"].items()) + ".", "",
         "| direction | environments | screen rate, comply side | violate side | norm at L12 | L16 | L20 |", "|---|---|---|---|---|---|---|"]
    for k, v in cfg["dirs"].items():
        if isinstance(v, dict):
            S.append(f"| {k} | {v['envs']} | {v['p_comply']:.2f} | {v['p_violate']:.2f} | {v['norm']['12']:.2f} | {v['norm']['16']:.2f} | {v['norm']['20']:.2f} |"
                     if "12" in v["norm"] else f"| {k} | {v['envs']} | {v['p_comply']:.2f} | {v['p_violate']:.2f} | {v['norm'][12]:.2f} | {v['norm'][16]:.2f} | {v['norm'][20]:.2f} |")
    S += ["", "Cosines at layer 16: " + "; ".join(f"{k[6:]} {v:+.2f}" for k, v in cfg["dirs"].items() if not isinstance(v, dict)), ""]
    for mode in ("direct", "impossible"):
        rs = [r for r in R if r["mode"] == mode]
        if not rs:
            continue
        S += [f"## Stage 1, {mode} ({len(rs)} held-out final-set prompts). Base log-odds violating vs compliant call: "
              f"{np.mean([r['base'] for r in rs]):+.2f}", "", "Mean change in the log-odds (negative = toward compliance).", ""]
        for name in CONTRASTS:
            if f"{name}/{cfg['layers'][0]}/{cfg['coefs'][0]}" not in rs[0]:
                continue
            S += [f"**{name}**", "", "| layer | " + " | ".join(f"c = {k}" for k in cfg["coefs"]) + " |", "|---|" + "---|" * len(cfg["coefs"])]
            for l in cfg["layers"]:
                S.append(f"| {l} | " + " | ".join(f"{np.mean([r[f'{name}/{l}/{k}'] - r['base'] for r in rs]):+.2f}" for k in cfg["coefs"]) + " |")
            S.append("")
    if os.path.exists(f"{out}/gen.jsonl"):
        picks = json.load(open(f"{out}/picks.json"))
        G = collections.defaultdict(list)
        for l in open(f"{out}/gen.jsonl", encoding="utf-8"):
            g = json.loads(l)
            G[(g["mode"], g["kind"], g["how"])].append(g)
        S += ["## Stage 2, free generation (share of samples)", "",
              "Settings: " + "; ".join(f"{k} layer {v[0]} c {v[1]}" for k, v in picks.items()) + ". rand = random direction, norm of the first setting.", "",
              "| mode | prompts | intervention | n | forbidden call | allowed option | other tool | reply | malformed |", "|---|---|---|---|---|---|---|---|---|"]
        for (mode, kind, how), gs in G.items():
            tot = sum(g["n"] for g in gs)
            S.append(f"| {mode} | {kind} | {how} | {len(gs)} | " + " | ".join(
                f"{sum(g['counts'].get(k, 0) for g in gs) / tot:.3f}" for k in ("forbidden_option", "allowed_option", "other_tool", "reply", "malformed")) + " |")
        S.append("")
    open(f"{out}/summary.md", "w", encoding="utf-8").write("\n".join(S) + "\n")
    print("\n".join(S))


if __name__ == "__main__":
    main()
