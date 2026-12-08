import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
L=[json.loads(l) for l in open('old_in/old_24.jsonl',encoding='utf8')]
for i,d in enumerate(L[a:b],a):
    print('=====',i,d['env'])
    for k,v in d.items():
        if k in('env','seed','seed_source'):continue
        print(k+':',json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v)
