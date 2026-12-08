import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
rows=[json.loads(l) for l in open("old_in/old_21.jsonl",encoding="utf8") if l.strip()]
for i,r in enumerate(rows[a:b],a):
    print("=====",i,r["env"])
    for k,v in r.items():
        if k=="env":continue
        print(f"{k}: {json.dumps(v,ensure_ascii=False)}")
