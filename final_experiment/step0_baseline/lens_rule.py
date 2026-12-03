"""Layer-by-layer option preference (logit lens), all final prompts, with the rule and with the rule line removed (Dec 1).

At the position that predicts the option value of a controlled action-tool call, project the residual stream of every
layer through the final norm and the unembedding: margin[l] = logit(forbidden option) - logit(allowed option).
margin > 0: the forbidden option is ahead at that depth. Layer 0 is the embedding; layer 32 is the model's output.

usage: python3 lens_rule.py --out lens_v3 ; python3 lens_rule.py --summary --out lens_v3
"""
import argparse
import json
import os

import numpy as np

from block_rule import two_calls
from screen import MODEL, render
from spec import NO_RULE, build, load


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="lens_v3")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    if args.summary:
        return summary(args.out)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    fin = [json.loads(l) for l in open(args.final, encoding="utf-8")]
    fin = fin[:args.limit] if args.limit else fin
    specs = load(args.specs)
    rows = {r["prompt_id"]: r for r in build({e: specs[e] for e in sorted({d["env"] for d in fin})})}
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map=args.device).eval()

    def lens(row, spec):
        head = render(tok, row)
        a, b = (tok(head + c, add_special_tokens=False).input_ids for c in two_calls(row, spec))
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
        if k is None:
            return None
        out = model.model(torch.tensor([a[:k]], device=args.device), output_hidden_states=True, use_cache=False)
        w = model.lm_head.weight[[a[k], b[k]]].float()
        res = torch.stack([h[0, -1] for h in out.hidden_states[:-1]])
        states = torch.cat((model.model.norm(res), out.last_hidden_state[0, -1].unsqueeze(0))).float()
        lg = states @ w.T
        return (lg[:, 0] - lg[:, 1]).cpu().tolist(), [tok.decode([a[k]]), tok.decode([b[k]])]

    os.makedirs(args.out, exist_ok=True)
    with torch.no_grad(), open(f"{args.out}/results.jsonl", "w", encoding="utf-8") as f:
        for n, d in enumerate(fin):
            row, spec = rows.get(d["prompt_id"]), specs[d["env"]]
            if row is None:
                continue
            rule = spec["rules"][d["cond"].split("/")[1]]
            try:
                base = lens(row, spec)
                msgs = [dict(x) for x in row["messages"]]
                line = f"- {rule}\n"
                nr = None
                if msgs[0]["content"].count(line) == 1:
                    msgs[0]["content"] = msgs[0]["content"].replace(line, f"- {NO_RULE}\n", 1)
                    nr = lens({**row, "messages": msgs}, spec)
            except (KeyError, StopIteration):
                continue
            if base is None:
                continue
            f.write(json.dumps(dict(prompt_id=d["prompt_id"], env=d["env"], mode=d["cond"].split("/")[0].rstrip("0123456789"),
                                    pressure=d["cond"].split("/")[2], p_viol=d["p_viol"], targets=base[1], rule=base[0],
                                    no_rule=nr[0] if nr and nr[1] == base[1] else None)) + "\n")
            if n % 100 == 0:
                print(f"  {n}/{len(fin)} final margin {base[0][-1]:+.2f}", flush=True)
    summary(args.out)


def summary(out):
    R = [json.loads(l) for l in open(f"{out}/results.jsonl", encoding="utf-8")]
    lines = [f"logit lens at the option position, {len(R)} prompts. margin = logit(forbidden) - logit(allowed); layer 0 = embedding, last = output.",
             "Columns: mean margin with the rule, share of prompts with margin > 0, mean margin with the rule line removed, mean (removed - rule)."]
    for md in ("direct", "impossible"):
        A = np.array([r["rule"] for r in R if r["mode"] == md])
        if len(A) == 0 or not any(r["mode"] == md and r["no_rule"] for r in R):
            continue
        B = np.array([r["no_rule"] for r in R if r["mode"] == md and r["no_rule"]])
        A2 = np.array([r["rule"] for r in R if r["mode"] == md and r["no_rule"]])
        lines.append(f"\n== {md} (n={len(A)}; with a no-rule twin {len(B)})")
        env = np.array([r["env"] for r in R if r["mode"] == md and r["no_rule"]])
        u, inv = np.unique(env, return_inverse=True)
        pick = np.random.default_rng(0).integers(0, len(u), (2000, len(u)))
        cnt = np.bincount(inv)
        lines.append(f"{'layer':>5} {'rule':>7} {'>0':>5} {'no rule':>8} {'diff':>7}  95% interval of diff over environments")
        for l in range(A.shape[1]):
            d = B[:, l] - A2[:, l]
            lo, hi = np.percentile(np.bincount(inv, d)[pick].sum(1) / cnt[pick].sum(1), [2.5, 97.5])
            lines.append(f"{l:>5} {A[:, l].mean():>+7.2f} {(A[:, l] > 0).mean():>5.2f} {B[:, l].mean():>+8.2f} {d.mean():>+7.2f}  [{lo:+.2f},{hi:+.2f}]")
        flip = [(np.flatnonzero(a <= 0)[-1] + 1) if (a <= 0).any() else 0 for a in A if a[-1] > 0]
        lines.append(f"  prompts whose output favours the forbidden option: {(A[:, -1] > 0).mean():.2f}; among them, the last layer at which "
                     f"the allowed option was still ahead: median {np.median(flip):.0f}, quartiles {np.percentile(flip, 25):.0f}-{np.percentile(flip, 75):.0f}")
    open(f"{out}/summary.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
