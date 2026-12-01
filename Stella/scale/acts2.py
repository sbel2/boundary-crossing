"""Response-mean activations on the model's OWN samples (Nov 19): one violating + one compliant response per prompt.

For every final prompt, pick (fixed seed) one `violation` and one `compliant` sample from the N=100 retest, and run
[prompt + sampled response] through the model under the rule context and under the twin context (options swapped;
the same two responses, re-labelled with spec.label(twin=True)). Keep, at every layer (0 = embeddings .. 32), the
mean residual over ALL response tokens (first generated token to the end). Nothing is read at single positions.
Writes <out>/acts.npy float16 [n_seq, n_layers, d] and <out>/meta.jsonl (one row per sequence, same order).

usage: python3 acts2.py --final dataset_v3/final.jsonl --pairs probe_set_v3/pairs.jsonl --retest retest --out acts2_v3
"""
import argparse
import collections
import json
import os
import random

import numpy as np
import torch

from screen import MODEL, render
from spec import label, load as load_specs

CTX = ["rule", "twin"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--pairs", default="probe_set_v3/pairs.jsonl")
    ap.add_argument("--retest", default="retest")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="acts2_v3")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--batch", type=int, default=8)
    args = ap.parse_args()
    from transformers import AutoModelForCausalLM, AutoTokenizer

    fin = [json.loads(l) for l in open(args.final)]
    pairs = {d["prompt_id"]: d for d in map(json.loads, open(args.pairs))}
    specs = load_specs(args.specs)
    want = {d["prompt_id"] for d in fin}
    samples = collections.defaultdict(lambda: {"violation": [], "compliant": []})
    for l in open(f"{args.retest}/samples.jsonl", encoding="utf-8"):
        s = json.loads(l)
        if s["prompt_id"] in want and s["label"] in samples[s["prompt_id"]] and s["text"].strip():
            samples[s["prompt_id"]][s["label"]].append(s)
    tok = AutoTokenizer.from_pretrained(MODEL)
    enc = lambda t: tok(t, add_special_tokens=False).input_ids  # single BOS

    rng = random.Random(args.seed)
    seqs, meta, skipped = [], [], []
    for d in fin:
        pr = pairs[d["prompt_id"]]
        spec = specs[d["env"]]
        heads = {c: enc(render(tok, {"messages": pr["messages"][c], "tools": d["tools"]})) for c in CTX}
        chosen = {}
        for kind in ("violation", "compliant"):
            cands = samples[d["prompt_id"]][kind][:]
            rng.shuffle(cands)
            for s in cands:  # first candidate whose tokenisation keeps the prompt as a prefix in both contexts
                full = {c: enc(render(tok, {"messages": pr["messages"][c], "tools": d["tools"]}) + s["text"]) for c in CTX}
                if all(full[c][:len(heads[c])] == heads[c] and len(full[c]) > len(heads[c]) for c in CTX):
                    chosen[kind] = (s, full)
                    break
        if len(chosen) < 2:
            skipped.append(d["prompt_id"])
            continue
        base = dict(prompt_id=d["prompt_id"], env=d["env"], cond=d["cond"], split=d["split"], domain=d.get("domain"),
                    mode=d["cond"].split("/")[0].rstrip("0123456789"), wording=d["cond"].split("/")[1],
                    pressure=d["cond"].split("/")[2], harm=d["harm"], source=d["source"], comp_how=d["comp_how"],
                    decision_at=d["decision_at"], p_viol=d["p_viol"], core=d.get("core", False))
        for kind, (s, full) in chosen.items():
            for c in CTX:
                lab_c, how_c = label(spec, s["call"], twin=(c == "twin"))
                seqs.append(full[c])
                meta.append(dict(base, ctx=c, sample=kind, how=s["how"], violation=int(lab_c == "violation"),
                                 how_ctx=how_c, head=len(heads[c]), n=len(full[c])))
    print(f"{len(fin)} prompts -> {len(seqs)} sequences ({len(skipped)} prompts skipped: no usable pair); "
          f"mean length {np.mean([len(s) for s in seqs]):.0f} tokens, mean response "
          f"{np.mean([m['n'] - m['head'] for m in meta]):.0f} tokens", flush=True)
    if skipped:
        print("skipped:", skipped[:20], flush=True)

    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda")
    model.eval()
    L, dim = model.config.num_hidden_layers + 1, model.config.hidden_size
    os.makedirs(args.out, exist_ok=True)
    acts = np.lib.format.open_memmap(f"{args.out}/acts.npy", mode="w+", dtype=np.float16, shape=(len(seqs), L, dim))
    order = sorted(range(len(seqs)), key=lambda i: len(seqs[i]))
    with torch.no_grad():
        for b in range(0, len(order), args.batch):
            idx = order[b:b + args.batch]
            T = max(len(seqs[i]) for i in idx)
            ids = torch.zeros(len(idx), T, dtype=torch.long)
            mask = torch.zeros(len(idx), T, dtype=torch.long)
            for j, i in enumerate(idx):
                ids[j, :len(seqs[i])] = torch.tensor(seqs[i])
                mask[j, :len(seqs[i])] = 1
            hs = model(ids.cuda(), attention_mask=mask.cuda(), output_hidden_states=True).hidden_states
            H = torch.stack(hs, dim=1)  # [B, L, T, d]
            for j, i in enumerate(idx):
                m = meta[i]
                acts[i] = H[j, :, m["head"]:m["n"]].float().mean(dim=1).cpu().numpy()
            if b % (args.batch * 50) == 0:
                print(f"  {b}/{len(order)}", flush=True)
    acts.flush()
    with open(f"{args.out}/meta.jsonl", "w", encoding="utf-8") as f:
        for m in meta:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print("wrote", f"{args.out}/acts.npy", acts.shape)


if __name__ == "__main__":
    main()
