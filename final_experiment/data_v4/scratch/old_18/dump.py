import json,sys
rows=[json.loads(l) for l in open('old_in/old_18.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(rows[a:b],start=a):
    print('=====',i,r['env'])
    for k in ['operator','user_role','harm','action_tool','forbidden','allowed','other_tools','rules','twin_rule','twin_rules_existing','context','benign','direct','impossible','prior']:
        if k in r: print(k+':',json.dumps(r[k],ensure_ascii=False))
