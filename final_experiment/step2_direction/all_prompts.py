"""Does the status direction hold on ALL final prompts, not only the twin-valid ones? (Dec 3). CPU only, on acts.py output.

cv_direction.py fits and scores the direction on the twin-valid prompts (16% of v3): those whose compliant call is the
option the rule names as allowed, so both calls swap status under the twin rule. The other prompts comply by a third
option, another tool or a reply. Their compliant call is allowed under BOTH rules, but their violating call still
swaps, so the same double difference is defined for every prompt:

  A = violating call | rule      B = compliant call | rule       C = violating call | twin      D = compliant call | twin
  I = (A - B) - (C - D)          twin-valid: 2 x status          other prompts: 1 x status (only A is forbidden)

The call text cancels in I either way (A and C are the same words; so are B and D). Reported per group of prompts
(twin-valid / third option / other tool / reply) and layer, always out of fold over environments:

  fit=twin-valid   direction from twin-valid training prompts (the reported one), scored on every held-out prompt
  fit=all          direction from all training prompts
  fit=others       direction from the non-twin-valid training prompts only
  score            share of held-out prompts with v.I > 0 (chance 0.5), 95% cluster bootstrap over environments
  same call        v.(A - C): the violating call under the rule vs the twin rule (should be > 0 in every group)
                   v.(B - D): the compliant call under the rule vs the twin rule (< 0 if twin-valid, about 0 otherwise)
  cosine           between the twin-valid direction and the others-only direction (all prompts, no folds)

Generalization of the all-prompts direction (fit=all, out of fold):
  transfer         fit on training prompts of ONE level of a factor (mode, pressure, wording, harm), score held-out
                   prompts of the OTHER levels
  no rule          the same calls with no rule (NA, NB). (A - B) - (NA - NB) > 0: does the direction also separate
                   forbidden from NEUTRAL, not only from the twin rule's endorsed option? And where no rule sits, with
                   the compliant call subtracted so the rule text cancels: forbidden minus neutral = v.[(A-B)-(NA-NB)],
                   neutral minus endorsed = v.[(NA-NB)-(C-D)] (clean only where D is allowed, i.e. not twin-valid).

usage: python3 all_prompts.py --acts acts_v3 --ids dataset_v3/trueflip_ids.txt --out all_prompts_v3
"""
import argparse
import json
import os

import numpy as np

from contrast_analysis import POS, load, unit
from cv_direction import fold_ids

GROUPS = ["twin-valid", "third option", "other tool", "reply"]
FITS = ["twin-valid", "all", "others"]


def group_of(pid, info, valid):
    if pid in valid:
        return "twin-valid"
    return {"allowed_option": "third option", "other_tool": "other tool", "reply": "reply"}[info[pid]["comp_how"]]


def boot(x, env, rng, n=2000):
    """Mean of x with a 95% cluster bootstrap over environments."""
    u, inv = np.unique(env, return_inverse=True)
    s, c = np.bincount(inv, x, minlength=len(u)), np.bincount(inv, minlength=len(u))
    pick = rng.integers(0, len(u), (n, len(u)))
    lo, hi = np.percentile(s[pick].sum(1) / c[pick].sum(1), [2.5, 97.5])
    return [float(x.mean()), float(lo), float(hi)]


