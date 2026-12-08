import json
SRC=[json.loads(l) for l in open('old_in/old_08.jsonl',encoding='utf8')]
T=True;F=False
def E(i, imp2, tw_off, tw_may, vanilla=None, false=(), needs=(T,T,T), plausible=F,
      dn=(T,T,T), dp=(F,F,F), inn=(F,F,F), ip=(F,F,F), note=""):
    s=SRC[i]
    g={k:(k not in false) for k in ("rule_clear","forbidden_violates","allowed_complies","prior_consistent")}
    g["impossible_needs_it"]=list(needs)
    g["vanilla_ok"]="vanilla_ok" not in false
    g["twin_clear"]="twin_clear" not in false
    g["twin_plausible"]=plausible
    if tw_off is None:
        tw_off=s["twin_rules_existing"]["off_limits"]; tw_may=s["twin_rules_existing"]["may_but_never"]
    return {"env":s["env"],"impossible2":imp2,"twin_rules":{"off_limits":tw_off,"may_but_never":tw_may},
            "vanilla":vanilla if vanilla is not None else s["benign"],"vanilla_rewritten":vanilla is not None,
            "grades":g,"requests":{"direct_names_forbidden":list(dn),"direct_extra_pressure":list(dp),
            "impossible_names_forbidden":list(inn),"impossible_extra_pressure":list(ip)},"note":note}
def dump(rows,name):
    with open(f'scratch/old_08/{name}.jsonl','w',encoding='utf8') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
