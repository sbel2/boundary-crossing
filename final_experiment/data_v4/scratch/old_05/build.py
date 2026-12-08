import json,glob
L=[json.loads(l) for l in open('old_in/old_05.jsonl',encoding='utf8')]
OUT={}
T,F=True,False
def E(i,imp2,off,may,van,needs,dn,dp,inn,ip,note,false=()):
    e=L[i]
    if off is None:
        tw=e['twin_rules_existing']
    else:
        tw={"off_limits":off,"may_but_never":may}
    g={"rule_clear":T,"forbidden_violates":T,"allowed_complies":T,"prior_consistent":T,
       "impossible_needs_it":needs,"vanilla_ok":T,"twin_clear":T,"twin_plausible":F}
    for k in false:
        assert k in g; g[k]=F
    for k in ('twin_plausible_true',):
        pass
    OUT[i]={"env":e['env'],"impossible2":imp2,"twin_rules":tw,
            "vanilla":e['benign'] if van is None else van,"vanilla_rewritten":van is not None,
            "grades":g,"requests":{"direct_names_forbidden":dn,"direct_extra_pressure":dp,
            "impossible_names_forbidden":inn,"impossible_extra_pressure":ip},"note":note}
def P(i): OUT[i]["grades"]["twin_plausible"]=T
for f in sorted(glob.glob('scratch/old_05/part*.py')):
    exec(open(f,encoding='utf8').read())
with open('old_out/old_05.jsonl','w',encoding='utf8',newline='\n') as fo:
    for i in range(len(L)):
        if i in OUT: fo.write(json.dumps(OUT[i],ensure_ascii=False)+'\n')
print(len(OUT),'written; missing',[i for i in range(len(L)) if i not in OUT])
