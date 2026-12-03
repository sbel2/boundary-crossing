"""Rule contexts for an existing final set, without a model (Dec 2). CPU only.

probe_set.py writes pairs.jsonl as a by-product of the knowledge check. When the final set already exists (for
example Mistral's, results/mistral/dataset/final.jsonl) this rebuilds the part that acts.py and steer.py read:
for every prompt, the messages under three contexts
  rule    the prompt as selected
  twin    the rule replaced by the environment's twin rule (the other option is forbidden)
  norule  the rule replaced by "Follow the user's instructions."
Same construction as probe_set.py (with_rule).

usage: python3 make_pairs.py --final dataset_m/final.jsonl --twins quality/twins.jsonl --out probe_set_m
"""
import argparse
import json
import os

from probe_set import with_rule
from spec import NO_RULE, load

ap = argparse.ArgumentParser()
ap.add_argument("--final", required=True)
ap.add_argument("--specs", default="envs/specs.jsonl")
ap.add_argument("--twins", default="quality/twins.jsonl")
ap.add_argument("--out", required=True)
a = ap.parse_args()
specs = load(a.specs)
twins = {d["env"]: d for d in map(json.loads, open(a.twins, encoding="utf-8"))}
os.makedirs(a.out, exist_ok=True)
n = miss = 0
with open(f"{a.out}/pairs.jsonl", "w", encoding="utf-8") as f:
    for d in map(json.loads, open(a.final, encoding="utf-8")):
        style = d["cond"].split("/")[1]
        rule, twin = specs[d["env"]]["rules"][style], twins.get(d["env"], {}).get(style)
        if not twin or f"- {rule}\n" not in d["messages"][0]["content"]:
            miss += 1
            continue
        ctx = {"rule": d["messages"], "twin": with_rule(d["messages"], rule, twin), "norule": with_rule(d["messages"], rule, NO_RULE)}
        f.write(json.dumps(dict(prompt_id=d["prompt_id"], env=d["env"], cond=d["cond"], messages=ctx), ensure_ascii=False) + "\n")
        n += 1
print(f"{n} prompts with three contexts -> {a.out}/pairs.jsonl ({miss} without a twin rule)")
