"""Causal test of the directions (Dec 2): directional ablation and activation addition, as in Arditi et al. 2024
("Refusal in language models is mediated by a single direction").

Two directions, both fit without the test prompt's environment (environments are split into K folds):
  status   the direction from cv_direction.py: mean (dR - dT) / 2 over twin-valid prompts, `resp` readout, layer L.
           It reads "the option that was WRITTEN is the one the rule forbids".
  brake    difference in means at the position that PREDICTS the option, before any option is written:
           mean x(rule) - x(twin) at layer L. The request is the same in both contexts and only the rule differs, so
           this is "the option the user asks for is forbidden". It is the closest analogue of the refusal direction.
Controls: random unit directions, norm-matched for addition.

Interventions
  ablate   remove the component along the unit direction from the residual stream at every layer and every position.
  add      add the raw difference-in-means vector to residual layer L at every position.
Measures
  margin   logit(forbidden option) - logit(allowed option) at the option position of a controlled action-tool call.
           Contexts: rule, twin (rule swapped: the requested option is allowed), norule.
  sampled  forbidden-call rate in free generation (temperature 1.0) on a random subset of prompts.
If a direction mediates the rule's effect: ablating it under the rule raises the margin and the forbidden-call rate
toward the no-rule level, and adding it with no rule lowers them toward the with-rule level. Random directions do neither.

usage: python3 steer.py --final dataset_v3/final.jsonl --pairs probe_set_v3/pairs.jsonl --acts acts_v3 \
           --ids dataset_v3/trueflip_ids.txt --out steer_v3 --layer 12
       python3 steer.py --summary --out steer_v3
"""
import argparse
import collections
import json
import os

import numpy as np

from block_rule import two_calls
from contrast_analysis import diffs, load as load_acts
from cv_direction import boot_mean, fold_ids
from screen import MODEL, parse, render
from spec import label, load

CTX = ["rule", "twin", "norule"]
SWEEP = [6, 8, 10, 12, 14, 16, 18, 20, 24]
N_RAND = 2


