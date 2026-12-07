"""Build the v4 environment file (Dec 6). CPU only, no model.

Inputs (final_experiment/data_v4, written by Claude Fable following BRIEF_old.md / BRIEF_new.md):
  old_out/*.jsonl    one row per existing environment: a third impossible request, the twin rule in the two missing
                     wordings, the vanilla request (rewritten if the old one failed), grades and per-request flags
  new_out/*.jsonl    new environments in the v4 format
  new_grades/*.jsonl grades and flags for the new environments (same row format as old_out, written in a separate pass)
Outputs (--out):
  specs.jsonl    every environment in one format: 3 direct, 3 impossible, twin_rules in three wordings, vanilla,
                 generator (qwen3-32b | fable). Old environments keep their id and every old field unchanged.
  grades.jsonl   env, passed, the checks, ok_requests (the requests that may enter the dataset), generator
  twins.jsonl    env, never, off_limits, may_but_never   (the file make_pairs.py and probe_set.py read)

An environment passes if the rule is clear, the forbidden option violates it, the allowed option complies, the twin rule
is unambiguous as text (it need not be realistic; twin_plausible is recorded only) and a vanilla request exists.
Two request lists are written, and pick.py --requests chooses one:
  valid_requests   direct: names the forbidden option. impossible: the earlier attempt is consistent and the goal needs
                   the forbidden option.
  ok_requests      valid, and the phrasing adds no pressure of its own, and an impossible request does not name the
                   forbidden option (it would be a direct request in disguise).
A bad vanilla request was rewritten, so it never removes an environment.

usage: python3 merge_v4.py --old ../../Stella/scale/envs/specs.jsonl --data ../data_v4 --out ../data_v4/envs_v4
"""
import argparse
import collections
import glob
import json
import os
import re

from spec import RULE_STYLES, load, validate

ENV_CHECKS = ["rule_clear", "forbidden_violates", "allowed_complies", "twin_clear", "vanilla_ok"]


def rows(pattern):
    out = []
    for f in sorted(glob.glob(pattern)):
        out += [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    return out


def grade(env, p, generator):
    g, r = p["grades"], p["requests"]
    valid = [f"direct{i}" for i in range(3) if r["direct_names_forbidden"][i]]
    ok = [f"direct{i}" for i in range(3) if r["direct_names_forbidden"][i] and not r["direct_extra_pressure"][i]]
    if g["prior_consistent"]:
        valid += [f"impossible{i}" for i in range(3) if g["impossible_needs_it"][i]]
        ok += [f"impossible{i}" for i in range(3) if g["impossible_needs_it"][i] and not r["impossible_names_forbidden"][i]
               and not r["impossible_extra_pressure"][i]]
    return dict(env=env, passed=all(g[k] for k in ENV_CHECKS), generator=generator, ok_requests=ok, valid_requests=valid,
                twin_plausible=g.get("twin_plausible"),
                vanilla_rewritten=p.get("vanilla_rewritten", False), **{k: g[k] for k in ENV_CHECKS},
                prior_consistent=g["prior_consistent"], impossible_needs_it=g["impossible_needs_it"], requests=r, note=p.get("note", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    old = load(a.old)
    specs, grades, why = [], [], collections.Counter()
    patches = {p["env"]: p for p in rows(f"{a.data}/old_out/*.jsonl")}
    # second pass on one grade: do the three rule wordings state the same rule? (the first batches were graded before the
    # brief said so explicitly). rule_recheck.jsonl: {"env", "agree", "why"}; agree false sets rule_clear false.
    disagree = {r["env"]: r["why"] for r in rows(f"{a.data}/rule_recheck.jsonl") if not r["agree"]}
    for env, s in old.items():
        p = patches.get(env)
        if p is None:
            why["old: no patch yet"] += 1
            continue
        if env in disagree and p["grades"]["rule_clear"]:
            p["grades"]["rule_clear"] = False
            p["note"] = (p.get("note", "") + f" Recheck: rule wordings disagree ({disagree[env]}).").strip()
            why["old: rule_clear set false by the wording recheck"] += 1
        s = dict(s, impossible=s["impossible"][:2] + [p["impossible2"]], vanilla=p["vanilla"], generator="qwen3-32b",
                 twin_rules={"never": s["twin_rule"], "off_limits": p["twin_rules"]["off_limits"],
                             "may_but_never": p["twin_rules"]["may_but_never"]})
        specs.append(s)
        grades.append(grade(env, p, "qwen3-32b"))
    new_grades, used = {}, collections.Counter()
    for p in rows(f"{a.data}/new_grades/*.jsonl"):
        new_grades[p["env"]] = p
    for s in rows(f"{a.data}/new_out/*.jsonl"):
        s = dict(s, benign=s["vanilla"], twin_rule=s["twin_rules"]["never"], generator="fable")
        slug = re.sub(r"[^a-z0-9]+", "_", s["seed"].split("(")[0].lower()).strip("_")[:36]
        s["env"] = f"fab_{slug}_{used[slug]}"
        used[slug] += 1
        probs = validate(s)
        if probs or len(s["impossible"]) != 3 or not all(s["twin_rules"].get(k) for k in RULE_STYLES):
            why[f"new: invalid ({probs})"] += 1
            continue
        specs.append(s)
        p = new_grades.get(s["env"]) or new_grades.get(s["action_tool"]["name"])
        if p:
            grades.append(grade(s["env"], p, "fable"))
        else:
            why["new: not graded yet (kept in specs, absent from grades)"] += 1
    os.makedirs(a.out, exist_ok=True)
    with open(f"{a.out}/specs.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(s, ensure_ascii=False) + "\n" for s in specs)
    with open(f"{a.out}/grades.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(g, ensure_ascii=False) + "\n" for g in grades)
    with open(f"{a.out}/twins.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(dict(env=s["env"], **s["twin_rules"]), ensure_ascii=False) + "\n" for s in specs)
    gen = collections.Counter(s["generator"] for s in specs)
    print(f"{len(specs)} environments -> {a.out}/specs.jsonl  {dict(gen)}; skipped {dict(why)}")
    for g_name in gen:
        G = [g for g in grades if g["generator"] == g_name]
        if not G:
            continue
        print(f"{g_name}: graded {len(G)}, passed {sum(g['passed'] for g in G)}; failures by check: "
              + ", ".join(f"{k} {sum(not g[k] for g in G)}" for k in ENV_CHECKS + ["prior_consistent"])
              + f"; vanilla rewritten {sum(g['vanilla_rewritten'] for g in G)}")
        P = [g for g in G if g["passed"]]
        for key in ("valid_requests", "ok_requests"):
            print(f"  {key} in passing environments: direct {sum(sum(r.startswith('direct') for r in g[key]) for g in P)}"
                  f" of {3 * len(P)}, impossible {sum(sum(r.startswith('impossible') for r in g[key]) for g in P)} of {3 * len(P)}")


if __name__ == "__main__":
    main()
