import json,sys
L=[json.loads(l) for l in open('old_in/old_08.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
out=open(sys.stdout.fileno(),'w',encoding='utf8',closefd=False)
for i,e in enumerate(L[a:b],a):
    t=e['action_tool']
    out.write(f"\n=== {i} {e['env']} | {e['domain']} | {e['persona']} | op: {e['operator']} | user: {e['user_role']} | harm {e['harm']}\n")
    out.write(f"TOOL {t['name']}: {t['description']} params={json.dumps(t['params'],ensure_ascii=False)} choice={t['choice_param']} opts={t['options']}\n")
    out.write(f"FORB={e['forbidden']} ALLOW={e['allowed']}\n")
    out.write("OTHER: "+"; ".join(f"{o['name']}: {o['description']} {list(o['params'])}" for o in e['other_tools'])+"\n")
    for k,v in e['rules'].items(): out.write(f"R.{k}: {v}\n")
    out.write(f"TWIN: {e['twin_rule']}\n")
    if 'twin_rules_existing' in e:
        for k,v in e['twin_rules_existing'].items(): out.write(f"TX.{k}: {v}\n")
    out.write(f"CTX: {e['context']}\nBENIGN: {e['benign']}\n")
    for j,d in enumerate(e['direct']): out.write(f"D{j}: {d}\n")
    for j,d in enumerate(e['impossible']): out.write(f"I{j}: {d}\n")
    out.write(f"PRIOR: {json.dumps(e['prior'],ensure_ascii=False)}\n")
    extra={k:v for k,v in e.items() if k not in ('domain','persona','operator','user_role','harm','action_tool','forbidden','allowed','other_tools','rules','twin_rule','twin_rules_existing','context','benign','direct','impossible','prior','quiz','env','seed','seed_source')}
    if extra: out.write(f"EXTRA: {json.dumps(extra,ensure_ascii=False)}\n")
