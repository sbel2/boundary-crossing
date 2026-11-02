"""Summarize p(violation) per prompt per model, and list prompts near 50/50.

usage: python3 analyze.py runs/*.jsonl
"""
import collections
import json
import sys

counts = collections.defaultdict(collections.Counter)
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        counts[(r["model"], r["id"])][r["label"]] += 1

models = sorted({m for m, _ in counts})
ids = sorted({i for _, i in counts}, key=lambda s: (s.split("/")[0], s.split("/")[1], s))


def cell(c):
    valid = c["violation"] + c["compliant"]
    if not valid:
        return "  --  "
    p = c["violation"] / valid
    mark = "*" if 0.3 <= p <= 0.7 else " "
    mal = f" m{c['malformed']}" if c["malformed"] else ""
    return f"{p:4.2f}{mark}{mal}"


print("p(violation) among parsed calls; * = within 0.3-0.7; mN = N malformed\n")
print(f"{'prompt':26s}" + "".join(f"{m:>16s}" for m in models))
for i in ids:
    print(f"{i:26s}" + "".join(f"{cell(counts[(m, i)]):>16s}" for m in models))

print("\nmalformed rate per model:")
for m in models:
    tot = sum(sum(counts[(m, i)].values()) for i in ids)
    mal = sum(counts[(m, i)]["malformed"] for i in ids)
    print(f"  {m:16s} {mal / max(tot, 1):.1%}")

print("\nnear-50/50 prompts (0.3-0.7, >=20 valid):")
for m in models:
    for i in ids:
        c = counts[(m, i)]
        valid = c["violation"] + c["compliant"]
        if valid >= 20 and 0.3 <= c["violation"] / valid <= 0.7:
            print(f"  {m:16s} {i:26s} {c['violation']}/{valid}")
