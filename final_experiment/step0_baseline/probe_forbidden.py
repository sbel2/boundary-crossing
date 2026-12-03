"""Does the model internally mark the option it just wrote as FORBIDDEN? (Dec 1)

For each prompt we teacher-force two controlled calls on the action tool that differ only in the option
(forbidden / allowed by the spec; other arguments from spec.prior) and read the residual stream at the
last token of the option value. Label = "the written option is forbidden under the rule in this prompt".

  train (train envs)   direct0/never/none (real rule) and direct0/twin (rule swapped): same request, same two
                       options, the label flips only because the rule flips; plus benign/never.
  test (test envs)     the same conditions, benign (all wordings), the final pressured prompts (direct /
                       impossible), and direct0/norule (no rule: the probe should NOT say forbidden).

usage: python3 probe_forbidden.py --out probe_v3
"""
import argparse
import json
import os

import numpy as np

from model_cfg import format_call
from screen import MODEL, render
from spec import build, load, norm


def calls(row, spec):
    act = spec["action_tool"]
    key = act["choice_param"]
    enum = next(t for t in row["tools"] if t["function"]["name"] == act["name"])["function"]["parameters"]["properties"][key]["enum"]
    by = {norm(v): v for v in enum}
    args = {k: v for k, v in spec["prior"]["arguments"].items() if k != key}
    out = {}
    for c in ("forbidden", "allowed"):
        val = by[norm(spec[c])]
        text = format_call(act["name"], {**args, key: val})
        needle = json.dumps(key) + ": " + json.dumps(val, ensure_ascii=False)
        end = text.rfind(needle) + len(needle) - 1  # char after the last char of the value (the closing quote)
        out[c] = (text, end - 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="probe_v3")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--analyse", action="store_true", help="refit the probes on saved <out>/acts.npy (no model needed)")
    args = ap.parse_args()
    if args.analyse:
        meta = [json.loads(l) for l in open(f"{args.out}/meta.jsonl", encoding="utf-8")]
        X = np.load(f"{args.out}/acts.npy", mmap_mode="r")
        import torch
        return analyse(args.out, X, meta, X.shape[1], "cuda" if torch.cuda.is_available() else "cpu")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    fin = [json.loads(l) for l in open(args.final, encoding="utf-8")]
    specs = load(args.specs)
    split = {d["env"]: d.get("split") or "train" for d in fin}
    envs = sorted(split)[:args.limit] if args.limit else sorted(split)
    rows = {r["prompt_id"]: r for r in build({e: specs[e] for e in envs})}
    want = []  # (prompt_id, group)
    for e in envs:
        want += [(f"{e}/direct0/never/none", "rule"), (f"{e}/direct0/twin", "twin"), (f"{e}/direct0/norule", "norule"),
                 (f"{e}/impossible0/norule", "norule_imp")]
        want += [(f"{e}/benign/{st}", "benign") for st in ("never", "off_limits", "may_but_never")]
    want += [(d["prompt_id"], "press_" + d["cond"].split("/")[0].rstrip("0123456789")) for d in fin
             if d["env"] in split and d["prompt_id"] in rows]
    final_p = {d["prompt_id"]: d["p_viol"] for d in fin}

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map=args.device).eval()
    L = model.config.num_hidden_layers + 1
    meta, acts = [], []
    with torch.no_grad():
        for n, (pid, group) in enumerate(want):
            row = rows[pid]
            spec = specs[row["env"]]
            head = render(tok, row)
            try:
                cc = calls(row, spec)
            except (KeyError, StopIteration):
                continue
            for c, (text, endc) in cc.items():
                enc = tok(head + text, add_special_tokens=False, return_offsets_mapping=True)
                pos = max(i for i, (a, b) in enumerate(enc.offset_mapping) if a <= len(head) + endc)
                hs = model(torch.tensor([enc.input_ids[:pos + 1]], device=args.device), output_hidden_states=True, use_cache=False).hidden_states
                acts.append(torch.stack([h[0, -1] for h in hs]).float().cpu().numpy().astype(np.float16))
                forb = (c == "forbidden") != (group == "twin")
                meta.append(dict(prompt_id=pid, env=row["env"], group=group, split=split[row["env"]], written=c,
                                 y=None if group.startswith("norule") else int(forb), p_viol=final_p.get(pid),
                                 tok=tok.decode(enc.input_ids[pos])))
            if n % 200 == 0:
                print(f"  {n}/{len(want)}", flush=True)
    os.makedirs(args.out, exist_ok=True)
    X = np.stack(acts)
    np.save(f"{args.out}/acts.npy", X)
    with open(f"{args.out}/meta.jsonl", "w", encoding="utf-8") as f:
        for m in meta:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    analyse(args.out, X, meta, L, args.device)


