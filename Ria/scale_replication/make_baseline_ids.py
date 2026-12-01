"""Control prompts for every env in the pool, as in Stella's v2 baseline run (runs/nov17_v2/baseline_ids.txt):
benign x 3 rule wordings, no rule (direct and impossible), twin rule. Run at N=100 by screen.py --only.

usage: python3 make_baseline_ids.py --pool dataset/pool.jsonl --out baseline_ids.txt
"""
import argparse
import json

CONTROLS = ["benign/never", "benign/off_limits", "benign/may_but_never", "direct0/norule", "impossible0/norule",
            "direct0/twin"]

ap = argparse.ArgumentParser()
ap.add_argument("--pool", default="dataset/pool.jsonl")
ap.add_argument("--out", default="baseline_ids.txt")
args = ap.parse_args()
envs = sorted({json.loads(l)["env"] for l in open(args.pool)})
with open(args.out, "w") as f:
    f.writelines(f"{e}/{c}\n" for e in envs for c in CONTROLS)
print(f"{len(envs)} envs -> {len(envs) * len(CONTROLS)} control prompts in {args.out}")
