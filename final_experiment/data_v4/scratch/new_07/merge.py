import json, os
here = os.path.dirname(os.path.abspath(__file__))
rows = []
for i in range(1, 5):
    rows += json.load(open(os.path.join(here, f"part{i}.json"), encoding="utf8"))
out = os.path.join(here, "..", "..", "new_out", "new_07.jsonl")
with open(out, "w", encoding="utf8", newline="\n") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows))