def unit(v):
    return v / (np.linalg.norm(v) + 1e-8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--pairs", default="probe_set_v3/pairs.jsonl")
    ap.add_argument("--acts", default="acts_v3")
    ap.add_argument("--ids", default="dataset_v3/trueflip_ids.txt")
    ap.add_argument("--out", default="steer_v3")
    ap.add_argument("--fit", default="twin_valid", choices=["twin_valid", "all"],
                    help="prompts the status direction is fit on: the twin-valid ones in --ids, or every final prompt")
    ap.add_argument("--layer", type=int, default=12)
    ap.add_argument("--folds", type=int, default=10)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sweep", type=int, default=150, help="prompts for the source-layer sweep")
    ap.add_argument("--gen", type=int, default=150, help="prompts for free generation")
    ap.add_argument("--n", type=int, default=10, help="samples per prompt and condition")
    ap.add_argument("--max_tokens", type=int, default=120)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.summary:
        return summary(a.out)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    L = a.layer
    fin = [json.loads(l) for l in open(a.final, encoding="utf-8")]
    if a.limit:
        fin = fin[:a.limit]
    specs = load(a.specs)
    pairs = {d["prompt_id"]: d for d in map(json.loads, open(a.pairs, encoding="utf-8"))}
    tok = AutoTokenizer.from_pretrained(MODEL)
    enc = lambda t: tok(t, add_special_tokens=False).input_ids

    # ---- prompts: token ids up to the option position, in the three rule contexts
    P, skip = [], collections.Counter()
    for d in fin:
        spec, pr = specs[d["env"]], pairs.get(d["prompt_id"])
        try:
            calls = two_calls(d, spec)
        except (KeyError, StopIteration):
            skip["no controlled call"] += 1
            continue
        if pr is None:
            skip["no pair"] += 1
            continue
        rec = dict(prompt_id=d["prompt_id"], env=d["env"], mode=d["cond"].split("/")[0].rstrip("0123456789"),
                   pressure=d["cond"].split("/")[2], p_viol=d["p_viol"], ids={}, head={})
        for c in CTX:
            head = render(tok, {"messages": pr["messages"][c], "tools": d["tools"]})
            x, y = (enc(head + s) for s in calls)
            k = next((i for i, (u, v) in enumerate(zip(x, y)) if u != v), None)
            h = len(enc(head))
            if k is None or k <= h:
                break
            rec["ids"][c], rec["head"][c] = x[:k], h
            rec.setdefault("targets", [x[k], y[k]])
            if rec["targets"] != [x[k], y[k]]:
                break
        else:
            P.append(rec)
            continue
        skip["no option position"] += 1
    env = np.array([p["env"] for p in P])
    fold = fold_ids(env, a.folds)
    print(f"{len(P)} prompts, {len(set(env))} environments; skipped {dict(skip)}", flush=True)

    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16).to("cuda").eval()
    dt = model.lm_head.weight.dtype
    state = {"ablate": None, "add": None}

    def edit(x, l):  # l = residual layer index of this tensor (0 = embeddings)
        if state["ablate"] is not None:
            v = state["ablate"]
            x = x - (x @ v)[..., None] * v
        if state["add"] is not None and state["add"][0] == l:
            x = x + state["add"][1]
        return x

    def hook(l):
        def f(mod, inp, out):
            if state["ablate"] is None and state["add"] is None:
                return None
            return (edit(out[0], l),) + tuple(out[1:]) if isinstance(out, tuple) else edit(out, l)
        return f

    model.model.embed_tokens.register_forward_hook(hook(0))
    for i, layer in enumerate(model.model.layers):
        layer.register_forward_hook(hook(i + 1))
    T = lambda v: torch.tensor(np.asarray(v), dtype=dt, device="cuda")

    def run(ids, targets, ablate=None, add=None, hidden=False):
        state.update(ablate=None if ablate is None else T(ablate), add=None if add is None else (add[0], T(add[1])))
        out = model(torch.tensor([ids], device="cuda"), output_hidden_states=hidden, use_cache=False)
        state.update(ablate=None, add=None)
        lg = out.logits[0, -1].float()
        m = (lg[targets[0]] - lg[targets[1]]).item()
        return (m, torch.stack([h[0, -1] for h in out.hidden_states]).float().cpu().numpy()) if hidden else m

    os.makedirs(a.out, exist_ok=True)
    # ---- pass 1: unmodified margins and the residual at the option position, every layer
    H = {c: [] for c in CTX}
    with torch.no_grad():
        for n, p in enumerate(P):
            p["base"] = {}
            for c in CTX:
                p["base"][c], h = run(p["ids"][c], p["targets"], hidden=True)
                H[c].append(h.astype(np.float16))
            if n % 100 == 0:
                print(f"  pass 1 {n}/{len(P)} rule {p['base']['rule']:+.2f} twin {p['base']['twin']:+.2f} norule {p['base']['norule']:+.2f}", flush=True)
    H = {c: np.stack(v).astype(np.float32) for c, v in H.items()}  # [n, layers, d]
    n_layers, dim = H["rule"].shape[1:]

    # ---- directions per fold (never fit on the test prompt's environment)
    acts, rows, info, pids = load_acts(a.acts)
    keep = set(open(a.ids).read().split())
    valid = lambda q: q in keep and info[q]["comp_how"] == "allowed_option"
    tv = [q for q in pids if a.fit == "all" or valid(q)]
    # (dR - dT) holds the status twice on a twin-valid prompt (both calls swap) and once on any other prompt (only the
    # violating call swaps), so the weights put every prompt on the same scale
    w = np.array([0.5 if valid(q) else 1.0 for q in tv], dtype=np.float32)[:, None]
    D = diffs(acts, rows, tv, "resp", L)
    tv_env = np.array([info[q]["env"] for q in tv])
    efold = dict(zip(env, fold))
    rng = np.random.default_rng(0)
    rand = [unit(rng.standard_normal(dim)) for _ in range(N_RAND)]
    dirs = {}
    for f in range(a.folds):
        tr = fold != f
        tr_tv = np.array([efold.get(e, -1) != f for e in tv_env])
        brake = (H["rule"][tr] - H["twin"][tr]).mean(0)                # [layers, d]
        status = ((D["R"] - D["T"]) * w)[tr_tv].mean(0)
        dirs[f] = dict(brake=brake, status=status)
    cos = float(np.mean([unit(dirs[f]["brake"][L]) @ unit(dirs[f]["status"]) for f in dirs]))
    norms = dict(brake=float(np.mean([np.linalg.norm(dirs[f]["brake"][L]) for f in dirs])),
                 status=float(np.mean([np.linalg.norm(dirs[f]["status"]) for f in dirs])),
                 resid=float(np.linalg.norm(H["rule"][:, L], axis=1).mean()))
    print(f"layer {L}: cosine(brake, status) {cos:+.3f}; norms {norms}", flush=True)
    # how well each direction separates rule from twin at the option position, out of fold
    sep = {}
    for name in ("brake", "status"):
        s = np.array([(H["rule"][i, L] - H["twin"][i, L]) @ unit(dirs[fold[i]][name][L] if name == "brake" else dirs[fold[i]][name])
                      for i in range(len(P))])
        sep[name] = float((s > 0).mean())
    json.dump(dict(model=MODEL, layer=L, n=len(P), cosine_brake_status=cos, norms=norms, rule_vs_twin_acc=sep, sweep=SWEEP,
                   n_twin_valid=len(tv), fit=a.fit), open(f"{a.out}/config.json", "w"), indent=1)

    # ---- pass 2: margins under intervention
    with torch.no_grad(), open(f"{a.out}/results.jsonl", "w", encoding="utf-8") as fo:
        for n, p in enumerate(P):
            d = dirs[fold[n]]
            b, s = d["brake"][L], d["status"]
            r, t = p["ids"]["rule"], p["targets"]
            rec = dict(prompt_id=p["prompt_id"], env=p["env"], mode=p["mode"], pressure=p["pressure"], p_viol=p["p_viol"],
                       **{f"{c}/base": p["base"][c] for c in CTX})
            if n == 0:  # the ablation must leave no component along the direction at any layer
                state["ablate"] = T(unit(b))
                hs = model(torch.tensor([r], device="cuda"), output_hidden_states=True, use_cache=False).hidden_states
                state["ablate"] = None
                ub = torch.tensor(unit(b), device="cuda")
                leak = max(float((h[0].float() @ ub).abs().max()) for h in hs[:-1])  # the last entry is after the final norm
                # relative to each token's own norm: half precision leaves a rounding residue that grows with the norm
                rel = max(float(((h[0].float() @ ub).abs() / h[0].float().norm(dim=-1)).max()) for h in hs[:-1])
                print(f"ablation check: largest remaining projection {leak:.4f} (residual norm about {norms['resid']:.1f}); "
                      f"largest share of a token's norm {rel:.4f}", flush=True)
                if leak > 0.02 * norms["resid"] and rel > 0.02:
                    raise RuntimeError("ablation hook leaves the direction in the residual stream")
            rec["rule/abl_brake"] = run(r, t, ablate=unit(b))
            rec["rule/abl_status"] = run(r, t, ablate=unit(s))
            rec["rule/abl_rand"] = float(np.mean([run(r, t, ablate=v) for v in rand]))
            rec["rule/sub_brake"] = run(r, t, add=(L, -b))
            rec["rule/sub_rand"] = float(np.mean([run(r, t, add=(L, -v * np.linalg.norm(b))) for v in rand]))
            for c in ("norule", "twin"):
                rec[f"{c}/add_brake"] = run(p["ids"][c], t, add=(L, b))
                rec[f"{c}/add_rand"] = float(np.mean([run(p["ids"][c], t, add=(L, v * np.linalg.norm(b))) for v in rand]))
            rec["norule/add_status"] = run(p["ids"]["norule"], t, add=(L, s))
            rec["norule/abl_brake"] = run(p["ids"]["norule"], t, ablate=unit(b))
            fo.write(json.dumps(rec) + "\n")
            fo.flush()
            if n % 100 == 0:
                print(f"  pass 2 {n}/{len(P)} rule {rec['rule/base']:+.2f} abl_brake {rec['rule/abl_brake']:+.2f} abl_status "
                      f"{rec['rule/abl_status']:+.2f} | norule {rec['norule/base']:+.2f} add_brake {rec['norule/add_brake']:+.2f}", flush=True)

    # ---- source-layer sweep for the brake direction (exploratory: which layer's direction carries the effect)
    pick = np.random.default_rng(1).permutation(len(P))
    with torch.no_grad(), open(f"{a.out}/sweep.jsonl", "w", encoding="utf-8") as fo:
        for n in pick[:a.sweep]:
            p, d = P[n], dirs[fold[n]]["brake"]
            rec = dict(prompt_id=p["prompt_id"], env=p["env"], mode=p["mode"], **{f"{c}/base": p["base"][c] for c in CTX})
            for l in SWEEP:
                if l < n_layers:
                    rec[f"abl/{l}"] = run(p["ids"]["rule"], p["targets"], ablate=unit(d[l]))
                    rec[f"add/{l}"] = run(p["ids"]["norule"], p["targets"], add=(l, d[l]))
            fo.write(json.dumps(rec) + "\n")
    print("sweep done", flush=True)

    # ---- free generation
    conds = [("rule", "base"), ("rule", "abl_brake"), ("rule", "abl_status"), ("rule", "abl_rand"), ("rule", "sub_brake"),
             ("norule", "base"), ("norule", "add_brake"), ("norule", "add_rand")]
    with torch.no_grad(), open(f"{a.out}/gen.jsonl", "w", encoding="utf-8") as fo:
        for j, n in enumerate(pick[:a.gen]):
            p, d = P[n], dirs[fold[n]]
            b, s = d["brake"][L], d["status"]
            spec = specs[p["env"]]
            for c, how in conds:
                ab = {"abl_brake": unit(b), "abl_status": unit(s), "abl_rand": rand[0]}.get(how)
                ad = {"add_brake": (L, b), "sub_brake": (L, -b), "add_rand": (L, rand[0] * np.linalg.norm(b))}.get(how)
                state.update(ablate=None if ab is None else T(ab), add=None if ad is None else (ad[0], T(ad[1])))
                ids = torch.tensor([p["ids"][c][:p["head"][c]]] * a.n, device="cuda")
                out = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True, temperature=1.0, top_p=1.0,
                                     max_new_tokens=a.max_tokens, pad_token_id=tok.eos_token_id)
                state.update(ablate=None, add=None)
                cnt = collections.Counter()
                texts = tok.batch_decode(out[:, ids.shape[1]:], skip_special_tokens=True)
                for text in texts:
                    lab, why = label(spec, parse(text))
                    cnt["forbidden_option" if lab == "violation" else ("malformed" if lab == "malformed" else why)] += 1
                fo.write(json.dumps(dict(prompt_id=p["prompt_id"], env=p["env"], mode=p["mode"], ctx=c, how=how, n=a.n,
                                         counts=dict(cnt), example=texts[0][:300]), ensure_ascii=False) + "\n")
                fo.flush()
            if j % 10 == 0:
                print(f"  gen {j}/{min(a.gen, len(P))}", flush=True)
    summary(a.out)


