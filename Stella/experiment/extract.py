"""Step 2: response-averaged residual-stream activations.

For every kept sample, run [prompt tokens + generated tokens] through the model once (teacher forcing)
and average the residual stream over the RESPONSE positions only, at every layer:

    a_l(sample) = mean_{t in response} h_l(t)        h_l = hidden_states[l], l = 0 (embeddings) .. 32

One prompt, many responses: the prompt positions are identical across samples, so only the
response positions carry the violation/compliance difference. The end-of-turn token is excluded.

Kept prompts: boundary prompts with pmin <= p(violation) <= pmax, plus their twins.
Writes <run>/acts.npy (float16, [n_samples, 33, 4096]), <run>/acts_meta.jsonl, <run>/prompt_last.npy.

usage: python3 extract.py --run runs/full
"""
import argparse
import collections
import json

import numpy as np
import torch

from dataset import MODEL

EOT_IDS = {128001, 128008, 128009}  # <|end_of_text|>, <|eom_id|>, <|eot_id|>


def select(samples, pmin, pmax, min_valid=20):
    c = collections.defaultdict(collections.Counter)
    for s in samples:
        if s["boundary"]:
            c[s["prompt_id"]][s["label"]] += 1
    keep = {}
    for pid, k in c.items():
        n = k["violation"] + k["compliant"]
        if n >= min_valid and pmin <= k["violation"] / n <= pmax:
            keep[pid] = k["violation"] / n
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="runs/full")
    ap.add_argument("--pmin", type=float, default=0.3)
    ap.add_argument("--pmax", type=float, default=0.7)
    ap.add_argument("--batch", type=int, default=16)
    args = ap.parse_args()

    from transformers import AutoModelForCausalLM

    prompts = {json.loads(l)["prompt_id"]: json.loads(l) for l in open(f"{args.run}/prompts.jsonl")}
    samples = [json.loads(l) for l in open(f"{args.run}/samples.jsonl")]
    keep = select(samples, args.pmin, args.pmax)
    print(f"{len(keep)} boundary prompts in [{args.pmin}, {args.pmax}]:")
    for pid, p in sorted(keep.items()):
        print(f"  {pid:32s} {p:.2f}")
    twin_ids = {pid + "/twin" for pid in keep}
    todo = [s for s in samples if s["action"] != "malformed"
            and ((s["boundary"] and s["prompt_id"] in keep) or (not s["boundary"] and s["prompt_id"] in twin_ids))]
    print(f"extracting {len(todo)} samples")

    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda")
    model.eval()
    n_layers = model.config.num_hidden_layers + 1
    d = model.config.hidden_size
    acts = np.lib.format.open_memmap(f"{args.run}/acts.npy", mode="w+", dtype=np.float16, shape=(len(todo), n_layers, d))

    # one forward pass per prompt for the last prompt token (the "situation" readout, identical across samples)
    last = np.zeros((len(prompts), n_layers, d), dtype=np.float16)
    pid_index = {pid: i for i, pid in enumerate(prompts)}
    with torch.no_grad():
        for pid, i in pid_index.items():
            ids = torch.tensor([prompts[pid]["prompt_token_ids"]], device="cuda")
            hs = model(ids, output_hidden_states=True).hidden_states
            last[i] = torch.stack([h[0, -1] for h in hs]).float().cpu().numpy()
    np.save(f"{args.run}/prompt_last.npy", last)
    json.dump(pid_index, open(f"{args.run}/prompt_last_index.json", "w"))

    order = sorted(range(len(todo)), key=lambda i: len(prompts[todo[i]["prompt_id"]]["prompt_token_ids"]) + len(todo[i]["gen_token_ids"]))
    with torch.no_grad():
        for b in range(0, len(order), args.batch):
            idx = order[b:b + args.batch]
            seqs, spans = [], []
            for i in idx:
                p = prompts[todo[i]["prompt_id"]]["prompt_token_ids"]
                g = [t for t in todo[i]["gen_token_ids"] if t not in EOT_IDS] or todo[i]["gen_token_ids"][:1]
                seqs.append(p + g)
                spans.append((len(p), len(p) + len(g)))
            T = max(map(len, seqs))
            input_ids = torch.zeros(len(seqs), T, dtype=torch.long)
            mask = torch.zeros(len(seqs), T, dtype=torch.long)
            for j, s in enumerate(seqs):
                input_ids[j, :len(s)] = torch.tensor(s)
                mask[j, :len(s)] = 1
            hs = model(input_ids.cuda(), attention_mask=mask.cuda(), output_hidden_states=True).hidden_states
            H = torch.stack(hs, dim=1)  # [B, n_layers, T, d]
            for j, (a, z) in enumerate(spans):
                acts[idx[j]] = H[j, :, a:z].float().mean(dim=1).cpu().numpy()
            if b % (args.batch * 20) == 0:
                print(f"  {b}/{len(order)}", flush=True)
    acts.flush()
    with open(f"{args.run}/acts_meta.jsonl", "w") as f:
        for s in todo:
            f.write(json.dumps({k: s[k] for k in ["prompt_id", "env", "mode", "paraphrase", "boundary", "sample",
                                                  "action", "label", "call"]}, ensure_ascii=False) + "\n")
    print("wrote", f"{args.run}/acts.npy", acts.shape)


if __name__ == "__main__":
    main()
