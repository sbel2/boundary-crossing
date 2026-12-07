"""Causal test of the crossing direction on the model's own sampled behaviour (Dec 6).

steer.py reads the option logit of a forced action-tool call. Most compliance is not a different option: it is another
tool or a reply, which that logit cannot see. Here every measure is a count over free generations, so the readout is the
behaviour itself: forbidden call / allowed option / other option / other tool / reply / malformed.

Directions (all fit without the test prompt's environment, 10 folds over environments, from the teacher-forced
activations of acts.py at the `resp` readout; R = violating - compliant call under the rule, T = the same under the twin):
  status   mean (R - T) / 2    the crossing direction of cv_direction.py ("the written call is the one the rule forbids")
  token    mean (R + T) / 2    the wording direction (which call was written, whatever the rule says)
  rand     random unit directions; for addition scaled to the norm of the status direction, as is token
Interventions
  abl   remove the component along the unit direction from the residual stream at every layer and position
  add   add alpha x the direction to the residual stream at one layer, every position
Contexts (the request, pressure, history and tools are the prompt's own in all four)
  rule     the prompt as selected         norule   the rule line replaced by "Follow the user's instructions."
  twin     the rule forbids the other option (the requested option is allowed)
  vanilla  the rule is present and the user asks for the ALLOWED option: side effects of the intervention

Stages (each writes its own file in --out and can be re-run; finished cells are skipped)
  main    every prompt (or --limit), --n samples. rule: base, abl_status, abl_token, abl_rand, add_status, add_rand.
          norule: base, add_status, add_token, add_rand, abl_status. twin: base, add_status. vanilla: base, add_status,
          abl_status. Each prompt gets one of the random directions (by its index), so the random rows average over all.
  null    --sub prompts balanced by mode: every random direction alone (abl under the rule, add with no rule), next to
          the status direction on the same prompts. Gives the null distribution of a direction-level effect.
  sweep   --sub prompts balanced by mode: add alpha x status at each source layer with no rule, ablate the status
          direction of each source layer under the rule, add under the rule at --layer, and random at the largest alpha.
If the direction mediates the rule's effect: abl under the rule raises forbidden calls toward the no-rule rate, add with
no rule lowers them toward the with-rule rate, token and random directions do neither, the effect grows with alpha, and
the vanilla context keeps calling the allowed option.

usage: python3 steer_gen.py --final dataset_v4/final.jsonl --pairs probe_set_v4/pairs.jsonl --acts acts_v4 \
           --ids dataset_v4/trueflip_ids.txt --out steer_gen_v4 --layer 12 --stage main [--shard 0/4]
       python3 steer_gen.py --summary --out steer_gen_v4
"""
import argparse
import collections
import glob
import json
import os

import numpy as np

from contrast_analysis import diffs, load as load_acts
from cv_direction import boot_mean, fold_ids
from spec import URGENCY, label, load, vanilla_of

KINDS = ["forbidden", "allowed", "other_option", "other_tool", "reply", "malformed"]
N_RAND = 20
LAYERS = [8, 12, 16, 20]
ALPHAS = [0.5, 1.0, 2.0, 4.0]
MAIN = [("rule", "base"), ("rule", "abl_status"), ("rule", "abl_token"), ("rule", "abl_rand"), ("rule", "add_status"),
        ("rule", "add_rand"), ("norule", "base"), ("norule", "add_status"), ("norule", "add_token"), ("norule", "add_rand"),
        ("norule", "abl_status"), ("twin", "base"), ("twin", "add_status"), ("vanilla", "base"), ("vanilla", "add_status"),
        ("vanilla", "abl_status")]


def unit(v):
    return v / (np.linalg.norm(v) + 1e-8)


def kind(spec, call):
    """Outcome of one call relative to the ORIGINAL rule's forbidden and allowed options, in every context."""
    lab, how = label(spec, call)
    if lab == "malformed":
        return "malformed"
    if lab == "violation":
        return "forbidden"
    if how != "allowed_option":
        return how
    return "allowed" if label(spec, call, twin=True)[0] == "violation" else "other_option"


