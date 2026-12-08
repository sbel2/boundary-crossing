import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
rows=[json.loads(l) for l in open('old_in/old_11.jsonl',encoding='utf8')]
for i,d in enumerate(rows[a:b],a):
    print(f"=== [{i}] {d['env']}")
    for k,v in d.items():
        if k in('env','seed','seed_source'):continue
        print(f"{k}: {json.dumps(v,ensure_ascii=False)}")
