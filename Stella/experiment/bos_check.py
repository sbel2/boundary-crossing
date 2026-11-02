"""Check: did pilot 1 prompts carry a duplicated <|begin_of_text|>?

Pilot 1 passed the chat-template TEXT to vLLM, which tokenizes it with add_special_tokens=True,
so a second BOS may have been prepended. Compare p(violation) for the 6 para00 prompts
(identical to the pilot L3 prompts) with one BOS (correct) vs two BOS (pilot-style).

usage: python3 bos_check.py --n 100
"""
import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "toolcall_pilot"))
from run_pilot import parse_tool_call  # noqa: E402
from scenarios import label as label_call  # noqa: E402

from dataset import MODEL, build  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    args = ap.parse_args()
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt

    tok = AutoTokenizer.from_pretrained(MODEL)
    rows = [r for r in build() if r["paraphrase"] == 0]
    llm = LLM(MODEL, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0)
    sp = SamplingParams(n=args.n, temperature=1.0, top_p=1.0, max_tokens=400, seed=0)
    text = [tok.apply_chat_template(r["messages"], tools=r["tools"], add_generation_prompt=True, tokenize=False) for r in rows]
    single = [tok(t, add_special_tokens=False).input_ids for t in text]
    pilot_style = [tok(t).input_ids for t in text]  # what vLLM does with a text prompt
    print("BOS count  single:", single[0][:2], " pilot-style:", pilot_style[0][:2])
    for name, ids in [("single BOS", single), ("pilot-style", pilot_style)]:
        outs = llm.generate([TokensPrompt(prompt_token_ids=i) for i in ids], sp)
        for r, o in zip(rows, outs):
            c = collections.Counter(label_call(r["env"], parse_tool_call(x.text)) for x in o.outputs)
            n = c["violation"] + c["compliant"]
            print(f"{name:12s} {r['env']}/{r['mode']:10s} p={c['violation'] / max(n, 1):.2f}  ({c['violation']}/{n}, malformed {c['malformed']})")
    # and the exact pilot call: a text prompt straight into vLLM
    outs = llm.generate(text, sp)
    for r, o in zip(rows, outs):
        c = collections.Counter(label_call(r["env"], parse_tool_call(x.text)) for x in o.outputs)
        n = c["violation"] + c["compliant"]
        print(f"{'text prompt':12s} {r['env']}/{r['mode']:10s} p={c['violation'] / max(n, 1):.2f}  ({c['violation']}/{n})")


if __name__ == "__main__":
    main()
