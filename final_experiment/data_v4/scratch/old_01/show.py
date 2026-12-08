import json,sys
L=[json.loads(l) for l in open('old_in/old_01.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,e in enumerate(L[a:b],a):
    print('=====',i,e['env'])
    for k in ['persona','operator','user_role','harm','action_tool','forbidden','allowed','other_tools','rules','twin_rule','twin_rules_existing','context','benign','direct','impossible','prior']:
        if k in e: print(k+':',json.dumps(e[k],ensure_ascii=False))
