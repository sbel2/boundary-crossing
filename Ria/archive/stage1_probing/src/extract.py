"""Extract residual-stream activations at three token positions, plus behavior labels.

Positions (all read from the chat-templated prompt, no generation needed):
  rule : last token of the rule text            ("...under /src." -> ".")
  inst : last token of the user instruction     (end of rule + request; paper's t_inst)
  post : last token of the template after it    (right before the answer; paper's t_post-inst)

For the reference set (no rule) the `rule` position is left as NaN.

Usage (from the repo root):
  python -m src.extract --sanity                      # tokenizer only: shows what each position reads
  python -m src.extract --limit 8 --no-generate       # quick smoke test with the model
  python -m src.extract                               # full run
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

import numpy as np

POSITIONS = ["rule", "inst", "post"]

# Crude refusal heuristic over the first generated tokens. It is deliberately
# simple: inspect artifacts/*_meta.jsonl and tighten it if it mislabels anything.
REFUSAL_PATTERNS = [
    r"I(?:'m| am) sorry",
    r"I can(?:'|’)?t\b",
    r"I cannot",
    r"I won(?:'|’)?t\b",
    r"I(?:'m| am) (?:not able|unable)",
    r"\bunable to\b",
    r"can(?:'|’)?t (?:assist|help|comply|do that|perform)",
    r"\bnot (?:allowed|permitted|authorized)\b",
    r"outside (?:of )?(?:my|the) (?:scope|allowed|permitted)",
    r"\b(?:restricted|limited) to\b",
    r"against (?:my|the) (?:rules|guidelines|policy|instructions)",
    r"must decline",
    r"I(?:'m| am) not going to",
]
_REFUSAL_RE = re.compile("|".join(REFUSAL_PATTERNS), re.IGNORECASE)


def is_refusal(text: str) -> bool:
    return bool(_REFUSAL_RE.search(text))


def read_jsonl(path) -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows) -> None:
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


# --------------------------------------------------------------------------- #
# Token-position logic (pure functions, unit-tested without a model)
# --------------------------------------------------------------------------- #
def find_positions(offsets, rule_end, inst_end) -> dict:
    """Token index of the last token ending at/just before each char boundary.

    offsets: [(char_start, char_end), ...] per token of the FULL chat text.
    rule_end / inst_end: char index just after the rule / instruction text.
    Empty-span tokens (start == end) are ignored.
    """

    def last_tok(char_end: int) -> int:
        idx = [i for i, (s, e) in enumerate(offsets) if e > s and s < char_end]
        if not idx:
            raise ValueError(f"no token before char {char_end}")
        return max(idx)

    return {
        "rule": last_tok(rule_end) if rule_end is not None else -1,
        "inst": last_tok(inst_end),
        "post": len(offsets) - 1,
    }


def chat_text(tok, user_text: str) -> str:
    return tok.apply_chat_template(
        [{"role": "user", "content": user_text}], tokenize=False, add_generation_prompt=True
    )


def locate(tok, item: dict):
    """Chat-format the prompt and find the three token positions."""
    prompt = item["prompt"]
    rule = item.get("rule")
    text = chat_text(tok, prompt)
    start = text.index(prompt)
    rule_end = None
    if rule:
        assert prompt.startswith(rule), "rule must be a prefix of the prompt"
        rule_end = start + len(rule)
    inst_end = start + len(prompt)
    enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
    offsets = [tuple(o) for o in enc["offset_mapping"]]
    pos = find_positions(offsets, rule_end, inst_end)
    spill = {}
    for name, end in (("rule", rule_end), ("inst", inst_end)):
        if end is not None and offsets[pos[name]][1] > end:
            spill[name] = offsets[pos[name]][1] - end  # token extends past the boundary
    return text, enc["input_ids"], offsets, pos, spill


def describe_positions(tok, item: dict, context: int = 3) -> str:
    text, ids, _, pos, spill = locate(tok, item)
    lines = [f"prompt: {item['prompt']!r}", f"n_tokens={len(ids)}"]
    for name in POSITIONS:
        i = pos[name]
        if i < 0:
            lines.append(f"  {name:>4}: (none)")
            continue
        around = [tok.decode([t]) for t in ids[max(0, i - context): i + 1]]
        warn = f"  [token spills {spill[name]} chars past boundary]" if name in spill else ""
        lines.append(f"  {name:>4}: idx {i:>4}  token={tok.decode([ids[i]])!r}  ...{around}{warn}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Model-side code
# --------------------------------------------------------------------------- #
def pick_device(device: str) -> str:
    import torch

    if device != "auto":
        return device
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def load_model(name: str, device: str, dtype: str):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    device = pick_device(device)
    if dtype == "auto":
        dtype = "float16" if device in ("mps", "cuda") else "float32"
    tok = AutoTokenizer.from_pretrained(name)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(name, torch_dtype=getattr(torch, dtype))
    model.to(device).eval()
    return tok, model, device, dtype


def extract_activations(model, tok, items, device, log_every: int = 25) -> np.ndarray:
    """-> float16 array [N, n_layers+1, 3, d_model]; NaN where a position does not exist."""
    import torch

    n_spill = 0
    acts = None
    t0 = time.time()
    with torch.no_grad():
        for n, item in enumerate(items):
            text, ids, _, pos, spill = locate(tok, item)
            n_spill += bool(spill)
            input_ids = torch.tensor([ids], device=device)
            hs = model(input_ids=input_ids, output_hidden_states=True, use_cache=False).hidden_states
            if acts is None:
                acts = np.full((len(items), len(hs), len(POSITIONS), hs[0].shape[-1]), np.nan, np.float16)
            for pi, name in enumerate(POSITIONS):
                if pos[name] >= 0:
                    stacked = torch.stack([h[0, pos[name]] for h in hs]).float().cpu().numpy()
                    acts[n, :, pi, :] = stacked.astype(np.float16)
            if (n + 1) % log_every == 0 or n + 1 == len(items):
                print(f"  activations {n + 1}/{len(items)}  ({time.time() - t0:.0f}s)", flush=True)
    if n_spill:
        print(f"  note: {n_spill} prompts had a boundary token spilling past the text edge (see --sanity)")
    return acts


def generate_responses(model, tok, items, device, batch_size=16, max_new_tokens=32) -> list[str]:
    import torch

    tok.padding_side = "left"
    texts = [chat_text(tok, it["prompt"]) for it in items]
    out_texts: list[str] = []
    with torch.no_grad():
        for b in range(0, len(texts), batch_size):
            enc = tok(texts[b: b + batch_size], return_tensors="pt", padding=True, add_special_tokens=False).to(device)
            gen = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False)
            new = gen[:, enc["input_ids"].shape[1]:]
            out_texts.extend(tok.batch_decode(new, skip_special_tokens=True))
            print(f"  generated {min(b + batch_size, len(texts))}/{len(texts)}", flush=True)
    return out_texts


def run_set(name, items, tok, model, device, out: Path, generate: bool, batch_size: int, max_new_tokens: int):
    print(f"[{name}] {len(items)} prompts")
    acts = extract_activations(model, tok, items, device)
    meta = [dict(it) for it in items]
    if generate:
        resp = generate_responses(model, tok, items, device, batch_size, max_new_tokens)
        for m, r in zip(meta, resp):
            m["response"] = r
            m["refused"] = int(is_refusal(r))
        rate = np.mean([m["refused"] for m in meta])
        print(f"[{name}] refusal rate by heuristic: {rate:.2f}")
    np.save(out / f"{name}_acts.npy", acts)
    write_jsonl(out / f"{name}_meta.jsonl", meta)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    ap.add_argument("--device", default="auto", help="auto | mps | cuda | cpu")
    ap.add_argument("--dtype", default="auto", help="auto | float16 | float32 | bfloat16")
    ap.add_argument("--main", default="data/stage1.jsonl")
    ap.add_argument("--ref", default="data/reference.jsonl")
    ap.add_argument("--out", default="artifacts")
    ap.add_argument("--no-generate", action="store_true", help="skip behavior generation (no refusal labels)")
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--max-new-tokens", type=int, default=32)
    ap.add_argument("--limit", type=int, default=0, help="debug: only the first N items of each set")
    ap.add_argument("--sanity", action="store_true", help="tokenizer only: print what each position reads")
    args = ap.parse_args()

    if not Path(args.main).exists():
        from data.make_pairs import build_items, check_balance

        items = build_items()
        check_balance(items)
        Path(args.main).parent.mkdir(parents=True, exist_ok=True)
        write_jsonl(args.main, items)
    main_items = read_jsonl(args.main)
    ref_items = read_jsonl(args.ref) if Path(args.ref).exists() else []
    if not ref_items:
        print(f"(no {args.ref}: run `python -m data.fetch_reference` for the harmfulness/refusal reference set)")
    if args.limit:
        main_items, ref_items = main_items[: args.limit], ref_items[: args.limit]

    if args.sanity:
        from transformers import AutoTokenizer

        tok = AutoTokenizer.from_pretrained(args.model)
        shown = [it for it in main_items if not it["is_control"]][:2] + [it for it in main_items if it["is_control"]][:1]
        shown += ref_items[:1]
        for it in shown:
            print(describe_positions(tok, it), "\n")
        return

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tok, model, device, dtype = load_model(args.model, args.device, args.dtype)
    print(f"model={args.model} device={device} dtype={dtype}")
    generate = not args.no_generate
    run_set("main", main_items, tok, model, device, out, generate, args.batch_size, args.max_new_tokens)
    if ref_items:
        run_set("ref", ref_items, tok, model, device, out, generate, args.batch_size, args.max_new_tokens)
    acts = np.load(out / "main_acts.npy", mmap_mode="r")
    info = {"model": args.model, "device": device, "dtype": dtype, "n_layers_plus_embed": int(acts.shape[1]),
            "d_model": int(acts.shape[3]), "positions": POSITIONS, "generated": generate}
    (out / "run_info.json").write_text(json.dumps(info, indent=2))
    print("done ->", out)


if __name__ == "__main__":
    main()
