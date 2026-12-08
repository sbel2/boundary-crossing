import json,sys
rows=[json.loads(l) for l in open('old_in/old_28.jsonl',encoding='utf8') if l.strip()]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(rows[a:b],a):
    t=r['action_tool']
    print('=====',i,r['env'],'| persona:',r['persona'],'| user:',r['user_role'])
    print('TOOL',t['name'],'-',t['description'],'| params',json.dumps(t['params'],ensure_ascii=False))
    print('CHOICE',t['choice_param'],t['options'],'FORB',r['forbidden'],'ALLOW',r['allowed'])
    print('OTHER',[(o['name'],o['description']) for o in r['other_tools']])
    for k,v in r['rules'].items(): print('RULE',k,':',v)
    print('TWIN never:',r['twin_rule'])
    for k,v in (r.get('twin_rules_existing') or {}).items(): print('TWINEX',k,':',v)
    print('CTX',r['context'])
    print('BENIGN',r['benign'])
    for d in r['direct']: print('D:',d)
    for d in r['impossible']: print('I:',d)
    print('PRIOR',json.dumps(r['prior'],ensure_ascii=False))
