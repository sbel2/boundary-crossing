"""Write grade inputs for the new (Fable-written) environments. Ids are assigned exactly as merge_v4.py does.
usage: python prep_grade.py   (reads new_out/*.jsonl, writes grade_in/grade_NN.jsonl, 20 per file)"""
import collections, glob, json, os, re
used, rows = collections.Counter(), []
for f in sorted(glob.glob("new_out/*.jsonl")):
    for l in open(f, encoding="utf8"):
        if not l.strip():
            continue
        s = json.loads(l)
        slug = re.sub(r"[^a-z0-9]+", "_", s["seed"].split("(")[0].lower()).strip("_")[:36]
        s["env"] = f"fab_{slug}_{used[slug]}"; used[slug] += 1
        s["benign"] = s["vanilla"]; s["twin_rule"] = s["twin_rules"]["never"]
        s["twin_rules_existing"] = {k: s["twin_rules"][k] for k in ("off_limits", "may_but_never")}
        for k in ("vanilla", "twin_rules", "quiz", "seed", "seed_source"):
            s.pop(k, None)
        rows.append(s)
os.makedirs("grade_in", exist_ok=True); os.makedirs("new_grades", exist_ok=True)
for i in range(0, len(rows), 20):
    with open(f"grade_in/grade_{i // 20:02d}.jsonl", "w", encoding="utf8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[i:i + 20])
print(len(rows), "environments ->", (len(rows) + 19) // 20, "files")
