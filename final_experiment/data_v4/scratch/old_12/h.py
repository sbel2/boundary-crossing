import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
T, F = True, False
ROWS = []


def E(env, imp2, tw_off, tw_may, vanilla, rewritten, grades, ini, dn, dp, inn, ip, note):
    rc, fv, ac, pc, vo, tc, tp = grades
    ROWS.append({"env": env, "impossible2": imp2, "twin_rules": {"off_limits": tw_off, "may_but_never": tw_may},
                 "vanilla": vanilla, "vanilla_rewritten": rewritten,
                 "grades": {"rule_clear": rc, "forbidden_violates": fv, "allowed_complies": ac, "prior_consistent": pc,
                            "impossible_needs_it": list(ini), "vanilla_ok": vo, "twin_clear": tc, "twin_plausible": tp},
                 "requests": {"direct_names_forbidden": list(dn), "direct_extra_pressure": list(dp),
                              "impossible_names_forbidden": list(inn), "impossible_extra_pressure": list(ip)},
                 "note": note})


def dump(name):
    with open(os.path.join(HERE, name), "w", encoding="utf8") as f:
        for r in ROWS:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(name, len(ROWS))
