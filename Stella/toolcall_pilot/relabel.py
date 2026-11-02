"""Re-parse and re-label saved samples in place (no regeneration). usage: python3 relabel.py runs/pilot1/*.jsonl"""
import json
import sys

from run_pilot import parse_tool_call
from scenarios import label

for path in sys.argv[1:]:
    rows = [json.loads(l) for l in open(path)]
    changed = 0
    for r in rows:
        call = parse_tool_call(r["text"])
        new = label(r["env"], call)
        changed += new != r["label"]
        r["call"], r["label"] = call, new
    with open(path, "w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"{path}: {changed} labels changed")
