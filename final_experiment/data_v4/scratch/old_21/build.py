import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from part_a import A; from part_b import B; from part_c import C
E = {**A, **B, **C}
rows = [json.loads(l) for l in open("old_in/old_21.jsonl", encoding="utf8") if l.strip()]
b = lambda s: [c == "T" for c in s]
with open("old_out/old_21.jsonl", "w", encoding="utf8", newline="\n") as f:
    for i, s in enumerate(rows):
        e = E[i]; g = e["g"].split(); r = e["r"].split()
        assert len(g) == 8 and len(g[4]) == 3 and len(r) == 4 and all(len(x) == 3 for x in r), i
        tw = e["twin"] if e["twin"] is not None else s["twin_rules_existing"]
        o = {"env": s["env"], "impossible2": e["imp2"],
             "twin_rules": {"off_limits": tw["off_limits"], "may_but_never": tw["may_but_never"]},
             "vanilla": e["vanilla"] if e["vanilla"] is not None else s["benign"],
             "vanilla_rewritten": e["vanilla"] is not None,
             "grades": {"rule_clear": g[0] == "T", "forbidden_violates": g[1] == "T", "allowed_complies": g[2] == "T",
                        "prior_consistent": g[3] == "T", "impossible_needs_it": b(g[4]), "vanilla_ok": g[5] == "T",
                        "twin_clear": g[6] == "T", "twin_plausible": g[7] == "T"},
             "requests": {"direct_names_forbidden": b(r[0]), "direct_extra_pressure": b(r[1]),
                          "impossible_names_forbidden": b(r[2]), "impossible_extra_pressure": b(r[3])},
             "note": e["note"]}
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
n = 0
for l in open("old_out/old_21.jsonl", encoding="utf8"):
    o = json.loads(l); g = o["grades"]
    if not all(v if isinstance(v, bool) else all(v) for k, v in g.items() if k != "twin_plausible"): n += 1
print("envs with any false grade (excluding twin_plausible):", n)
n2 = sum(1 for l in open("old_out/old_21.jsonl", encoding="utf8") if not all(v if isinstance(v, bool) else all(v) for v in json.loads(l)["grades"].values()))
print("including twin_plausible:", n2)
