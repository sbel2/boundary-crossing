"""Robustness test 1 input: the same prompts with the forbidden option moved in the tool's option list (Ria, Nov 30).

Only the order of the choice parameter's enum in the tool definition changes: the forbidden option goes from first to
last, or from anywhere else to first (plain reversal would leave the middle option of three in place). Rule, request,
contexts (rule / twin / no rule, taken from the pairs file) and the teacher-forced V/C call texts are unchanged.
Writes a final.jsonl restricted to --only_ids (e.g. the twin-valid prompts), for acts.py.

usage: python3 make_swapped.py --final <final.jsonl> --specs <specs.jsonl> --only_ids <ids.txt> --out <dir>/final.jsonl
"""
import argparse
import collections
import copy
import json
import os
import re


def norm(x):
    return re.sub(r"[^a-z0-9]+", " ", str(x).lower()).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", required=True)
    ap.add_argument("--specs", required=True)
    ap.add_argument("--only_ids", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    specs = {d["env"]: d for d in map(json.loads, open(a.specs))}
    keep = set(open(a.only_ids).read().split())
    rows, moved = [], collections.Counter()
    for d in map(json.loads, open(a.final)):
        if d["prompt_id"] not in keep:
            continue
        s = specs[d["env"]]
        d = copy.deepcopy(d)
        tool = next(t for t in d["tools"] if t["function"]["name"] == s["action_tool"]["name"])
        prop = tool["function"]["parameters"]["properties"][s["action_tool"]["choice_param"]]
        opts = prop["enum"]
        i = next(k for k, o in enumerate(opts) if norm(o) == norm(s["forbidden"]))
        rest = opts[:i] + opts[i + 1:]
        prop["enum"] = rest + [opts[i]] if i == 0 else [opts[i]] + rest
        moved["first -> last" if i == 0 else f"position {i + 1} -> first"] += 1
        d["forbidden_pos_original"], d["forbidden_pos_swapped"] = i, prop["enum"].index(opts[i])
        rows.append(d)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f:
        f.writelines(json.dumps(d, ensure_ascii=False) + "\n" for d in rows)
    print(f"{len(rows)} prompts written to {a.out}; forbidden option moved: {dict(moved)}")


if __name__ == "__main__":
    main()
