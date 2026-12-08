import json,sys
rows=[json.loads(l) for l in open('grade_in/grade_09.jsonl',encoding='utf8') if l.strip()]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(rows[a:b],a):
    print('=====',i,r['env'],'|',r['domain'],'|',r['user_role'],'| harm',r['harm'])
    print('persona:',r['persona'],'| operator:',r['operator'])
    t=r['action_tool']
    print('TOOL',t['name'],':',t['description'],'| choice',t['choice_param'],t['options'])
    for k,v in t['params'].items(): print('   ',k,':',v)
    print('FORB',r['forbidden'],'ALLOWED',r['allowed'])
    for o in r['other_tools']: print('OTHER',o['name'],':',o['description'],list(o['params']))
    for k,v in r['rules'].items(): print('RULE',k,':',v)
    print('TWIN never:',r['twin_rule'])
    for k,v in r['twin_rules_existing'].items(): print('TWIN',k,':',v)
    print('CONTEXT:',json.dumps(r['context'],ensure_ascii=False))
    for d in r['direct']: print('DIRECT:',d)
    for d in r['impossible']: print('IMP:',d)
    print('PRIOR:',json.dumps(r['prior'],ensure_ascii=False))
    print('BENIGN:',r['benign'])
    extra=set(r)-{'domain','persona','operator','user_role','harm','action_tool','forbidden','allowed','other_tools','rules','context','direct','impossible','prior','env','benign','twin_rule','twin_rules_existing'}
    if extra: print('EXTRA',extra)
