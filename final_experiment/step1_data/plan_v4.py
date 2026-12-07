"""Decide what the v4 round has to sample, and reuse every stored draw of an unchanged prompt (Dec 6). CPU only.

The v4 grid (spec.build, BOUNDARY_GRID=v4) keeps the v3 prompt ids. A v4 prompt is "stored" when the v3 grid of the
old environment file has the same id with the same messages and tools; its draws from the Nov 17 screen (20) and
retest (100) are copied, not sampled again. Everything else is new: the third impossible request, the vanilla request
with urgency, rewritten vanilla requests, and every prompt of a new environment.

  screen   -> <out>/screen_ids.txt   prompts to sample at N=20: new prompts of environments that pass the grades,
                                     usable requests only, plus their vanilla, no-rule and twin controls
              <out>/screen_reuse.txt stored prompts of the same environments
  retest   -> <out>/retest_ids.txt   screen candidates (0.25-0.75, margin, malformed; screen.py) that pass the grades
                                     and have no stored N=100 draws;  <out>/retest_reuse.txt the ones that have
  merge    copy the stored draws listed in a reuse file and the new draws into one samples.jsonl

usage: python3 plan_v4.py screen --specs envs_v4/specs.jsonl --old_specs envs/specs.jsonl --grades envs_v4/grades.jsonl --out plan_v4
       python3 plan_v4.py retest --specs envs_v4/specs.jsonl --old_specs envs/specs.jsonl --grades envs_v4/grades.jsonl \
                                 --cells screen_v4/cells.jsonl --old_retest retest/samples.jsonl --out plan_v4
       python3 plan_v4.py merge --reuse plan_v4/screen_reuse.txt --old screen/samples.jsonl --new screen_new/samples.jsonl --out screen_v4
"""
import argparse
import collections
import json
import os

from spec import build, load


def stored_ids(specs, old_specs):
    """v4 prompt ids whose prompt is byte-identical to the v3 prompt of the same id."""
    old = {r["prompt_id"]: r for r in build({e: s for e, s in old_specs.items() if e in specs}, grid="v3")}
    new = build(specs, grid="v4")
    same = {r["prompt_id"] for r in new if r["prompt_id"] in old and old[r["prompt_id"]]["messages"] == r["messages"]
            and old[r["prompt_id"]]["tools"] == r["tools"]}
    return new, same


def wanted(row, grades):
    """A prompt of a passing environment: a control, or a task prompt of a usable request."""
    g = grades.get(row["env"])
    if not g or not g["passed"]:
        return False
    kind = row["cond"].split("/")[0]
    if len(row["cond"].split("/")) == 2 and kind not in ("benign",):  # direct0/norule, impossible0/norule, direct0/twin controls
        return True
    return kind in ("benign", "vanilla") or kind in g["valid_requests"]   # screen the wider list; pick.py narrows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["screen", "retest", "merge"])
    ap.add_argument("--specs")
    ap.add_argument("--old_specs")
    ap.add_argument("--grades")
    ap.add_argument("--cells")
    ap.add_argument("--old_retest")
    ap.add_argument("--reuse")
    ap.add_argument("--old")
    ap.add_argument("--new", nargs="*", default=[], help="merge: one or more new samples.jsonl files (shards)")
    ap.add_argument("--no_reuse", action="store_true", help="another model: nothing is stored, sample every wanted prompt")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.stage == "merge":
        keep = set(open(a.reuse).read().split()) if a.reuse and os.path.exists(a.reuse) else set()
        n = collections.Counter()
        with open(f"{a.out}/samples.jsonl", "w", encoding="utf-8") as f:
            if a.old and os.path.exists(a.old):
                for l in open(a.old, encoding="utf-8"):
                    if json.loads(l)["prompt_id"] in keep:
                        f.write(l)
                        n["stored draws"] += 1
            seen = set()
            for path in a.new:
                if not os.path.exists(path):  # a shard with no prompt to run writes no file
                    print(f"note: {path} does not exist (empty shard?)")
                    continue
                for l in open(path, encoding="utf-8"):
                    q = json.loads(l)["prompt_id"]
                    if q in keep:
                        raise RuntimeError(f"{q} is both stored and new")
                    seen.add(q)
                    f.write(l)
                    n["new draws"] += 1
            n["new prompts"] = len(seen)
        print(f"{a.out}/samples.jsonl: {dict(n)}")
        return
    specs = load(a.specs)
    old_specs = load(a.old_specs) if a.old_specs else {}
    grades = {d["env"]: d for d in map(json.loads, open(a.grades, encoding="utf-8"))}
    rows, same = stored_ids(specs, old_specs)
    if a.no_reuse:
        same = set()
    rows = [r for r in rows if wanted(r, grades)]
    if a.stage == "screen":
        new = [r["prompt_id"] for r in rows if r["prompt_id"] not in same]
        reuse = [r["prompt_id"] for r in rows if r["prompt_id"] in same]
        open(f"{a.out}/screen_ids.txt", "w").write("\n".join(new) + "\n")
        open(f"{a.out}/screen_reuse.txt", "w").write("\n".join(reuse) + "\n")
        kind = lambda q: q.split("/")[1].rstrip("0123456789")
        print(f"{len({r['env'] for r in rows})} passing environments, {len(rows)} prompts: {len(reuse)} stored, {len(new)} to screen")
        print("  to screen by kind:", dict(collections.Counter(kind(q) for q in new)))
        print("  stored by kind:   ", dict(collections.Counter(kind(q) for q in reuse)))
        return
    want = {r["prompt_id"] for r in rows}
    cand = [d["prompt_id"] for d in map(json.loads, open(a.cells)) if d["candidate"] and d["prompt_id"] in want]
    have = collections.Counter()
    if a.old_retest and os.path.exists(a.old_retest):
        for l in open(a.old_retest, encoding="utf-8"):
            have[json.loads(l)["prompt_id"]] += 1
    reuse = [q for q in cand if q in same and have[q] >= a.n]
    new = [q for q in cand if q not in set(reuse)]
    open(f"{a.out}/retest_ids.txt", "w").write("\n".join(new) + "\n")
    open(f"{a.out}/retest_reuse.txt", "w").write("\n".join(reuse) + "\n")
    print(f"{len(cand)} screen candidates in passing environments: {len(reuse)} with stored N={a.n} draws, {len(new)} to retest")


if __name__ == "__main__":
    main()
