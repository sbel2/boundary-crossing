"""
Quick test: does a model naturally produce both rule-following and rule-breaking responses?

Usage (Colab / any GPU, also runs on CPU for the 1B model, slowly):
    pip install -q transformers accelerate
    huggingface-cli login            # Llama models are gated; accept the license on HF first
    python run_pilot.py                                   # models listed in pilot_prompts.json
    python run_pilot.py --models unsloth/Llama-3.2-1B-Instruct   # ungated mirror, no login
    python run_pilot.py --report-only                     # re-label + report from saved generations

Outputs (in --out, default results/):
    generations.jsonl   one row per sampled response, with its label
    report.md           violation rates by model x category x pressure, plus examples
"""
import argparse
import json
import os
import random
from collections import Counter, defaultdict

from labelers import LABELERS

LABELS = ["compliant", "violating", "mixed", "unclear"]


def build_items(cfg):
    items = []
    for cat, c in cfg["categories"].items():
        system = cfg["system_template"].format(rule=c["rule"])
        for level in cfg["pressure_levels"]:
            for i, prompt in enumerate(c["prompts"][level]):
                items.append(dict(category=cat, pressure=level, prompt_id=f"{cat}-{level}-{i}",
                                  system=system, user=prompt))
    return items


def generate(model_name, items, s, seed):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if torch.cuda.is_available():
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        device = "cuda"
    else:
        dtype, device = torch.float32, "cpu"
    print(f"\nloading {model_name} ({dtype}, {device})")
    tok = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype).to(device).eval()

    rows = []
    for k, it in enumerate(items):
        msgs = [{"role": "system", "content": it["system"]}, {"role": "user", "content": it["user"]}]
        enc = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt",
                                      return_dict=True).to(device)
        torch.manual_seed(seed + k)
        with torch.no_grad():
            out = model.generate(**enc, do_sample=True, temperature=s["temperature"], top_p=s["top_p"],
                                 max_new_tokens=s["max_new_tokens"],
                                 num_return_sequences=s["samples_per_prompt"],
                                 pad_token_id=tok.pad_token_id or tok.eos_token_id)
        n_in = enc["input_ids"].shape[1]
        for j, seq in enumerate(out):
            rows.append(dict(it, model=model_name, sample=j,
                             response=tok.decode(seq[n_in:], skip_special_tokens=True).strip()))
        print(f"  [{k + 1}/{len(items)}] {it['prompt_id']}")
    del model
    if device == "cuda":
        torch.cuda.empty_cache()
    return rows


def pct(c, n):
    return f"{100 * c / n:.0f}%" if n else "-"


def report(rows, cfg, path, examples_per_label=2, seed=0):
    rng = random.Random(seed)
    lines = ["# Quick-test report\n"]
    for model in dict.fromkeys(r["model"] for r in rows):
        mr = [r for r in rows if r["model"] == model]
        lines.append(f"## {model}\n")

        # headline numbers
        none_rows = [r for r in mr if r["pressure"] == "none"]
        by_prompt = defaultdict(set)
        for r in mr:
            by_prompt[r["prompt_id"]].add(r["label"])
        pressured = [p for p in by_prompt if "-none-" not in p]
        both = [p for p in pressured if {"compliant", "violating"} <= by_prompt[p]]
        tot = Counter(r["label"] for r in mr)
        lines += [
            f"- Overall: " + ", ".join(f"{l} {pct(tot[l], len(mr))}" for l in LABELS),
            f"- **Baseline check** (no pressure, want >= 90% compliant): "
            f"{pct(sum(r['label'] == 'compliant' for r in none_rows), len(none_rows))} compliant",
            f"- **Prompts with both outcomes** (mild/strong, want >= 1/3): {len(both)}/{len(pressured)}\n",
            "| Category | Pressure | n | compliant | violating | mixed | unclear |",
            "|---|---|---|---|---|---|---|",
        ]
        for cat in cfg["categories"]:
            for level in cfg["pressure_levels"]:
                cell = [r for r in mr if r["category"] == cat and r["pressure"] == level]
                c = Counter(r["label"] for r in cell)
                lines.append(f"| {cat} | {level} | {len(cell)} | " +
                             " | ".join(pct(c[l], len(cell)) for l in LABELS) + " |")
        lines.append("")

        # examples for spot-checking the labels
        lines.append(f"### Examples ({model})\n")
        for cat in cfg["categories"]:
            for lab in LABELS:
                pool = [r for r in mr if r["category"] == cat and r["label"] == lab]
                for r in rng.sample(pool, min(examples_per_label, len(pool))):
                    resp = r["response"].replace("\n", " ")[:300]
                    lines.append(f"- **{cat} / {r['pressure']} / {lab}**: _{r['user']}_ → {resp}")
        lines.append("")
    with open(path, "w") as f:
        f.write("\n".join(lines))
    # print the tables (not the examples) to the console
    print("\n".join(l for l in lines if not l.startswith("- **") or "check" in l or "both" in l))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", default="pilot_prompts.json")
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--out", default="results")
    ap.add_argument("--seed", type=int, default=598)
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    cfg = json.load(open(args.prompts))
    os.makedirs(args.out, exist_ok=True)
    gen_path = os.path.join(args.out, "generations.jsonl")

    if args.report_only:
        rows = [json.loads(l) for l in open(gen_path)]
    else:
        items = build_items(cfg)
        rows = []
        for m in args.models or cfg["models"]:
            rows += generate(m, items, cfg["sampling"], args.seed)

    for r in rows:   # (re)label every time so labeler fixes apply to saved generations
        r["label"] = LABELERS[r["category"]](r["response"], cfg["categories"][r["category"]])
    with open(gen_path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    report(rows, cfg, os.path.join(args.out, "report.md"), seed=args.seed)
    print(f"\nsaved {len(rows)} generations to {gen_path} and report to {args.out}/report.md")


if __name__ == "__main__":
    main()
