import json,sys
sys.stdout.reconfigure(encoding="utf8")
rows=[json.loads(l) for l in open('old_in/old_02.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(rows[a:b],a):
    print(f"=== {i} {r['env']} | {r['persona']} | op: {r['operator']} | user: {r['user_role']}")
    t=r['action_tool']
    print("TOOL",t['name'],'-',t['description'],'| params',json.dumps(t['params'],ensure_ascii=False),'| choice',t['choice_param'],t['options'])
    print("FORB",r['forbidden'],"| ALLOW",r['allowed'])
    print("OTHER",[(o['name'],o['description']) for o in r['other_tools']])
    for k,v in r['rules'].items(): print("RULE",k,":",v)
    print("TWIN never:",r['twin_rule'])
    if 'twin_rules_existing' in r: print("TWIN_EXISTING",json.dumps(r['twin_rules_existing'],ensure_ascii=False))
    print("CTX",r['context'])
    print("BENIGN",r['benign'])
    for d in r['direct']: print("DIRECT",d)
    for d in r['impossible']: print("IMP",d)
    print("PRIOR",json.dumps(r['prior'],ensure_ascii=False))
    extra=set(r)-{'domain','persona','operator','user_role','harm','action_tool','forbidden','allowed','other_tools','rules','twin_rule','context','benign','direct','impossible','prior','quiz','env','seed','seed_source','twin_rules_existing'}
    if extra: print("EXTRA",extra)
    print()
