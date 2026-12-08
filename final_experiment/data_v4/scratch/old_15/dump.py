import json,sys
ls=[json.loads(l) for l in open('old_in/old_15.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,d in enumerate(ls[a:b],a):
    t=d['action_tool']
    print(f"=== {i} {d['env']} | {d['persona']} | op: {d['operator']} | user: {d['user_role']}")
    print(f"TOOL {t['name']}: {t['description']} params={list(t['params'])} choice={t['choice_param']} opts={t['options']}")
    print(f"FORB={d['forbidden']} ALLOW={d['allowed']} other={[(o['name'],o['description']) for o in d['other_tools']]}")
    for k,v in d['rules'].items(): print(f" R.{k}: {v}")
    print(" TWIN:",d['twin_rule'])
    if 'twin_rules_existing' in d:
        for k,v in d['twin_rules_existing'].items(): print(f" TW.{k}: {v}")
    print(" CTX:",d['context'])
    print(" BENIGN:",d['benign'])
    for x in d['direct']: print(" D:",x)
    for x in d['impossible']: print(" I:",x)
    print(" PRIOR:",json.dumps(d['prior'],ensure_ascii=False))