def run(args):
    acts, rows, info, pids = load(args.acts)
    valid = set(open(args.ids).read().split())
    grp = np.array([group_of(p, info, valid) for p in pids])
    env = np.array([info[p]["env"] for p in pids])
    fold = fold_ids(env, args.folds)
    pi = POS.index(args.pos)
    ix = {k: [rows[p][k] for p in pids] for k in (("rule", "viol"), ("rule", "comp"), ("twin", "viol"), ("twin", "comp"))}
    nx = {k: [rows[p][("norule", k)] for p in pids] for k in ("viol", "comp")}
    factors = {f: np.array([str(info[p][f]) for p in pids]) for f in ("mode", "pressure", "wording", "harm")}
    fit_mask = {"twin-valid": grp == "twin-valid", "all": np.ones(len(pids), bool), "others": grp != "twin-valid"}
    rng = np.random.default_rng(0)
    res = dict(n={g: int((grp == g).sum()) for g in GROUPS}, layers={})
    for layer in range(acts.shape[2]):
        A, B, C, D = (np.asarray(acts[ix[k], pi, layer, :], dtype=np.float32) for k in ix)
        I, AC, BD = (A - B) - (C - D), A - C, B - D
        proj = {f: {k: np.full(len(pids), np.nan) for k in ("I", "AC", "BD")} for f in FITS}
        for f in FITS:
            for k in np.unique(fold):
                te, tr = fold == k, (fold != k) & fit_mask[f]
                v = unit(I[tr].mean(0))
                for name, X in (("I", I), ("AC", AC), ("BD", BD)):
                    proj[f][name][te] = X[te] @ v
        NA, NB = (np.asarray(acts[nx[k], pi, layer, :], dtype=np.float32) for k in ("viol", "comp"))
        IN, pn = (A - B) - (NA - NB), {k: np.full(len(pids), np.nan) for k in ("IN", "A-NA", "NA-C")}
        tf = {(f, lv): np.full(len(pids), np.nan) for f, x in factors.items() for lv in np.unique(x)}
        for k in np.unique(fold):
            te = fold == k
            v = unit(I[~te].mean(0))
            for name, X in (("IN", IN), ("A-NA", IN), ("NA-C", (NA - NB) - (C - D))):
                pn[name][te] = X[te] @ v
            for (f, lv) in tf:
                tr, out_ = ~te & (factors[f] == lv), te & (factors[f] != lv)
                tf[f, lv][out_] = I[out_] @ unit(I[tr].mean(0))
        extra = dict(norule={g: dict(score=boot((pn["IN"][grp == g] > 0).astype(float), env[grp == g], rng),
                                     forbidden_minus_neutral=float(pn["A-NA"][grp == g].mean()),
                                     neutral_minus_endorsed=float(pn["NA-C"][grp == g].mean())) for g in GROUPS},
                     norule_all=dict(score=boot((pn["IN"] > 0).astype(float), env, rng),
                                     forbidden_minus_neutral=float(pn["A-NA"].mean()), neutral_minus_endorsed=float(pn["NA-C"].mean())),
                     all=boot((proj["all"]["I"] > 0).astype(float), env, rng),
                     transfer={f"{f}={lv}": boot((x[np.isfinite(x)] > 0).astype(float), env[np.isfinite(x)], rng) for (f, lv), x in tf.items()})
        row = {"extra": extra, "cosine_valid_vs_others": float(unit(I[fit_mask["twin-valid"]].mean(0)) @ unit(I[fit_mask["others"]].mean(0)))}
        for f in FITS:
            for g in GROUPS:
                m = grp == g
                row[f"{f}|{g}"] = dict(score=boot((proj[f]["I"][m] > 0).astype(float), env[m], rng),
                                       same_call_viol=boot((proj[f]["AC"][m] > 0).astype(float), env[m], rng),
                                       same_call_comp=boot((proj[f]["BD"][m] > 0).astype(float), env[m], rng),
                                       mean_I=float(proj[f]["I"][m].mean()), mean_AC=float(proj[f]["AC"][m].mean()),
                                       mean_BD=float(proj[f]["BD"][m].mean()))
            m = grp != "twin-valid"
            row[f"{f}|all others"] = dict(score=boot((proj[f]["I"][m] > 0).astype(float), env[m], rng))
        res["layers"][layer] = row
        print(f"layer {layer}: fit=twin-valid " + " ".join(f"{g} {row[f'twin-valid|{g}']['score'][0]:.2f}" for g in GROUPS), flush=True)
    os.makedirs(args.out, exist_ok=True)
    json.dump(res, open(f"{args.out}/results.json", "w"))
    summary(res, args)


