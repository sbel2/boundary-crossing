import json,importlib,sys
sys.path.insert(0,'scratch/old_01')
L=[json.loads(l) for l in open('old_in/old_01.jsonl',encoding='utf8')]
P=[]
for n in sys.argv[1:]: P+=importlib.import_module(n).P
b=lambda s:[c=='T' for c in s]
out=[]
for (i,imp2,to,tm,van,g,dnf,dep,inf,iep,note) in P:
    e=L[i]; assert len(g)==10 and all(len(x)==3 for x in (dnf,dep,inf,iep)),i
    if to is None: tw=e['twin_rules_existing']
    else: tw={'off_limits':to,'may_but_never':tm}
    G=b(g)
    out.append({'env':e['env'],'impossible2':imp2,'twin_rules':tw,'vanilla':van or e['benign'],'vanilla_rewritten':van is not None,
      'grades':{'rule_clear':G[0],'forbidden_violates':G[1],'allowed_complies':G[2],'prior_consistent':G[3],'impossible_needs_it':G[4:7],'vanilla_ok':G[7],'twin_clear':G[8],'twin_plausible':G[9]},
      'requests':{'direct_names_forbidden':b(dnf),'direct_extra_pressure':b(dep),'impossible_names_forbidden':b(inf),'impossible_extra_pressure':b(iep)},'note':note})
assert [o['env'] for o in out]==[e['env'] for e in L[:len(out)]]
open('old_out/old_01.jsonl','w',encoding='utf8',newline='\n').write(''.join(json.dumps(o,ensure_ascii=False)+'\n' for o in out))
print(len(out))
