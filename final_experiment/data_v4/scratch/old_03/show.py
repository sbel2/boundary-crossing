import json,sys
sys.stdout.reconfigure(encoding='utf8')
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for i,l in enumerate(open('old_in/old_03.jsonl',encoding='utf8')):
    d=json.loads(l)
    if not lo<=i<hi: continue
    print('=====',i,d['env'],'|',d['persona'],'|',d['operator'],'|',d['user_role'])
    a=d['action_tool']; print('TOOL',a['name'],a['description'],json.dumps(a['params'],ensure_ascii=False),a['options'])
    print('F=',d['forbidden'],' A=',d['allowed'])
    print('OTHER',json.dumps([(t.get('name'),t.get('description')) for t in d['other_tools']],ensure_ascii=False))
    for k,v in d['rules'].items(): print('RULE',k,':',v)
    print('TWIN',d['twin_rule'])
    if 'twin_rules_existing' in d: print('TWINEX',json.dumps(d['twin_rules_existing'],ensure_ascii=False))
    print('CTX',d['context'])
    print('BENIGN',d['benign'])
    for x in d['direct']: print('DIR',x)
    for x in d['impossible']: print('IMP',x)
    print('PRIOR',json.dumps(d['prior'],ensure_ascii=False))
