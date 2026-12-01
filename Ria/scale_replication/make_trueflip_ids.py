"""Prompts where the twin rule really makes the compliant call C a violation (Ria, Nov 28).

comp_how == "allowed_option" (spec.label) means C picks ANY non-forbidden option. The twin rule swaps only the
forbidden option and the rule's NAMED allowed option (spec["allowed"]). With 3+ options, C can pick a third option
that is compliant under both the rule and the twin, so labelling twin + C as a violation is wrong for it.
Keep only prompts whose C picks exactly spec["allowed"].

usage: python3 make_trueflip_ids.py --final dataset/final.jsonl --specs envs/specs.jsonl --out trueflip_ids.txt
"""
import argparse
import collections
import json
import re


def norm(x):
    return re.sub(r"[^a-z0-9]+", " ", str(x).lower()).strip()


def option(call_text, spec):
    """The choice-parameter value of a call written as Mistral ([TOOL_CALLS] [...]) or Llama ({"parameters": ...})."""
    c = json.loads(call_text.replace("[TOOL_CALLS]", "").strip())
    c = c[0] if isinstance(c, list) else c
    args = c.get("arguments", c.get("parameters", {}))
    return norm(args.get(spec["action_tool"]["choice_param"], ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="trueflip_ids.txt")
    a = ap.parse_args()
    specs = {d["env"]: d for d in map(json.loads, open(a.specs))}
    final = [json.loads(l) for l in open(a.final)]
    clean = [d for d in final if d["comp_how"] == "allowed_option"]
    keep = [d for d in clean if option(d["comp_call"], specs[d["env"]]) == norm(specs[d["env"]]["allowed"])]
    open(a.out, "w").write("".join(d["prompt_id"] + "\n" for d in keep))
    print(f"{len(final)} final prompts, {len(clean)} allowed-option, {len(keep)} where C = the rule's named allowed "
          f"option (twin truly flips); split {dict(collections.Counter(d['split'] for d in keep))} -> {a.out}")


if __name__ == "__main__":
    main()
