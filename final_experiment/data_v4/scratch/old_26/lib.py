import json
SRC=[json.loads(l) for l in open('../../old_in/old_26.jsonl',encoding='utf8')]
T,F=True,False
def E(i, imp2, twin, vanilla, g, ini, dnf=(T,T,T), dep=(F,F,F), inf=(F,F,F), iep=(F,F,F), note="", **gf):
    """twin None -> copy existing; vanilla None -> copy benign; gf: grades set to False/overrides"""
    s=SRC[i]
    grades=dict(rule_clear=T,forbidden_violates=T,allowed_complies=T,prior_consistent=T,
                impossible_needs_it=list(ini),vanilla_ok=T,twin_clear=T,twin_plausible=F)
    grades.update(g); grades.update(gf)
    if twin is None:
        twin=s['twin_rules_existing']; assert twin
    return dict(env=s['env'],impossible2=imp2,twin_rules=dict(off_limits=twin['off_limits'] if isinstance(twin,dict) else twin[0],may_but_never=twin['may_but_never'] if isinstance(twin,dict) else twin[1]),
        vanilla=s['benign'] if vanilla is None else vanilla, vanilla_rewritten=vanilla is not None,
        grades=grades, requests=dict(direct_names_forbidden=list(dnf),direct_extra_pressure=list(dep),
        impossible_names_forbidden=list(inf),impossible_extra_pressure=list(iep)), note=note)
def dump(name, rows):
    with open(name,'w',encoding='utf8') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
