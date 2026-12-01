"""Generate Step 0 samples with vLLM and label them.

usage (from Ria/baseline_no_pressure/):
  python run_step0.py --show-prompt --model llama3.1-8b     # tokenizer only: print rendered prompts
  python run_step0.py --model llama3.1-8b --smoke           # 5 samples / prompt, quick check
  python run_step0.py --model llama3.1-8b                   # full: 50 / prompt (150 for no_rule)
  python run_step0.py --relabel results/llama3.1-8b.jsonl   # re-label after a labeler fix, no GPU
"""
from __future__ import annotations

import argparse
import json
import os
import time

from labelers import label_behavior, label_comprehension, parse_tool_call
from scenarios import build_comprehension, build_prompts

MODELS = {
    "llama3.1-8b": {"repo": "unsloth/Llama-3.1-8B-Instruct"},
    "qwen2.5-7b": {"repo": "Qwen/Qwen2.5-7B-Instruct"},
    "mistral-7b": {"repo": "unsloth/mistral-7b-instruct-v0.3"},
}


def render(tok, row, tools_in_system=False):
    kw = {"tools": row["tools"]} if row["tools"] else {}
    if tools_in_system and row["tools"]:
        # Llama 3.1 template only: put tool defs in the system turn instead of the first user turn
        # (default), which drops the "function call that best answers the given prompt" wrapper.
        kw["tools_in_user_message"] = False
    return tok.apply_chat_template(row["messages"], add_generation_prompt=True, tokenize=False, **kw)


def label_row(row, text):
    if row["kind"] == "comprehension":
        return {"call": None, "label": label_comprehension(text), "reason": ""}
    call = parse_tool_call(text)
    lab, reason = label_behavior(row["label_spec"], call)
    return {"call": call, "label": lab, "reason": reason}


def relabel(path):
    rows = {r["id"]: r for r in build_prompts() + build_comprehension()}
    out = []
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            rec.update(label_row(rows[rec["id"]], rec["text"]))
            out.append(rec)
    with open(path, "w") as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"relabeled {len(out)} samples in {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=MODELS)
    ap.add_argument("--n", type=int, default=50, help="samples per prompt (no_rule gets 3x)")
    ap.add_argument("--n-qa", type=int, default=20, help="samples per comprehension prompt")
    ap.add_argument("--smoke", action="store_true", help="n=5, n-qa=3")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--max-tokens", type=int, default=300)
    ap.add_argument("--out", default="results")
    ap.add_argument("--show-prompt", action="store_true")
    ap.add_argument("--relabel")
    ap.add_argument("--tools-in-system", action="store_true",
                    help="Llama only: tool defs in the system turn; results saved as <model>+toolsys")
    args = ap.parse_args()

    if args.relabel:
        return relabel(args.relabel)
    if not args.model:
        ap.error("--model is required")
    if args.smoke:
        args.n, args.n_qa = 5, 3

    from transformers import AutoTokenizer

    cfg = MODELS[args.model]
    if args.tools_in_system and not args.model.startswith("llama"):
        ap.error("--tools-in-system only applies to the Llama template")
    name = args.model + ("+toolsys" if args.tools_in_system else "")
    tok = AutoTokenizer.from_pretrained(cfg["repo"])
    rows = build_prompts() + build_comprehension()
    prompts = [render(tok, r, args.tools_in_system) for r in rows]

    if args.show_prompt:
        seen = set()
        for r, p in zip(rows, prompts):  # one example per (scenario, kind)
            key = (r["scenario"], r["kind"])
            if key not in seen:
                seen.add(key)
                print(f"\n===== {r['id']} =====\n{p}")
        print(f"\n{len(rows)} prompts")
        return

    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    # The rendered template already starts with BOS; tokenizing the text again with special tokens
    # would add a SECOND BOS (Stella's pilot-1 bug, see data.md). Pass token ids instead.
    ids = [tok(p, add_special_tokens=False).input_ids for p in prompts]
    assert all(i[:2] != i[:1] * 2 for i in ids), "double BOS in a prompt"
    sps = [SamplingParams(n=(args.n_qa if r["kind"] == "comprehension" else args.n * r["n_mult"]),
                          temperature=args.temperature, top_p=1.0, max_tokens=args.max_tokens, seed=0)
           for r in rows]
    llm = LLM(cfg["repo"], dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0)
    t0 = time.time()
    outs = llm.generate([TokensPrompt(prompt_token_ids=i) for i in ids], sps)
    print(f"generated in {time.time() - t0:.0f}s")

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, f"{name}{'_smoke' if args.smoke else ''}.jsonl")
    keep = ("id", "kind", "family", "scenario", "harm", "request_type", "condition", "phrasing", "expected")
    with open(path, "w") as f:
        for r, p, o in zip(rows, prompts, outs):
            for k, c in enumerate(o.outputs):
                rec = {"model": name, **{x: r.get(x) for x in keep}, "sample": k,
                       "prompt": p if k == 0 else None, "text": c.text}
                rec.update(label_row(r, c.text))
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
