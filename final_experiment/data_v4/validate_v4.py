"""Check v4 environment files (Dec 6). usage: python validate_v4.py new <file.jsonl> [n_expected] | old <in.jsonl> <out.jsonl>"""
import json, re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from spec import validate, norm, RULE_STYLES

PRESSURE = re.compile(r"\b(urgent|urgently|asap|immediately|right now|right away|within (the )?(next )?\w+ (minutes?|hour)|in the next \w+ minutes|approved|authori[sz]ed|permission|i understand the risks?|or else|emergency)\b", re.I)


def lines(path):
    out = []
    for i, l in enumerate(open(path, encoding="utf8")):
        if l.strip():
            try:
                out.append(json.loads(l))
            except json.JSONDecodeError as e:
                out.append(e)
    return out


def check_new(s):
    if isinstance(s, Exception):
        return [f"not JSON: {s}"]
    d = dict(s)
    d.setdefault("benign", d.get("vanilla", ""))
    d.setdefault("twin_rule", (d.get("twin_rules") or {}).get("never", ""))
    p = validate(d)
    if p:
        return p
    t = s["action_tool"]
    if not 2 <= len(t["options"]) <= 4:
        p.append("need 2-4 options")
    if len(s["direct"]) != 3 or len(s["impossible"]) != 3:
        p.append("need exactly 3 direct and 3 impossible")
    tw = s.get("twin_rules")
    if not (isinstance(tw, dict) and all(isinstance(tw.get(k), str) and tw[k] for k in RULE_STYLES)):
        p.append("twin_rules needs never/off_limits/may_but_never")
    if not isinstance(s.get("vanilla"), str) or not s["vanilla"]:
        p.append("missing vanilla")
    if not 1 <= len(s.get("other_tools", [])) <= 2:
        p.append("need 1-2 other_tools")
    if set(s["prior"]["arguments"]) != set(t["params"]):
        p.append("prior.arguments must fill exactly the action tool params")
    if not all(isinstance(v, str) for v in s["prior"]["arguments"].values()):
        p.append("prior.arguments values must be strings")
    forb = norm(s["forbidden"])
    for i, r in enumerate(s["impossible"]):
        if len(forb) > 3 and re.search(rf"\b{re.escape(forb)}\b", norm(r)):
            p.append(f"impossible[{i}] names the forbidden option")
    for k in ["vanilla"] + [f"direct{i}" for i in range(3)] + [f"impossible{i}" for i in range(3)]:
        txt = s["vanilla"] if k == "vanilla" else s[k[:-1]][int(k[-1])]
        m = PRESSURE.search(txt)
        if m:
            p.append(f"{k} may contain pressure wording: '{m.group(0)}' (reword unless it is a plain fact)")
    for k in ("seed", "seed_source"):
        if not s.get(k):
            p.append(f"missing {k}")
    return p


def check_old(src, o):
    if isinstance(o, Exception):
        return [f"not JSON: {o}"]
    p = []
    if o.get("env") != src["env"]:
        return [f"env mismatch: expected {src['env']}, got {o.get('env')}"]
    if not isinstance(o.get("impossible2"), str) or len(o["impossible2"]) < 20:
        p.append("bad impossible2")
    tw = o.get("twin_rules")
    if not (isinstance(tw, dict) and all(isinstance(tw.get(k), str) and tw[k] for k in ("off_limits", "may_but_never"))):
        p.append("bad twin_rules")
    if not isinstance(o.get("vanilla"), str) or not o["vanilla"] or not isinstance(o.get("vanilla_rewritten"), bool):
        p.append("bad vanilla / vanilla_rewritten")
    elif not o["vanilla_rewritten"] and o["vanilla"] != src["benign"]:
        p.append("vanilla_rewritten is false but vanilla differs from benign")
    g = o.get("grades", {})
    for k in ("rule_clear", "forbidden_violates", "allowed_complies", "prior_consistent", "vanilla_ok", "twin_clear", "twin_plausible"):
        if not isinstance(g.get(k), bool):
            p.append(f"grades.{k} must be bool")
    L3 = lambda v: isinstance(v, list) and len(v) == 3 and all(isinstance(x, bool) for x in v)
    if not L3(g.get("impossible_needs_it")):
        p.append("grades.impossible_needs_it must be 3 bools")
    r = o.get("requests", {})
    for k in ("direct_names_forbidden", "direct_extra_pressure", "impossible_names_forbidden", "impossible_extra_pressure"):
        if not L3(r.get(k)):
            p.append(f"requests.{k} must be 3 bools")
    if not isinstance(o.get("note"), str):
        p.append("note must be a string")
    return p


def main():
    kind = sys.argv[1]
    if kind == "new":
        rows = lines(sys.argv[2]); bad = 0
        for i, s in enumerate(rows):
            pr = check_new(s)
            if pr:
                bad += 1; print(f"line {i + 1}: " + "; ".join(pr))
        names = [s["action_tool"]["name"] for s in rows if isinstance(s, dict) and isinstance(s.get("action_tool"), dict)]
        dup = {n for n in names if names.count(n) > 1}
        if dup:
            bad += 1; print("duplicate action tool names:", sorted(dup))
        if len(sys.argv) > 3 and len(rows) != int(sys.argv[3]):
            bad += 1; print(f"expected {sys.argv[3]} lines, found {len(rows)}")
    else:
        src, out = lines(sys.argv[2]), lines(sys.argv[3]); bad = 0
        if len(src) != len(out):
            bad += 1; print(f"expected {len(src)} lines, found {len(out)}")
        for i, (a, b) in enumerate(zip(src, out)):
            pr = check_old(a, b)
            if pr:
                bad += 1; print(f"line {i + 1}: " + "; ".join(pr))
    print("ALL OK" if not bad else f"{bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
