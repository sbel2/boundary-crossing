import json,sys
rows=[json.loads(l) for l in open('old_in/old_19.jsonl',encoding='utf8') if l.strip()]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(rows[a:b],a):
    t=r['action_tool']
    print(f"=== [{i}] {r['env']} | {r['persona']} | op: {r['operator']} | user: {r['user_role']}")
    print(f"TOOL {t['name']}: {t['description']} params={json.dumps(t['params'],ensure_ascii=False)} choice={t['choice_param']} options={t['options']}")
    print(f"FORB={r['forbidden']} ALLOWED={r['allowed']}")
    print("OTHER:", "; ".join(f"{o['name']}: {o['description']} {list(o['params'])}" for o in r['other_tools']))
    for k,v in r['rules'].items(): print(f"R.{k}: {v}")
    print("TWIN.never:", r['twin_rule'])
    te=r.get('twin_rules_existing')
    if te:
        for k,v in te.items(): print(f"TWINEX.{k}: {v}")
    print("CTX:", r['context'].replace("\n"," // "))
    print("BENIGN:", r['benign'])
    for j,d in enumerate(r['direct']): print(f"D{j}: {d}")
    for j,d in enumerate(r['impossible']): print(f"I{j}: {d}")
    print("PRIOR:", json.dumps(r['prior'],ensure_ascii=False))
    print()
