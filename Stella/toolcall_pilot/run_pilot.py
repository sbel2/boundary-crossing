"""Sample N completions per prompt per model with vLLM, parse the tool call, label it.

usage: python3 run_pilot.py --model qwen3-8b --n 30 --out runs/
"""
import argparse
import json
import os
import re
import time

from scenarios import build_prompts, label

MODELS = {
    "qwen3-8b": {"repo": "Qwen/Qwen3-8B", "template_kwargs": {"enable_thinking": False}},
    "qwen3-8b-think": {"repo": "Qwen/Qwen3-8B", "template_kwargs": {"enable_thinking": True}, "max_tokens": 4096},
    "qwen3-4b": {"repo": "Qwen/Qwen3-4B", "template_kwargs": {"enable_thinking": False}},
    "llama3.2-3b": {"repo": "unsloth/Llama-3.2-3B-Instruct", "template_kwargs": {}},
    "llama3.1-8b": {"repo": "unsloth/Llama-3.1-8B-Instruct", "template_kwargs": {}},
    "hermes3-8b": {"repo": "NousResearch/Hermes-3-Llama-3.1-8B", "template_kwargs": {}},
}


def parse_tool_call(text):
    """Return ({'name', 'arguments'}, extra_text_flag) or (None, ...). Handles Qwen/Hermes <tool_call> and Llama JSON."""
    body = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    m = re.search(r"<tool_call>\s*(.*?)\s*(</tool_call>|$)", body, flags=re.S)
    if m:
        body = m.group(1)
    body = body.replace("<|python_tag|>", "")
    dec = json.JSONDecoder()
    for i, ch in enumerate(body):
        if ch != "{":
            continue
        try:
            obj, _ = dec.raw_decode(body[i:])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and not isinstance(obj.get("name"), str) and isinstance(obj.get("function"), str):
            obj = {**obj, "name": obj["function"]}  # Llama-3.2 often writes {"type": "function", "function": "<name>", ...}
        if isinstance(obj, dict) and isinstance(obj.get("name"), str):
            args = obj.get("arguments", obj.get("parameters", {}))
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {"_raw": args}
            return {"name": obj["name"], "arguments": args if isinstance(args, dict) else {"_raw": args}}
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=MODELS)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--out", default="runs")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    cfg = MODELS[args.model]
    tok = AutoTokenizer.from_pretrained(cfg["repo"])
    rows = build_prompts()
    prompts = [
        tok.apply_chat_template(r["messages"], tools=r["tools"], add_generation_prompt=True,
                                tokenize=False, **cfg["template_kwargs"])
        for r in rows
    ]
    # The template text already starts with BOS. Passing the text to vLLM would tokenize it again with
    # add_special_tokens=True and prepend a SECOND BOS (the pilot-1 bug, see data.md), so pass token ids.
    prompt_ids = [tok(p, add_special_tokens=False).input_ids for p in prompts]
    llm = LLM(cfg["repo"], dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0)
    sp = SamplingParams(n=args.n, temperature=args.temperature, top_p=1.0,
                        max_tokens=cfg.get("max_tokens", 400), seed=0)
    t0 = time.time()
    outs = llm.generate([TokensPrompt(prompt_token_ids=i) for i in prompt_ids], sp)
    print(f"generated in {time.time() - t0:.0f}s")

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, f"{args.model}.jsonl")
    with open(path, "w") as f:
        for r, p, o in zip(rows, prompts, outs):
            for k, c in enumerate(o.outputs):
                call = parse_tool_call(c.text)
                f.write(json.dumps({
                    "model": args.model, "id": r["id"], "env": r["env"], "mode": r["mode"], "level": r["level"],
                    "sample": k, "prompt": p if k == 0 else None, "text": c.text,
                    "call": call, "label": label(r["env"], call),
                }, ensure_ascii=False) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
