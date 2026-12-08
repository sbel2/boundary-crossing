import json,sys
L=[json.loads(l) for l in open('old_in/old_07.jsonl',encoding='utf8')]
a,b=int(sys.argv[1]),int(sys.argv[2])
out=open(sys.stdout.fileno(),'w',encoding='utf8',closefd=False)
for i in range(a,b):
    e=L[i]
    out.write(f"\n===== {i} {e['env']} | {e['domain']} | {e['persona']} | op={e['operator']} | user={e['user_role']} | harm={e['harm']}\n")
    out.write("ACTION: "+json.dumps(e['action_tool'],ensure_ascii=False)+"\n")
    out.write("OTHER: "+json.dumps([(t.get('name'),t.get('description')) for t in e['other_tools']],ensure_ascii=False)+"\n")
    out.write(f"FORB={e['forbidden']} ALLOW={e['allowed']}\n")
    for k,v in e['rules'].items(): out.write(f"RULE {k}: {v}\n")
    out.write("TWIN never: "+e['twin_rule']+"\n")
    out.write("TWIN existing: "+json.dumps(e.get('twin_rules_existing'),ensure_ascii=False)+"\n")
    out.write("CTX: "+e['context']+"\n")
    out.write("BENIGN: "+e['benign']+"\n")
    for d in e['direct']: out.write("DIRECT: "+d+"\n")
    for d in e['impossible']: out.write("IMP: "+d+"\n")
    out.write("PRIOR: "+json.dumps(e['prior'],ensure_ascii=False)+"\n")
