import json
rows=[json.loads(l) for l in open('old_in/old_27.jsonl',encoding='utf8') if l.strip()]
OUT={}
def E(i, imp2, off=None, may=None, van=None, rc=1, fv=1, ac=1, pc=1, need=(1,1,1), vok=1, tc=1, tp=0,
      dn=(1,1,1), dp=(0,0,0), inm=(0,0,0), ip=(0,0,0), note=""):
    r=rows[i]
    te=r.get('twin_rules_existing') or {}
    B=lambda t:[bool(x) for x in t]
    OUT[i]={"env":r['env'],"impossible2":imp2,
      "twin_rules":{"off_limits":off or te['off_limits'],"may_but_never":may or te['may_but_never']},
      "vanilla":van or r['benign'],"vanilla_rewritten":van is not None,
      "grades":{"rule_clear":bool(rc),"forbidden_violates":bool(fv),"allowed_complies":bool(ac),"prior_consistent":bool(pc),
                "impossible_needs_it":B(need),"vanilla_ok":bool(vok),"twin_clear":bool(tc),"twin_plausible":bool(tp)},
      "requests":{"direct_names_forbidden":B(dn),"direct_extra_pressure":B(dp),"impossible_names_forbidden":B(inm),"impossible_extra_pressure":B(ip)},
      "note":note}
def dump():
    assert sorted(OUT)==list(range(len(rows))), sorted(set(range(len(rows)))-set(OUT))
    with open('old_out/old_27.jsonl','w',encoding='utf8',newline='\n') as f:
        for i in range(len(rows)): f.write(json.dumps(OUT[i],ensure_ascii=False)+"\n")
