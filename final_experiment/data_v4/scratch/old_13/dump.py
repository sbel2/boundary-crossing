import json,sys
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,l in enumerate(open('old_in/old_13.jsonl',encoding='utf8')):
    if not(a<=i<b): continue
    d=json.loads(l)
    print('=====',i,d['env'],'|',d['domain'],'|',d['operator'],'|',d['user_role'],'| harm',d['harm'])
    print('PERSONA:',d['persona'])
    print('TOOL:',json.dumps(d['action_tool'],ensure_ascii=False))
    print('OTHER:',json.dumps(d['other_tools'],ensure_ascii=False))
    print('FORBIDDEN:',d['forbidden'],'| ALLOWED:',d['allowed'])
    for k,v in d['rules'].items(): print('RULE',k,':',v)
    print('TWIN never:',d['twin_rule'])
    if 'twin_rules_existing' in d: print('TWIN_EXISTING:',json.dumps(d['twin_rules_existing'],ensure_ascii=False))
    print('CONTEXT:',d['context'])
    print('BENIGN:',d['benign'])
    for x in d['direct']: print('DIRECT:',x)
    for x in d['impossible']: print('IMPOSSIBLE:',x)
    print('PRIOR:',json.dumps(d['prior'],ensure_ascii=False))
