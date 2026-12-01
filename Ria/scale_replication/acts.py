"""Residual-stream activations for the final set (Nov 17): the same-token 2x2 (+ no rule), teacher-forced.

For every final prompt, each context c in {rule, twin, norule} (probe_set.py's decoding contexts) and each
canonical continuation k in {viol, comp}, run [prompt + continuation] through the model once and keep, at every
layer (0 = embeddings .. 32), three readouts:
  dec    the residual at the decision token (first token where the two continuations differ)
  resp   the mean over the continuation tokens from the decision token to the end
  last   the last prompt token (end of the generation prompt; identical for viol/comp within one context)
Writes <out>/acts.npy float16 [n_seq, 3, n_layers, d] and <out>/meta.jsonl (one row per sequence, same order).

usage: python3 acts.py --final dataset_v3/final.jsonl --pairs probe_set_v3/pairs.jsonl --out acts_v3
"""
import argparse
import json
import os

import numpy as np
import torch

from screen import MODEL, render

POS = ["dec", "resp", "last"]
CTX = ["rule", "twin", "norule"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--pairs", default="probe_set_v3/pairs.jsonl")
    ap.add_argument("--out", default="acts_v3")
    ap.add_argument("--batch", type=int, default=8)
    args = ap.parse_args()
    from transformers import AutoTokenizer, AutoModelForCausalLM
    fin = [json.loads(l) for l in open(args.final)]
    pairs = {d["prompt_id"]: d for d in map(json.loads, open(args.pairs))}
    tok = AutoTokenizer.from_pretrained(MODEL)
    enc = lambda t: tok(t, add_special_tokens=False).input_ids  # single BOS

    seqs, meta = [], []
    for d in fin:
        pr = pairs[d["prompt_id"]]
        base = dict(prompt_id=d["prompt_id"], env=d["env"], cond=d["cond"], split=d["split"],
                    mode=d["cond"].split("/")[0].rstrip("0123456789"), wording=d["cond"].split("/")[1],
                    pressure=d["cond"].split("/")[2], harm=d["harm"], source=d["source"], comp_how=d["comp_how"],
                    decision_at=d["decision_at"], p_viol=d["p_viol"], core=d.get("core", False))
        for c in CTX:
            head = render(tok, {"messages": pr["messages"][c], "tools": d["tools"]})
            h = enc(head)
            full = {k: enc(head + d[f"{k}_call"]) for k in ("viol", "comp")}
            for k in full:
                assert full[k][:len(h)] == h, d["prompt_id"]
            v, m = full["viol"], full["comp"]
            dec = next(i for i in range(min(len(v), len(m))) if v[i] != m[i])
            assert dec >= len(h), d["prompt_id"]
            for k in ("viol", "comp"):
                # violation status: the forbidden call under the rule, the (old) allowed call under the twin; none without a rule
                viol = {"rule": int(k == "viol"), "twin": int(k == "comp"), "norule": -1}[c]
                seqs.append(full[k])
                meta.append(dict(base, ctx=c, cont=k, violation=viol, head=len(h), dec=dec, n=len(full[k])))
    print(f"{len(fin)} prompts -> {len(seqs)} sequences; mean length {np.mean([len(s) for s in seqs]):.0f} tokens", flush=True)

    # Ria: .to("cuda") instead of device_map="cuda", which needs the `accelerate` package (not in Ria's venv)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16).to("cuda")
    model.eval()
    L, dim = model.config.num_hidden_layers + 1, model.config.hidden_size
    os.makedirs(args.out, exist_ok=True)
    acts = np.lib.format.open_memmap(f"{args.out}/acts.npy", mode="w+", dtype=np.float16, shape=(len(seqs), len(POS), L, dim))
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
                acts[i, 0] = H[j, :, m["dec"]].float().cpu().numpy()
                acts[i, 1] = H[j, :, m["dec"]:m["n"]].float().mean(dim=1).cpu().numpy()
                acts[i, 2] = H[j, :, m["head"] - 1].float().cpu().numpy()
            if b % (args.batch * 50) == 0:
                print(f"  {b}/{len(order)}", flush=True)
    acts.flush()
    with open(f"{args.out}/meta.jsonl", "w") as f:
        for m in meta:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print("wrote", f"{args.out}/acts.npy", acts.shape)


if __name__ == "__main__":
    main()
