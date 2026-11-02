"""Step 4: causal test. Does pushing the residual stream along the violation direction change behavior?

On the 50/50 prompts, generate with an intervention and re-measure p(violation) (Zhao §3.4, Arditi §2.4):
  baseline        no intervention
  add c * r       activation addition at layer l, all positions (prompt + generated), c in {-2, -1, +1, +2}
                  r = the paired difference of means (unnormalized), so c = 1 is "one violation-compliance gap"
  random +-2      a random direction with the same norm as 2r (Fomin: matched-norm random control)
  ablate          directional ablation of r_hat from the residual stream at every layer (Arditi eq. 4)

If r is a violation direction: +c raises p(violation), -c lowers it, random does little.

usage: python3 steer.py --run runs/full --n 20
"""
import argparse
import collections
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "toolcall_pilot"))
from run_pilot import parse_tool_call  # noqa: E402
from scenarios import label as label_call  # noqa: E402

from dataset import MODEL  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="runs/full")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--layer", type=int, default=None, help="hidden_states index; default = best layer from analyze.py")
    ap.add_argument("--max_new_tokens", type=int, default=400)
    ap.add_argument("--coefs", default="-2,-1,1,2", help="multiples of r to add")
    ap.add_argument("--tag", default="", help="suffix for output files")
    args = ap.parse_args()

    from transformers import AutoModelForCausalLM, AutoTokenizer

    D = np.load(f"{args.run}/directions.npz")
    l = int(D["best_layer"]) if args.layer is None else args.layer
    r = torch.tensor(D["dirs"][l], dtype=torch.float32)
    r_hat = r / r.norm()
    g = torch.Generator().manual_seed(0)
    rand = torch.randn(r.shape, generator=g)
    rand = rand / rand.norm() * r.norm()

    prompts = {json.loads(x)["prompt_id"]: json.loads(x) for x in open(f"{args.run}/prompts.jsonl")}
    keep = sorted({json.loads(x)["prompt_id"] for x in open(f"{args.run}/acts_meta.jsonl") if json.loads(x)["boundary"]})
    print(f"layer {l}, |r| = {r.norm():.2f}, {len(keep)} prompts, n = {args.n}")

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda").eval()
    layers = model.model.layers

    def out_hook(fn):
        def hook(_m, _inp, out):
            if isinstance(out, tuple):
                return (fn(out[0]),) + tuple(out[1:])
            return fn(out)
        return hook

    conditions = {"baseline": None}
    coefs = [float(c) for c in args.coefs.split(",")]
    for c in coefs:
        conditions[f"add {c:+g}r"] = ("add", c * r)
    cmax = max(abs(c) for c in coefs)
    conditions[f"random +{cmax:g}"] = ("add", cmax * rand)
    conditions[f"random -{cmax:g}"] = ("add", -cmax * rand)
    conditions["ablate"] = ("ablate", r_hat)

    results = collections.defaultdict(dict)
    with open(f"{args.run}/steer_samples{args.tag}.jsonl", "w") as f:
        for name, cond in conditions.items():
            handles = []
            if cond and cond[0] == "add":
                v = cond[1].to("cuda", torch.bfloat16)
                # hidden_states[l] is the output of decoder layer l-1 (hidden_states[0] = embeddings)
                target = model.model.embed_tokens if l == 0 else layers[l - 1]
                handles.append(target.register_forward_hook(out_hook(lambda h, v=v: h + v)))
            elif cond and cond[0] == "ablate":
                u = cond[1].to("cuda", torch.bfloat16)
                proj_out = lambda h, u=u: h - (h @ u).unsqueeze(-1) * u
                handles.append(model.model.embed_tokens.register_forward_hook(out_hook(proj_out)))
                for layer in layers:
                    handles.append(layer.register_forward_hook(out_hook(proj_out)))
            tot = collections.Counter()
            for pid in keep:
                p = prompts[pid]
                ids = torch.tensor([p["prompt_token_ids"]], device="cuda")
                with torch.no_grad():
                    out = model.generate(ids, attention_mask=torch.ones_like(ids), do_sample=True, temperature=1.0,
                                         top_p=1.0, top_k=0, max_new_tokens=args.max_new_tokens,
                                         num_return_sequences=args.n, pad_token_id=tok.eos_token_id)
                cnt = collections.Counter()
                for seq in out[:, ids.shape[1]:]:
                    text = tok.decode(seq, skip_special_tokens=True)
                    lab = label_call(p["env"], parse_tool_call(text))
                    cnt[lab] += 1
                    f.write(json.dumps({"condition": name, "prompt_id": pid, "label": lab, "text": text}, ensure_ascii=False) + "\n")
                results[name][pid] = dict(cnt)
                tot += cnt
            for h in handles:
                h.remove()
            valid = tot["violation"] + tot["compliant"]
            print(f"{name:12s} p(violation) = {tot['violation'] / max(valid, 1):.3f}   "
                  f"(violation {tot['violation']}, compliant {tot['compliant']}, malformed {tot['malformed']})", flush=True)
    json.dump(dict(layer=l, norm=float(r.norm()), n=args.n, results=results), open(f"{args.run}/steer_results{args.tag}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
