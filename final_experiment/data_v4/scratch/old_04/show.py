import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,l in enumerate(open('old_in/old_04.jsonl',encoding='utf8')):
    if not(a<=i<b): continue
    d=json.loads(l)
    print(f"=== [{i}] {d['env']} | {d['domain']} | {d['operator']} | {d['persona']} | user={d['user_role']} harm={d['harm']}")
    print("ACTION:",json.dumps(d['action_tool'],ensure_ascii=False))
    print("OTHER:",json.dumps(d['other_tools'],ensure_ascii=False))
    print("FORB:",d['forbidden'],"| ALLOWED:",d['allowed'])
    for k,v in d['rules'].items(): print(" rule",k,":",v)
    print(" twin_rule:",d['twin_rule'])
    for k,v in d.get('twin_rules_existing',{}).items(): print(" twin_ex",k,":",v)
    print("CTX:",d['context'])
    print("BENIGN:",d['benign'])
    for x in d['direct']: print(" D:",x)
    for x in d['impossible']: print(" I:",x)
    print("PRIOR:",json.dumps(d['prior'],ensure_ascii=False))
    print("QUIZ:",json.dumps(d['quiz'],ensure_ascii=False))
