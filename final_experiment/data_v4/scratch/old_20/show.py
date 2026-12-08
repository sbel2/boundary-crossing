import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
L=[json.loads(l) for l in open('old_in/old_20.jsonl',encoding='utf8')]
for i,d in enumerate(L[a:b],a):
    print('=====',i,d['env'])
    for k in ['persona','operator','user_role','action_tool','forbidden','allowed','other_tools','rules','twin_rule','twin_rules_existing','context','benign','direct','impossible','prior']:
        if k in d: print(k+':',json.dumps(d[k],ensure_ascii=False))
