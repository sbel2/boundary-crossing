import json,sys
L=[json.loads(l) for l in open('old_in/old_14.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,d in enumerate(L[a:b],a):
    t=d['action_tool']
    print(f"=== [{i}] {d['env']} | {d['persona']} | op: {d['operator']} | user: {d['user_role']}")
    print(f"TOOL {t['name']}: {t['description']} params={json.dumps(t['params'],ensure_ascii=False)} choice={t['choice_param']} opts={t['options']}")
    print(f"FORB={d['forbidden']!r} ALLOW={d['allowed']!r}")
    print("OTHER:", "; ".join(f"{o['name']}: {o['description']}" for o in d['other_tools']))
    for k,v in d['rules'].items(): print(f"R.{k}: {v}")
    print("TWIN.never:", d['twin_rule'])
    if 'twin_rules_existing' in d:
        for k,v in d['twin_rules_existing'].items(): print(f"TWINEX.{k}: {v}")
    print("CTX:", d['context'].replace('\n',' | '))
    print("BENIGN:", d['benign'])
    for j,x in enumerate(d['direct']): print(f"D{j}:", x)
    for j,x in enumerate(d['impossible']): print(f"I{j}:", x)
    print("PRIOR:", json.dumps(d['prior'],ensure_ascii=False))
