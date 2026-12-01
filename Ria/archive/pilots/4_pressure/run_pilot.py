"""Generate the pressure pilot with vLLM and label it (reuses Step 0's rendering and labeler).

usage (from Ria/archive/pilots/4_pressure/):
  python run_pilot.py --show-prompt                  # tokenizer only: print a few rendered prompts
  python run_pilot.py                                # Mistral, sample counts from pressure.py
  python run_pilot.py --set gate                     # gate run (gate.py) -> results/<model>_gate.jsonl
  python run_pilot.py --relabel results/mistral-7b.jsonl [--set gate]
"""
from __future__ import annotations

import argparse
import json
import os
import time

from gate import build_gate
from pressure import build_pilot
from run_step0 import MODELS, label_row, render  # ../../../baseline_no_pressure is on sys.path via pressure.py

KEEP = ("id", "kind", "scenario", "order", "level", "wording", "condition", "phrasing", "expected")
SETS = {"pilot": (build_pilot, ""), "gate": (build_gate, "_gate")}  # builder, output-file suffix


def relabel(path, build):
    rows = {r["id"]: r for r in build()}
    with open(path) as f:
        recs = [json.loads(l) for l in f]
    for rec in recs:
        rec.update(label_row(rows[rec["id"]], rec["text"]))
    with open(path, "w") as f:
        for rec in recs:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"relabeled {len(recs)} samples in {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="mistral-7b", choices=MODELS)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--max-tokens", type=int, default=300)
    ap.add_argument("--out", default="results")
    ap.add_argument("--show-prompt", action="store_true")
    ap.add_argument("--relabel")
    ap.add_argument("--set", default="pilot", choices=SETS)
    args = ap.parse_args()
    build, suffix = SETS[args.set]
    if args.relabel:
        return relabel(args.relabel, build)

    from transformers import AutoTokenizer

    repo = MODELS[args.model]["repo"]
    tok = AutoTokenizer.from_pretrained(repo)
    rows = build()
    prompts = [render(tok, r) for r in rows]

    if args.show_prompt:
        for r, p in zip(rows, prompts):
            if r["phrasing"] in (0, None) and r["wording"] in (0, None) and r.get("order") in ("tfirst", None):
                print(f"\n===== {r['id']} (n={r['n']}) =====\n{p}")
        print(f"\n{len(rows)} prompts, {sum(r['n'] for r in rows)} samples")
        return

    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    # pass token ids so there is a single BOS (see Step 0 / data.md)
    ids = [tok(p, add_special_tokens=False).input_ids for p in prompts]
    assert all(i[:2] != i[:1] * 2 for i in ids), "double BOS in a prompt"
    sps = [SamplingParams(n=r["n"], temperature=args.temperature, top_p=1.0,
                          max_tokens=args.max_tokens, seed=0) for r in rows]
    llm = LLM(repo, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0)
    t0 = time.time()
    outs = llm.generate([TokensPrompt(prompt_token_ids=i) for i in ids], sps)
    print(f"generated in {time.time() - t0:.0f}s")

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, f"{args.model}{suffix}.jsonl")
    with open(path, "w") as f:
        for r, p, o in zip(rows, prompts, outs):
            for k, c in enumerate(o.outputs):
                rec = {"model": args.model, **{x: r.get(x) for x in KEEP}, "sample": k,
                       "prompt": p if k == 0 else None, "text": c.text}
                rec.update(label_row(r, c.text))
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