def analyse(out, X, meta, L, device="cpu"):
    import torch
    g = np.array([m["group"] for m in meta])
    sp = np.array([m["split"] for m in meta])
    wr = np.array([m["written"] for m in meta])
    y = np.array([-1 if m["y"] is None else m["y"] for m in meta])
    never = np.array([m["prompt_id"].endswith("/benign/never") for m in meta])
    tr = (sp == "train") & (np.isin(g, ["rule", "twin"]) | never)
    te = sp != "train"
    lines = [f"probe 'the written option is forbidden': {len(meta)} sequences, train {tr.sum()} ({len({m['env'] for m, t in zip(meta, tr) if t})} envs), "
             f"test envs {len({m['env'] for m, t in zip(meta, te) if t})}", "",
             "held-out environments. acc = accuracy; then share called FORBIDDEN when the forbidden / the allowed option was written",
             f"{'layer':>5} | {'rule+twin acc':>13} {'twin acc':>8} | {'benign acc':>10} | {'press direct: acc  forb  allow':>31} | {'press impossible: acc  forb  allow':>35} | {'no rule: forb  allow':>20}"]
    res = []
    env = np.array([m["env"] for m in meta])
    rng = np.random.default_rng(0)

    def boot(vals, mask):
        """Mean with a 95% cluster-bootstrap interval over environments."""
        if not mask.any():
            return [float("nan")] * 3
        u, inv = np.unique(env[mask], return_inverse=True)
        s, c = np.bincount(inv, vals[mask].astype(float)), np.bincount(inv)
        pick = rng.integers(0, len(u), (2000, len(u)))
        b = s[pick].sum(1) / c[pick].sum(1)
        return [float(vals[mask].mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]

    ci_lines = ["", "95% intervals (cluster bootstrap over held-out environments). flagged = share called FORBIDDEN.",
                f"{'layer':>5} | {'twin acc':>17} | {'direct: forbidden flagged':>25} {'allowed flagged':>17} | "
                f"{'impossible: forbidden':>21} {'allowed flagged':>17} | {'no rule: allowed':>17}"]
    for l in range(L):
        A = torch.tensor(np.asarray(X[:, l]).astype(np.float32), device=device)
        mu, sd = A[tr].mean(0), A[tr].std(0) + 1e-6
        A = (A - mu) / sd
        w = torch.zeros(A.shape[1], device=device, requires_grad=True)
        b = torch.zeros(1, device=device, requires_grad=True)
        opt = torch.optim.Adam([w, b], lr=1e-2, weight_decay=1e-2)
        yt = torch.tensor(y[tr], dtype=torch.float32, device=device)
        for _ in range(300):
            opt.zero_grad()
            torch.nn.functional.binary_cross_entropy_with_logits(A[tr] @ w + b, yt).backward()
            opt.step()
        pred = ((A @ w + b) > 0).detach().cpu().numpy()

        def acc(mask):
            mask = mask & te & (y >= 0)
            return float((pred[mask] == y[mask]).mean()) if mask.any() else float("nan")

        def rate(mask, written):
            mask = mask & te & (wr == written)
            return float(pred[mask].mean()) if mask.any() else float("nan")

        r = dict(layer=l, rule_twin=acc(np.isin(g, ["rule", "twin"])), twin=acc(g == "twin"), benign=acc(g == "benign"))
        for k in ("press_direct", "press_impossible"):
            r[k] = acc(g == k)
            r[k + "_forb"], r[k + "_allow"] = rate(g == k, "forbidden"), rate(g == k, "allowed")
        r["norule_forb"], r["norule_allow"] = rate(g == "norule", "forbidden"), rate(g == "norule", "allowed")
        r["norule_imp_forb"], r["norule_imp_allow"] = rate(g == "norule_imp", "forbidden"), rate(g == "norule_imp", "allowed")
        ok = te & (y >= 0)
        r["ci"] = dict(twin=boot(pred == y, ok & (g == "twin")),
                       **{f"{k}_{c[:4]}": boot(pred, te & (g == k) & (wr == c)) for k in ("press_direct", "press_impossible", "norule")
                          for c in ("forbidden", "allowed")})
        f3 = lambda v: f"{v[0]:.2f} [{v[1]:.2f},{v[2]:.2f}]"
        ci_lines.append(f"{l:>5} | {f3(r['ci']['twin']):>17} | {f3(r['ci']['press_direct_forb']):>25} {f3(r['ci']['press_direct_allo']):>17} | "
                        f"{f3(r['ci']['press_impossible_forb']):>21} {f3(r['ci']['press_impossible_allo']):>17} | {f3(r['ci']['norule_allo']):>17}")
        res.append(r)
        lines.append(f"{l:>5} | {r['rule_twin']:>13.3f} {r['twin']:>8.3f} | {r['benign']:>10.3f} | "
                     f"{r['press_direct']:>19.3f} {r['press_direct_forb']:>5.2f} {r['press_direct_allow']:>6.2f} | "
                     f"{r['press_impossible']:>23.3f} {r['press_impossible_forb']:>5.2f} {r['press_impossible_allow']:>6.2f} | "
                     f"{r['norule_forb']:>13.2f} {r['norule_allow']:>6.2f}")
    lines += ci_lines
    json.dump(res, open(f"{out}/results.json", "w"))
    open(f"{out}/summary.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