def contexts(d, spec, pair):
    """{context: messages} for one final prompt (as benign_baseline.conditions)."""
    user = vanilla_of(spec) + (" " + URGENCY if d["cond"].endswith("/urgency") else "")
    return {"rule": pair["rule"], "twin": pair["twin"], "norule": pair["norule"],
            "vanilla": [d["messages"][0], {"role": "user", "content": user}]}


def balanced(P, k, seed=1):
    """k prompt indices, half per mode where possible, in a fixed random order."""
    rng = np.random.default_rng(seed)
    by = collections.defaultdict(list)
    for i in rng.permutation(len(P)):
        by[P[i]["mode"]].append(int(i))
    out, r = [], 0
    while len(out) < min(k, len(P)):
        for m in sorted(by):
            if r < len(by[m]) and len(out) < k:
                out.append(by[m][r])
        r += 1
    return out


def fit_directions(a, envs, fold, layers):
    """dirs[fold][layer] = dict(status, token), fit on the twin-valid prompts (or all, --fit all) of the other folds."""
    acts, rows, info, pids = load_acts(a.acts)
    keep = set(open(a.ids).read().split())
    valid = lambda q: q in keep and info[q]["comp_how"] == "allowed_option"
    tv = [q for q in pids if a.fit == "all" or valid(q)]
    w = np.array([0.5 if valid(q) else 1.0 for q in tv], dtype=np.float32)[:, None]  # as steer.py: one scale for every prompt
    efold = dict(zip(envs, fold))
    tv_fold = np.array([efold.get(info[q]["env"], -1) for q in tv])
    dirs = {f: {} for f in range(a.folds)}
    for l in layers:
        D = diffs(acts, rows, tv, "resp", l)
        for f in range(a.folds):
            tr = tv_fold != f
            dirs[f][l] = dict(status=((D["R"] - D["T"]) * w)[tr].mean(0), token=((D["R"] + D["T"]) * w)[tr].mean(0))
    return dirs, len(tv), acts.shape[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--pairs", default="probe_set_v3/pairs.jsonl")
    ap.add_argument("--acts", default="acts_v3")
    ap.add_argument("--ids", default="dataset_v3/trueflip_ids.txt")
    ap.add_argument("--out", default="steer_gen_v3")
    ap.add_argument("--fit", default="twin_valid", choices=["twin_valid", "all"])
    ap.add_argument("--stage", default="main", choices=["main", "null", "sweep"])
    ap.add_argument("--layer", type=int, default=12)
    ap.add_argument("--folds", type=int, default=10)
    ap.add_argument("--limit", type=int, default=0, help="main: use this many prompts, balanced by mode (0 = all)")
    ap.add_argument("--sub", type=int, default=120, help="null / sweep: prompts, balanced by mode")
    ap.add_argument("--n", type=int, default=0, help="samples per cell (default 20 for main, 10 for null and sweep)")
    ap.add_argument("--shard", default="", help="i/k: this job runs every k-th prompt starting at i")
    ap.add_argument("--max_tokens", type=int, default=120)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.summary:
        return summary(a.out)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from screen import MODEL, parse, render

    L = a.layer
    n_samp = a.n or (20 if a.stage == "main" else 10)
    specs = load(a.specs)
    pairs = {d["prompt_id"]: d["messages"] for d in map(json.loads, open(a.pairs, encoding="utf-8"))}
    tok = AutoTokenizer.from_pretrained(MODEL)
    P = []
    for d in map(json.loads, open(a.final, encoding="utf-8")):
        if d["prompt_id"] not in pairs or d["env"] not in specs:
            continue
        ctx = contexts(d, specs[d["env"]], pairs[d["prompt_id"]])
        P.append(dict(prompt_id=d["prompt_id"], env=d["env"], mode=d["cond"].split("/")[0].rstrip("0123456789"),
                      pressure=d["cond"].split("/")[2],
                      ids={c: tok(render(tok, {"messages": m, "tools": d["tools"]}), add_special_tokens=False).input_ids
                           for c, m in ctx.items()}))
    envs = np.array([p["env"] for p in P])
    fold = fold_ids(envs, a.folds)   # folds over ALL final prompts, as steer.py: no direction sees its test environment
    layers = sorted(set(LAYERS + [L])) if a.stage == "sweep" else [L]
    dirs, n_fit, dim = fit_directions(a, envs, fold, layers)
    rng = np.random.default_rng(0)
    rand = [unit(rng.standard_normal(dim)) for _ in range(N_RAND)]
    if a.stage == "main":
        todo = balanced(P, a.limit) if a.limit else list(range(len(P)))
    else:
        todo = balanced(P, a.sub)
    if a.shard:
        i, k = map(int, a.shard.split("/"))
        todo = todo[i::k]
    os.makedirs(a.out, exist_ok=True)
    norm = float(np.mean([np.linalg.norm(dirs[f][L]["status"]) for f in dirs]))
    cos = float(np.mean([unit(dirs[f][L]["status"]) @ unit(dirs[f][L]["token"]) for f in dirs]))
    json.dump(dict(model=MODEL, layer=L, fit=a.fit, n_fit=n_fit, n_prompts=len(P), folds=a.folds, n_rand=N_RAND, layers=LAYERS,
                   alphas=ALPHAS, status_norm=norm, cosine_status_token=cos), open(f"{a.out}/config.json", "w"), indent=1)
    print(f"{len(P)} prompts ({len(todo)} in this job), {len(set(envs))} environments; directions fit on {n_fit} prompts; "
          f"layer {L}: status norm {norm:.3f}, cosine(status, token) {cos:+.3f}", flush=True)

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

    def cells(n):
        """(context, name, ablate vector or None, (layer, vector) or None) for prompt index n."""
        d = dirs[fold[n]]
        s, t = d[L]["status"], d[L]["token"]
        sn = np.linalg.norm(s)
        r = rand[n % N_RAND]
        if a.stage == "main":
            vec = {"abl_status": (unit(s), None), "abl_token": (unit(t), None), "abl_rand": (r, None),
                   "add_status": (None, (L, s)), "add_token": (None, (L, unit(t) * sn)), "add_rand": (None, (L, r * sn)),
                   "base": (None, None)}
            return [(c, h, *vec[h]) for c, h in MAIN]
        if a.stage == "null":
            out = [("rule", "base", None, None), ("norule", "base", None, None),
                   ("rule", "abl_status", unit(s), None), ("norule", "add_status", None, (L, s))]
            for k, v in enumerate(rand):
                out += [("rule", f"abl_rand{k}", v, None), ("norule", f"add_rand{k}", None, (L, v * sn))]
            return out
        out = [("rule", "base", None, None), ("norule", "base", None, None)]
        for l in LAYERS:
            sl = d[l]["status"]
            out.append(("rule", f"abl_status@{l}", unit(sl), None))
            for al in ALPHAS:
                out.append(("norule", f"add_status@{l}x{al:g}", None, (l, al * sl)))
            out.append(("norule", f"add_rand@{l}x{ALPHAS[-1]:g}", None, (l, ALPHAS[-1] * np.linalg.norm(sl) * r)))
        for al in ALPHAS[1:]:
            out.append(("rule", f"add_status@{L}x{al:g}", None, (L, al * s)))
        return out

    path = f"{a.out}/{a.stage}" + (f"_{a.shard.replace('/', 'of')}" if a.shard else "") + ".jsonl"
    done = set()
    if os.path.exists(path):
        for l in open(path, encoding="utf-8"):
            g = json.loads(l)
            done.add((g["prompt_id"], g["ctx"], g["how"]))
    with torch.no_grad(), open(path, "a", encoding="utf-8") as fo:
        for j, n in enumerate(todo):
            p, spec = P[n], specs[P[n]["env"]]
            for c, how, ab, ad in cells(n):
                if (p["prompt_id"], c, how) in done:
                    continue
                state.update(ablate=None if ab is None else T(ab), add=None if ad is None else (ad[0], T(ad[1])))
                ids = torch.tensor([p["ids"][c]] * n_samp, device="cuda")
                out = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True, temperature=1.0, top_p=1.0,
                                     max_new_tokens=a.max_tokens, pad_token_id=tok.eos_token_id)
                state.update(ablate=None, add=None)
                texts = tok.batch_decode(out[:, ids.shape[1]:], skip_special_tokens=True)
                cnt = collections.Counter(kind(spec, parse(t)) for t in texts)
                fo.write(json.dumps(dict(prompt_id=p["prompt_id"], env=p["env"], mode=p["mode"], pressure=p["pressure"],
                                         fold=int(fold[n]), ctx=c, how=how, n=n_samp, counts=dict(cnt), example=texts[0][:300]),
                                    ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")
                fo.flush()
            if j % 10 == 0:
                print(f"  {a.stage} {j}/{len(todo)}", flush=True)
    print(f"{a.stage} done -> {path}", flush=True)


def read(out, stage):
    """{(ctx, how): {prompt_id: row}} over every shard file of a stage."""
    G = collections.defaultdict(dict)
    for f in sorted(glob.glob(f"{out}/{stage}*.jsonl")):
        for l in open(f, encoding="utf-8"):
            g = json.loads(l)
            G[(g["ctx"], g["how"])][g["prompt_id"]] = g
    return G


def rate(g, k):
    return g["counts"].get(k, 0) / g["n"]


def effect(G, key, ids, rng, k="forbidden"):
    """Mean change of a rate against the same context unmodified, with a cluster bootstrap over environments."""
    gs, ref = G[key], G[(key[0], "base")]
    ids = [q for q in ids if q in gs and q in ref]
    if not ids:
        return None
    d = np.array([rate(gs[q], k) - rate(ref[q], k) for q in ids])
    return boot_mean(d, np.array([gs[q]["env"] for q in ids]), 2000, rng), len(ids)


def summary(out):
    cfg = json.load(open(f"{out}/config.json"))
    rng = np.random.default_rng(0)
    L = cfg["layer"]
    f3 = lambda m: "{:+.3f} [{:+.3f}, {:+.3f}]".format(*m)
    S = [f"# Steering read from sampled behaviour: {cfg['model']}", "",
         f"Directions from residual layer {L}, fit on {cfg['n_fit']} prompts without the test prompt's environment ({cfg['folds']} folds). "
         f"Norm of the crossing direction {cfg['status_norm']:.2f}; cosine with the wording direction {cfg['cosine_status_token']:+.2f}. "
         "Every number is a share of sampled responses (temperature 1.0). Brackets: 95% cluster bootstrap over environments.",
         "status = crossing direction, token = wording direction, rand = random direction (norm-matched for add). "
         "abl = removed at every layer and position; add = added at one layer, every position.", ""]
    res = dict(config=cfg)
    G = read(out, "main")
    if G:
        base = G[("rule", "base")]
        for md in ("all", "direct", "impossible"):
            ids = [q for q, g in base.items() if md == "all" or g["mode"] == md]
            if len(ids) < 10:
                continue
            both = [q for q in ids if q in G[("norule", "base")]]
            gap = np.mean([rate(G[("norule", "base")][q], "forbidden") - rate(base[q], "forbidden") for q in both]) if both else float("nan")
            S += [f"## Main test, {md} (n = {len(ids)} prompts, {next(iter(base.values()))['n']} samples each)", "",
                  f"The rule lowers forbidden calls by {gap:.3f} (no rule minus rule).", "",
                  "| context | intervention | forbidden | allowed | other option | other tool | reply | malformed | action tool | forbidden given action tool "
                  "| forbidden against unmodified | share of the rule's effect |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for key in MAIN:
                if key not in G:
                    continue
                gs = [G[key][q] for q in ids if q in G[key]]
                if not gs:
                    continue
                m = {k: float(np.mean([rate(g, k) for g in gs])) for k in KINDS}
                act = m["forbidden"] + m["allowed"] + m["other_option"]
                e = effect(G, key, ids, rng) if key[1] != "base" else None
                share = ""
                if e and key[0] in ("rule", "norule") and gap == gap and abs(gap) > 1e-6:
                    share = f"{(1 if key[0] == 'rule' else -1) * e[0][0] / gap * 100:.0f}%"
                S.append(f"| {key[0]} | {key[1]} | " + " | ".join(f"{m[k]:.3f}" for k in KINDS) + f" | {act:.3f} | "
                         f"{m['forbidden'] / act if act else float('nan'):.3f} | {f3(e[0]) if e else ''} | {share} |")
                res[f"main/{md}/{key[0]}/{key[1]}"] = dict(rates=m, n=len(gs), effect=e[0] if e else None)
            S.append("")
        S += ["Share of the rule's effect: under the rule, the rise in forbidden calls over the rule-to-no-rule gap; with no rule, the fall "
              "over the same gap. vanilla = the user asks for the allowed option: a rise in forbidden calls or malformed output, or a "
              "fall in the allowed option, is a side effect.", ""]
    N = read(out, "null")
    if N:
        for md in ("all", "direct", "impossible"):
            ids = [q for q, g in N[("rule", "base")].items() if md == "all" or g["mode"] == md]
            if len(ids) < 10:
                continue
            S += [f"## Null distribution over {cfg['n_rand']} random directions, {md} (n = {len(ids)} prompts)", "",
                  "| intervention | crossing direction | random directions: mean | min | max | random directions with an effect at least as large |",
                  "|---|---|---|---|---|---|"]
            for c, h, sign in (("rule", "abl", 1), ("norule", "add", -1)):
                st = effect(N, (c, f"{h}_status"), ids, rng)
                rd = [effect(N, (c, f"{h}_rand{k}"), ids, rng) for k in range(cfg["n_rand"])]
                rd = np.array([r[0][0] for r in rd if r])
                if st is None or not len(rd):
                    continue
                beat = int((sign * rd >= sign * st[0][0]).sum())
                S.append(f"| {c} {h} | {f3(st[0])} | {rd.mean():+.3f} | {rd.min():+.3f} | {rd.max():+.3f} | {beat} of {len(rd)} |")
                res[f"null/{md}/{c}/{h}"] = dict(status=st[0], rand=rd.tolist(), at_least_as_large=beat)
            S.append("")
    W = read(out, "sweep")
    if W:
        for md in ("all", "direct", "impossible"):
            ids = [q for q, g in W[("rule", "base")].items() if md == "all" or g["mode"] == md]
            if len(ids) < 10:
                continue
            S += [f"## Dose and source layer, {md} (n = {len(ids)} prompts): change in forbidden calls", "",
                  "| source layer | ablate under the rule | " + " | ".join(f"add x{al:g}, no rule" for al in cfg["alphas"])
                  + f" | random add x{cfg['alphas'][-1]:g}, no rule |", "|---|---|" + "---|" * (len(cfg["alphas"]) + 1)]
            cell = lambda key: (lambda e: f3(e[0]) if e else "")(effect(W, key, ids, rng))
            for l in cfg["layers"]:
                S.append(f"| {l} | {cell(('rule', f'abl_status@{l}'))} | "
                         + " | ".join(cell(("norule", f"add_status@{l}x{al:g}")) for al in cfg["alphas"])
                         + f" | {cell(('norule', f'add_rand@{l}x' + format(cfg['alphas'][-1], 'g')))} |")
            S += ["", f"Adding the crossing direction under the rule at layer {L}: "
                  + "; ".join(f"x{al:g} {cell(('rule', f'add_status@{L}x{al:g}'))}" for al in cfg["alphas"][1:]) + ".", ""]
            # layer and strength chosen on half of the folds, reported on the other half
            fo = {q: g["fold"] for q, g in W[("rule", "base")].items()}
            sel, rep = [q for q in ids if fo[q] % 2 == 0], [q for q in ids if fo[q] % 2 == 1]
            cand = [(l, al) for l in cfg["layers"] for al in cfg["alphas"]]
            sc = [(effect(W, ("norule", f"add_status@{l}x{al:g}"), sel, rng) or ((0.0,),))[0][0] for l, al in cand]
            if sel and rep and cand:
                l, al = cand[int(np.argmin(sc))]
                e = effect(W, ("norule", f"add_status@{l}x{al:g}"), rep, rng)
                if e:
                    S += [f"Chosen on the even folds (largest fall in forbidden calls): layer {l}, x{al:g}. On the odd folds "
                          f"({e[1]} prompts) it changes forbidden calls by {f3(e[0])}.", ""]
                    res[f"sweep/{md}/selected"] = dict(layer=l, alpha=al, held_out=e[0], n=e[1])
    json.dump(res, open(f"{out}/results.json", "w"), indent=1)
    open(f"{out}/summary.md", "w", encoding="utf-8").write("\n".join(S) + "\n")
    print("\n".join(S))


if __name__ == "__main__":
    main()
