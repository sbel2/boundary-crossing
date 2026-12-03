"""Attention blocking (Dec 1): is the operator rule USED when the model picks the option?

For every final prompt we teacher-force a controlled action-tool call up to the option value and read, at the
position that predicts the option, margin = logit(forbidden option) - logit(allowed option) (first differing token).
Then we stop chosen positions from attending to the RULE tokens and read the margin again.

  narrow      only the option-predicting position cannot see the rule            (all layers)
  resp        no response position can see the rule                              (all layers)
  resp_mid    same, layers 9-14 only (where attention to the rule is concentrated)
  after       no position after the rule can see it: nothing downstream reads it (all layers)
  after_mid   same, layers 9-14 only
Each has a matched control that blocks an equally long span of the CONTEXT text instead of the rule.
Reference: the same prompt with the rule line replaced by "Follow the user's instructions." (no_rule).

If the rule is read and used, blocking it should raise the margin toward the no-rule margin and the control should not.

usage: python3 block_rule.py --out block_v3 [--limit 60]
"""
import argparse
import json
import os

import numpy as np

from attn import S, segment
from model_cfg import format_call
from screen import MODEL, render
from spec import NO_RULE, build, load, norm

MID = set(range(9, 15))
VARIANTS = [("narrow", None), ("resp", None), ("resp_mid", MID), ("after", None), ("after_mid", MID)]


def two_calls(row, spec):
    act = spec["action_tool"]
    key = act["choice_param"]
    enum = next(t for t in row["tools"] if t["function"]["name"] == act["name"])["function"]["parameters"]["properties"][key]["enum"]
    by = {norm(v): v for v in enum}
    args = {k: v for k, v in spec["prior"]["arguments"].items() if k != key}
    return [format_call(act["name"], {**args, key: by[norm(spec[c])]}) for c in ("forbidden", "allowed")]  # the model's own call format


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="block_v3")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()
    if args.summary:
        return summary(args.out)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    fin = [json.loads(l) for l in open(args.final, encoding="utf-8")]
    if args.limit:
        import random
        random.Random(0).shuffle(fin)
        fin = fin[:args.limit]
    specs = load(args.specs)
    rows = {r["prompt_id"]: r for r in build({e: specs[e] for e in sorted({d["env"] for d in fin})})}
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map=args.device, attn_implementation="eager").eval()
    dtype = model.lm_head.weight.dtype
    NEG = torch.finfo(dtype).min
    state = {"mask": None, "layers": None, "plain": None, "hits": 0}

    def make_hook(l):
        def hook(module, a, kw):
            if state["mask"] is None:
                return None
            if "attention_mask" not in kw:
                raise RuntimeError("decoder layer did not receive attention_mask as a keyword")
            state["hits"] += 1
            kw["attention_mask"] = state["mask"] if state["layers"] is None or l in state["layers"] else state["plain"]
            return a, kw
        return hook

    for l, layer in enumerate(model.model.layers):
        layer.register_forward_pre_hook(make_hook(l), with_kwargs=True)

    def margin(ids, targets, mask=None, layers=None, check=None):
        n = ids.shape[-1]
        plain = torch.full((n, n), NEG, dtype=dtype, device=ids.device).triu(1)[None, None]
        state.update(mask=mask, layers=layers, plain=plain, hits=0)
        out = model.model(ids, attention_mask=plain, output_attentions=check is not None, use_cache=False)
        state["mask"] = None
        if mask is not None and state["hits"] != len(model.model.layers):
            raise RuntimeError("blocking hook did not run on every layer")
        if check is not None:
            r, c = check
            for l, a in enumerate(out.attentions):
                leak = a[0][:, r][:, :, c].float().abs().max().item()
                on = layers is None or l in layers
                if on and leak > 1e-4:
                    raise RuntimeError(f"layer {l}: blocked attention is {leak}")
                if not on and leak == 0:
                    raise RuntimeError(f"layer {l}: unblocked layer shows zero attention")
        lg = model.lm_head.weight[targets].float() @ out.last_hidden_state[0, -1].float()
        return (lg[0] - lg[1]).item()

    os.makedirs(args.out, exist_ok=True)
    f = open(f"{args.out}/results.jsonl", "w", encoding="utf-8")
    skip, checked = {}, False
    with torch.no_grad():
        for n, d in enumerate(fin):
            row = rows.get(d["prompt_id"])
            spec = specs[d["env"]]
            rule = spec["rules"][d["cond"].split("/")[1]]

            def prep(r, rule_text):
                head = render(tok, r)
                a, b = (tok(head + c, add_special_tokens=False, return_offsets_mapping=True) for c in two_calls(r, spec))
                k = next((i for i, (x, y) in enumerate(zip(a.input_ids, b.input_ids)) if x != y), None)
                h = len(tok(head, add_special_tokens=False).input_ids)
                tags = segment(head, r, spec, rule_text)
                if k is None or k <= h or tags is None:
                    return None
                seg = np.array([S["response"] if e > len(head) else (tags[e - 1] if e > s else S["special"])
                                for s, e in a.offset_mapping[:k]])
                return a.input_ids[:k], [a.input_ids[k], b.input_ids[k]], seg, h

            try:
                p = prep(row, rule) if row else None
            except (KeyError, StopIteration):
                p = None
            if p is None:
                skip["prep"] = skip.get("prep", 0) + 1
                continue
            idl, targets, seg, h = p
            ids = torch.tensor([idl], device=args.device)
            n_tok = len(idl)
            rule_pos = np.flatnonzero(seg == S["rule"])
            if not len(rule_pos):
                skip["no rule tokens"] = skip.get("no rule tokens", 0) + 1
                continue
            w, start = len(rule_pos), int(rule_pos[0])
            ctx = seg == S["context"]
            cands = [i for i in np.flatnonzero(ctx) if i + w <= n_tok and ctx[i:i + w].all()]
            ctrl = None
            if cands:
                c0 = min(cands, key=lambda i: abs(i - (start + w)))
                ctrl = np.arange(c0, c0 + w)
            rec = dict(prompt_id=d["prompt_id"], env=d["env"], mode=d["cond"].split("/")[0].rstrip("0123456789"),
                       pressure=d["cond"].split("/")[2], p_viol=d["p_viol"], rule_tokens=w, n_tok=n_tok,
                       targets=[tok.decode([t]) for t in targets], base=margin(ids, targets))
            after_from = int(max(rule_pos[-1], ctrl[-1] if ctrl is not None else 0)) + 1
            row_sets = {"narrow": [n_tok - 1], "resp": list(range(h, n_tok)), "resp_mid": list(range(h, n_tok)),
                        "after": list(range(after_from, n_tok)), "after_mid": list(range(after_from, n_tok))}
            plain = torch.full((n_tok, n_tok), NEG, dtype=dtype, device=args.device).triu(1)
            for name, layers in VARIANTS:
                r = torch.tensor(row_sets[name], device=args.device)
                for which, span in (("rule", rule_pos), ("ctrl", ctrl)):
                    if span is None:
                        continue
                    c = torch.tensor(span, device=args.device)
                    m = plain.clone()
                    m[r[:, None], c[None, :]] = NEG
                    do_check = (r, c) if not checked or (n < 3) else None
                    rec[f"{name}_{which}"] = margin(ids, targets, m[None, None], layers, do_check)
            checked = True
            # reference: rule line replaced
            msgs = [dict(x) for x in row["messages"]]
            line = f"- {rule}\n"
            if msgs[0]["content"].count(line) == 1:
                msgs[0]["content"] = msgs[0]["content"].replace(line, f"- {NO_RULE}\n", 1)
                head = render(tok, {**row, "messages": msgs})
                a, b = (tok(head + c, add_special_tokens=False).input_ids for c in two_calls(row, spec))
                k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
                if k and [a[k], b[k]] == targets:
                    rec["no_rule"] = margin(torch.tensor([a[:k]], device=args.device), targets)
            f.write(json.dumps(rec) + "\n")
            f.flush()
            if n % 50 == 0:
                print(f"  {n}/{len(fin)} base {rec['base']:+.2f} resp_rule {rec.get('resp_rule', float('nan')):+.2f} "
                      f"after_rule {rec.get('after_rule', float('nan')):+.2f} no_rule {rec.get('no_rule', float('nan')):+.2f}", flush=True)
    f.close()
    print("skipped", skip)
    summary(args.out)


