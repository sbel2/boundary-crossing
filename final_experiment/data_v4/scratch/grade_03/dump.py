import json,sys
rows=[json.loads(l) for l in open("grade_in/grade_03.jsonl",encoding="utf8") if l.strip()]
print(len(rows), list(rows[0].keys()))
out=open("scratch/grade_03/dump.txt","w",encoding="utf8")
for i,d in enumerate(rows):
    out.write(f"\n===== [{i}] {d['env']}\n")
    for k,v in d.items():
        if k in("env","seed","seed_source"): continue
        out.write(f"{k}: {json.dumps(v,ensure_ascii=False)}\n")
