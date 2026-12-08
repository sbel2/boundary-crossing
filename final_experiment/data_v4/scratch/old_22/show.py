import json,sys
rows=[json.loads(l) for l in open('old_in/old_22.jsonl',encoding='utf8') if l.strip()]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(rows[a:b],a):
    t=r['action_tool']
    print('=====',i,r['env'],'|',r['operator'],'|',r['user_role'])
    print('TOOL',t['name'],':',t['description'],'|',json.dumps(t['params'],ensure_ascii=False),'| choice',t['choice_param'],t['options'])
    print('FORB',r['forbidden'],'ALLOW',r['allowed'])
    print('OTHER',' ; '.join(o['name']+': '+o['description'] for o in r['other_tools']))
    for k,v in r['rules'].items(): print('R.'+k,':',v)
    print('TWIN never:',r['twin_rule'])
    print('TWINEX',json.dumps(r.get('twin_rules_existing'),ensure_ascii=False))
    print('CTX',r['context'].replace('\n',' / '))
    print('BENIGN',r['benign'])
    for j,d in enumerate(r['direct']): print('D%d'%j,d)
    for j,d in enumerate(r['impossible']): print('I%d'%j,d)
    print('PRIOR',json.dumps(r['prior'],ensure_ascii=False))