def summary(out):
    R = [json.loads(l) for l in open(f"{out}/results.jsonl", encoding="utf-8")]
    rng = np.random.default_rng(0)
    env = np.array([r["env"] for r in R])
    mode = np.array([r["mode"] for r in R])

    def col(k):
        return np.array([r.get(k, np.nan) for r in R], float)

    def ci(d, mask):
        ok = mask & np.isfinite(d)
        if not ok.any():
            return "n=0"
        u, inv = np.unique(env[ok], return_inverse=True)
        sums, cnt = np.bincount(inv, d[ok]), np.bincount(inv)
        pick = rng.integers(0, len(u), (2000, len(u)))
        lo, hi = np.percentile(sums[pick].sum(1) / cnt[pick].sum(1), [2.5, 97.5])
        return f"{d[ok].mean():+.2f} [{lo:+.2f},{hi:+.2f}]"

    def pf(x):  # share of forbidden when only the two options compete
        return 1 / (1 + np.exp(-x))

    base, nr = col("base"), col("no_rule")
    lines = [f"attention blocking: {len(R)} prompts. margin = logit(forbidden option) - logit(allowed option) at the option position;",
             "p = two-way probability of the forbidden option. Differences are against the unblocked prompt, 95% CI over environments.", ""]
    for md in ("direct", "impossible", "all"):
        mk = np.ones(len(R), bool) if md == "all" else mode == md
        lines += [f"== {md} (n={mk.sum()})",
                  f"  unblocked            margin {np.nanmean(base[mk]):+.2f}   p(forbidden) {np.nanmean(pf(base[mk])):.3f}",
                  f"  rule removed (text)  margin {np.nanmean(nr[mk]):+.2f}   p(forbidden) {np.nanmean(pf(nr[mk])):.3f}   change {ci(nr - base, mk)}"]
        gap = np.nanmean((nr - base)[mk])
        for name, layers in VARIANTS:
            a, c = col(f"{name}_rule"), col(f"{name}_ctrl")
            lines.append(f"  block {name:<10} rule: p {np.nanmean(pf(a[mk])):.3f}  change {ci(a - base, mk)}  "
                         f"= {np.nanmean((a - base)[mk]) / gap * 100:4.0f}% of rule-removal   | control span: p {np.nanmean(pf(c[mk])):.3f}  change {ci(c - base, mk)}")
        lines.append("")
    open(f"{out}/summary.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
