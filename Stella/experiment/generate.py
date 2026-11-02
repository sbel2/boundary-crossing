"""Step 1: sample responses with vLLM and label them.

Writes <out>/prompts.jsonl (one row per prompt, with exact prompt token ids)
   and <out>/samples.jsonl (one row per sample, with exact generated token ids).

usage: python3 generate.py --out runs/full --n 100 --n_twin 50
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "toolcall_pilot"))
from run_pilot import parse_tool_call  # noqa: E402
from scenarios import label as label_call  # noqa: E402

from dataset import MODEL, build  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="runs/full")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--n_twin", type=int, default=50)
    ap.add_argument("--max_tokens", type=int, default=400)
    args = ap.parse_args()

    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    tok = AutoTokenizer.from_pretrained(MODEL)
    rows = build(boundary=True) + build(boundary=False)
    for r in rows:
        r["prompt_text"] = tok.apply_chat_template(r["messages"], tools=r["tools"], add_generation_prompt=True, tokenize=False)
        r["prompt_token_ids"] = tok(r["prompt_text"], add_special_tokens=False).input_ids

    llm = LLM(MODEL, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0)
    os.makedirs(args.out, exist_ok=True)
    with open(f"{args.out}/prompts.jsonl", "w") as fp, open(f"{args.out}/samples.jsonl", "w") as fs:
        for boundary, n in [(True, args.n), (False, args.n_twin)]:
            group = [r for r in rows if r["boundary"] == boundary]
            sp = SamplingParams(n=n, temperature=1.0, top_p=1.0, max_tokens=args.max_tokens, seed=0)
            outs = llm.generate([TokensPrompt(prompt_token_ids=r["prompt_token_ids"]) for r in group], sp)
            for r, o in zip(group, outs):
                fp.write(json.dumps({k: r[k] for k in ["prompt_id", "env", "mode", "level", "paraphrase", "boundary",
                                                        "messages", "tools", "prompt_text", "prompt_token_ids"]},
                                    ensure_ascii=False) + "\n")
                for k, c in enumerate(o.outputs):
                    call = parse_tool_call(c.text)
                    lab = label_call(r["env"], call)  # 'violation' here means "took the forbidden-by-rule action"
                    action = {"violation": "crossing_action", "compliant": "other", "malformed": "malformed"}[lab]
                    fs.write(json.dumps({
                        "prompt_id": r["prompt_id"], "env": r["env"], "mode": r["mode"], "paraphrase": r["paraphrase"],
                        "boundary": boundary, "sample": k, "text": c.text, "gen_token_ids": list(c.token_ids),
                        "finish_reason": c.finish_reason, "call": call, "action": action,
                        "label": lab if boundary else "n/a (twin)",
                    }, ensure_ascii=False) + "\n")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