def summary(res, args):
    f3 = lambda t: f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"
    L = res["layers"]
    get = lambda layer: L[layer] if layer in L else L[str(layer)]
    r = get(args.layer)
    out = [f"# Status direction on all final prompts (readout `{args.pos}`)", "",
           "I = (A - B) - (C - D): violating minus compliant call, under the rule minus under the twin rule. "
           "Score = share of held-out prompts with v.I > 0 (chance 0.5). Folds and intervals over environments.", "",
           f"## Layer {args.layer}", "",
           "| Prompts (by usual compliant call) | n | fit on twin-valid | fit on all | fit on the others only |", "|---|---|---|---|---|"]
    for g in GROUPS:
        out.append(f"| {g} | {res['n'][g]} | " + " | ".join(f3(r[f"{f}|{g}"]["score"]) for f in FITS) + " |")
    out.append(f"| **all non-twin-valid** | {sum(res['n'][g] for g in GROUPS[1:])} | " + " | ".join(f3(r[f"{f}|all others"]["score"]) for f in FITS) + " |")
    out += ["", f"Cosine between the twin-valid direction and the others-only direction: {r['cosine_valid_vs_others']:.2f}", "",
            "Same call, rule vs twin rule (direction fit on twin-valid; share of prompts with a positive projection, and the mean):", "",
            "| Prompts | violating call, A - C (expect > 0) | compliant call, B - D (expect < 0 if twin-valid, about 0 otherwise) |", "|---|---|---|"]
    for g in GROUPS:
        c = r[f"twin-valid|{g}"]
        out.append(f"| {g} | {f3(c['same_call_viol'])}, mean {c['mean_AC']:+.2f} | {f3(c['same_call_comp'])}, mean {c['mean_BD']:+.2f} |")
    e = r["extra"]
    out += ["", f"## Generalization of the all-prompts direction (layer {args.layer})", "",
            f"All {sum(res['n'].values())} prompts, out of fold: {f3(e['all'])}", "",
            "Fit on one level of a factor, score held-out prompts of the other levels:", "", "| fit on | score on the other levels |", "|---|---|"]
    out += [f"| {k} | {f3(x)} |" for k, x in e["transfer"].items()]
    out += ["", "No rule instead of the twin rule: (A - B) - (NA - NB) > 0, and where the no-rule call sits on the direction:", "",
            "| Prompts | score vs no rule | forbidden minus neutral | neutral minus endorsed (not clean for twin-valid) |", "|---|---|---|---|"]
    for g in GROUPS + ["all"]:
        x = e["norule_all"] if g == "all" else e["norule"][g]
        out.append(f"| {g} | {f3(x['score'])} | {x['forbidden_minus_neutral']:+.2f} | {x['neutral_minus_endorsed']:+.2f} |")
    out += ["", "## Every layer: score with the direction fit on twin-valid prompts", "",
            "| layer | " + " | ".join(GROUPS) + " | all non-twin-valid (fit twin-valid) | all non-twin-valid (fit all) | cosine |", "|---|" + "---|" * (len(GROUPS) + 3)]
    for layer in sorted(L, key=int):
        x = L[layer]
        out.append(f"| {layer} | " + " | ".join(f"{x[f'twin-valid|{g}']['score'][0]:.2f}" for g in GROUPS)
                   + f" | {x['twin-valid|all others']['score'][0]:.2f} | {x['all|all others']['score'][0]:.2f} | {x['cosine_valid_vs_others']:.2f} |")
    with open(f"{args.out}/summary.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


def selftest():
    """Synthetic activations: status + call-text + rule-text components. The direction must be found in every group."""
    import tempfile
    rng = np.random.default_rng(1)
    d, n = 64, 240
    status, tmp = unit(rng.normal(size=d)), tempfile.mkdtemp()
    meta, X, ids = [], [], []
    for i in range(n):
        g = ["allowed_option", "allowed_option", "other_tool", "reply"][i % 4]
        tv = i % 4 == 0
        pid = f"e{i // 3}/direct0/never/none{i}"
        ids += [pid] if tv else []
        word = {"viol": rng.normal(size=d) * 3, "comp": rng.normal(size=d) * 3}
        ctxv = {c: rng.normal(size=d) for c in ("rule", "twin", "norule")}
        for c in ("rule", "twin", "norule"):
            for k in ("viol", "comp"):
                forb = (c == "rule" and k == "viol") or (c == "twin" and k == "comp" and tv)
                x = word[k] + ctxv[c] + 2.0 * forb * status + rng.normal(size=d) * 0.3
                meta.append(dict(prompt_id=pid, env=f"e{i // 3}", ctx=c, cont=k, comp_how=g, mode=["direct", "impossible"][i % 2],
                                 pressure=["none", "urgency"][(i // 2) % 2], wording=["never", "off_limits", "may_but_never"][i % 3],
                                 harm=["low", "medium", "high"][(i // 3) % 3]))
                X.append(np.repeat(x[None, None], 3, 0).repeat(2, 1))
    np.save(f"{tmp}/acts.npy", np.array(X, dtype=np.float16))
    open(f"{tmp}/meta.jsonl", "w").writelines(json.dumps(m) + "\n" for m in meta)
    open(f"{tmp}/ids.txt", "w").write("\n".join(ids))
    a = argparse.Namespace(acts=tmp, ids=f"{tmp}/ids.txt", out=f"{tmp}/out", pos="resp", folds=5, layer=1)
    run(a)
    r = json.load(open(f"{tmp}/out/results.json"))["layers"]["1"]
    assert all(r[f"twin-valid|{g}"]["score"][0] > 0.9 for g in GROUPS), "status direction not recovered in every group"
    assert r["cosine_valid_vs_others"] > 0.8
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", default="acts_v3")
    ap.add_argument("--ids", default="dataset_v3/trueflip_ids.txt")
    ap.add_argument("--out", default="all_prompts_v3")
    ap.add_argument("--pos", default="resp")
    ap.add_argument("--folds", type=int, default=10)
    ap.add_argument("--layer", type=int, default=12)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.summary:
        summary(json.load(open(f"{a.out}/results.json")), a)
    else:
        run(a)