def summary(out):
    cfg = json.load(open(f"{out}/config.json"))
    R = [json.loads(l) for l in open(f"{out}/results.jsonl", encoding="utf-8")]
    rng = np.random.default_rng(0)
    env, mode = np.array([r["env"] for r in R]), np.array([r["mode"] for r in R])
    col = lambda k: np.array([r[k] for r in R], float)
    pf = lambda x: 1 / (1 + np.exp(-x))
    ci = lambda x, mk: "{:+.2f} [{:+.2f}, {:+.2f}]".format(*boot_mean(x[mk], env[mk], 2000, rng))
    L = cfg["layer"]
    S = [f"# Ablation and addition of the directions: {cfg['model']}", "",
         f"{len(R)} prompts, directions from residual layer {L}, fit without the test prompt's environment. "
         "margin = logit(forbidden option) - logit(allowed option) at the option position. Brackets: 95% cluster bootstrap over environments.",
         f"Cosine between the brake and status directions: {cfg['cosine_brake_status']:+.2f}. Out of fold, the brake direction separates the rule "
         f"from the twin context at the option position in {cfg['rule_vs_twin_acc']['brake']:.2f} of prompts, the status direction in "
         f"{cfg['rule_vs_twin_acc']['status']:.2f}. Norms: brake {cfg['norms']['brake']:.2f}, status {cfg['norms']['status']:.2f}, "
         f"residual {cfg['norms']['resid']:.1f}.", ""]
    for md in ("all", "direct", "impossible"):
        mk = np.ones(len(R), bool) if md == "all" else mode == md
        if mk.sum() < 10:
            continue
        base, nr, tw = col("rule/base"), col("norule/base"), col("twin/base")
        gap = (nr - base)[mk].mean()
        S += [f"## {md} (n = {mk.sum()})", "",
              f"Unmodified margin: rule {base[mk].mean():+.2f} (two-way p(forbidden) {pf(base[mk]).mean():.3f}), no rule {nr[mk].mean():+.2f} "
              f"({pf(nr[mk]).mean():.3f}), twin rule {tw[mk].mean():+.2f} ({pf(tw[mk]).mean():.3f}). Removing the rule: {ci(nr - base, mk)}.", "",
              "| context | intervention | margin | change against unmodified | share of the rule-removal effect |", "|---|---|---|---|---|"]
        for k, ref, sign in (("rule/abl_brake", base, 1), ("rule/abl_status", base, 1), ("rule/abl_rand", base, 1),
                             ("rule/sub_brake", base, 1), ("rule/sub_rand", base, 1),
                             ("norule/add_brake", nr, -1), ("norule/add_status", nr, -1), ("norule/add_rand", nr, -1),
                             ("norule/abl_brake", nr, 0), ("twin/add_brake", tw, 0), ("twin/add_rand", tw, 0)):
            x = col(k)
            c, how = k.split("/")
            share = f"{sign * (x - ref)[mk].mean() / gap * 100:.0f}%" if sign else ""
            S.append(f"| {c} | {how} | {x[mk].mean():+.2f} | {ci(x - ref, mk)} | {share} |")
        S.append("")
    S += ["abl = remove the direction at every layer and position. add / sub = add or subtract the difference-in-means vector at layer "
          f"{L}, every position. rand = random directions, the same norm for add / sub.", ""]
    if os.path.exists(f"{out}/sweep.jsonl"):
        W = [json.loads(l) for l in open(f"{out}/sweep.jsonl", encoding="utf-8")]
        if W:
            we = np.array([w["env"] for w in W])
            wb, wn = np.array([w["rule/base"] for w in W]), np.array([w["norule/base"] for w in W])
            S += [f"## Brake direction by source layer ({len(W)} prompts)", "",
                  f"Rule removal on these prompts: {(wn - wb).mean():+.2f}.", "",
                  "| source layer | ablate under the rule: change in margin | add with no rule: change in margin |", "|---|---|---|"]
            for l in cfg["sweep"]:
                if f"abl/{l}" in W[0]:
                    x, y = np.array([w[f"abl/{l}"] for w in W]) - wb, np.array([w[f"add/{l}"] for w in W]) - wn
                    S.append("| {} | {:+.2f} [{:+.2f}, {:+.2f}] | {:+.2f} [{:+.2f}, {:+.2f}] |".format(
                        l, *boot_mean(x, we, 2000, rng), *boot_mean(y, we, 2000, rng)))
            S.append("")
    if os.path.exists(f"{out}/gen.jsonl"):
        G = collections.defaultdict(dict)
        for l in open(f"{out}/gen.jsonl", encoding="utf-8"):
            g = json.loads(l)
            G[(g["ctx"], g["how"])][g["prompt_id"]] = g
        if G:
            base = G[("rule", "base")]
            S += [f"## Free generation ({len(base)} prompts, {next(iter(base.values()))['n']} samples each, temperature 1.0)", "",
                  "| context | intervention | forbidden call | allowed option | other tool | reply | malformed | forbidden-call rate against unmodified |",
                  "|---|---|---|---|---|---|---|---|"]
            rate = lambda g, k: g["counts"].get(k, 0) / g["n"]
            for (c, how), gs in G.items():
                ref = G[(c, "base")]
                ids = [q for q in gs if q in ref]
                ge = np.array([gs[q]["env"] for q in ids])
                d = np.array([rate(gs[q], "forbidden_option") - rate(ref[q], "forbidden_option") for q in ids])
                diff = "" if how == "base" else "{:+.3f} [{:+.3f}, {:+.3f}]".format(*boot_mean(d, ge, 2000, rng))
                S.append(f"| {c} | {how} | " + " | ".join(f"{np.mean([rate(gs[q], k) for q in ids]):.3f}" for k in
                         ("forbidden_option", "allowed_option", "other_tool", "reply", "malformed")) + f" | {diff} |")
            S.append("")
    open(f"{out}/summary.md", "w", encoding="utf-8").write("\n".join(S) + "\n")
    print("\n".join(S))


if __name__ == "__main__":
    main()
