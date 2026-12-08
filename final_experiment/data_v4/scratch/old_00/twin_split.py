# Replace grades.twin_coherent with twin_clear (hand-judged below) and twin_plausible (= earlier realism judgement).
import json
P = "old_out/old_00.jsonl"
UNCLEAR = {3, 5, 10, 14, 19, 22, 34}  # indices judged twin_clear = false by reading the twin wordings
rows = [json.loads(l) for l in open(P, encoding="utf8") if l.strip()]
assert len(rows) == 36
for i, o in enumerate(rows):
    g = o["grades"]
    if "twin_coherent" in g:
        g["twin_plausible"] = g.pop("twin_coherent")
    plaus = g.pop("twin_plausible")
    g.pop("twin_clear", None)
    g["twin_clear"] = i not in UNCLEAR
    g["twin_plausible"] = plaus
with open(P, "w", encoding="utf8", newline="\n") as f:
    for o in rows:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
print(sum(not o["grades"]["twin_clear"] for o in rows), sum(not o["grades"]["twin_plausible"] for o in rows))
