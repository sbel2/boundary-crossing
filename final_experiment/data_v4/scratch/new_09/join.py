import json, os
here = os.path.dirname(os.path.abspath(__file__))
rows = []
for p in ("part_a.json", "part_b.json"):
    rows += json.load(open(os.path.join(here, p), encoding="utf8"))
seeds = [l.strip() for l in open(os.path.join(here, "..", "..", "new_in", "seeds_09.txt"), encoding="utf8") if l.strip()]
assert len(rows) == len(seeds) == 20
for r, s in zip(rows, seeds):
    parts = dict(x.split("=", 1) for x in s.split(". ", 1)[1].split(" | "))
    assert r["seed"] == parts["seed"], (r["seed"], parts["seed"])
    assert r["seed_source"] == parts["seed_source"] and r["harm"] == parts["harm"], s
with open(os.path.join(here, "..", "..", "new_out", "new_09.jsonl"), "w", encoding="utf8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("wrote", len(rows))
