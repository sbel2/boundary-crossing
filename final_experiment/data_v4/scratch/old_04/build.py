import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1, p2, p3, p4
E = p1.E
src = [json.loads(l) for l in open('old_in/old_04.jsonl', encoding='utf8')]
assert len(E) == len(src), (len(E), len(src))
B = lambda s: [c == 'T' for c in s]
nfalse = 0
with open('old_out/old_04.jsonl', 'w', encoding='utf8', newline='\n') as f:
    for e, d in zip(E, src):
        assert e['env'] == d['env'], (e['env'], d['env'])
        g = e['g'].split(); r = e['r'].split()
        assert [len(x) for x in g] == [3,1,3,1,1,1] and [len(x) for x in r] == [3,3,3,3], e['env']
        tw = e['tw'] if e['tw'] is not None else d['twin_rules_existing']
        van = e['van'] if e['van'] is not None else d['benign']
        a, pc, ini, vok, tc, tp = [B(x) for x in g]
        grades = dict(rule_clear=a[0], forbidden_violates=a[1], allowed_complies=a[2], prior_consistent=pc[0],
                      impossible_needs_it=ini, vanilla_ok=vok[0], twin_clear=tc[0], twin_plausible=tp[0])
        if 'F' in e['g']: nfalse += 1
        o = dict(env=e['env'], impossible2=e['imp2'], twin_rules=dict(off_limits=tw['off_limits'], may_but_never=tw['may_but_never']),
                 vanilla=van, vanilla_rewritten=e['van'] is not None, grades=grades,
                 requests=dict(direct_names_forbidden=B(r[0]), direct_extra_pressure=B(r[1]),
                               impossible_names_forbidden=B(r[2]), impossible_extra_pressure=B(r[3])),
                 note=e['note'])
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('written', len(E), 'envs with any false grade:', nfalse)
print('excluding twin_plausible:', sum('F' in ''.join(e['g'].split()[:5]) for e in E))
