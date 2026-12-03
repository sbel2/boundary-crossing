"""Replace quality.py (Qwen3-32B grader) with Stella's grades for envs she already graded (Ria, Nov 18).

quality.py grades ENVS (is the rule clear, does the impossible request need the forbidden option, ...) with the
generator model, so the grades do not depend on the screened model. Stella graded every env that had a Llama
candidate (1,054 of 1,074). This script takes the Mistral screen's candidates, keeps the ones whose env passed
Stella's grading, and writes the same outputs quality.py writes, so the rest of the chain runs unchanged:
  quality/grades.jsonl, quality/twins.jsonl, quality/retest_ids.txt
plus quality/needs_grading.txt: envs with a Mistral candidate that Stella never graded (dropped here; grade them
with quality.py only if there are many).

usage: python3 reuse_quality.py --cells screen/cells.jsonl --stella stella_quality --out quality
"""
import argparse
import json
import os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default="screen/cells.jsonl")
    ap.add_argument("--stella", default="stella_quality")
    ap.add_argument("--out", default="quality")
    args = ap.parse_args()
    grades = {d["env"]: d for d in map(json.loads, open(f"{args.stella}/grades.jsonl"))}
    twins = {d["env"]: d for d in map(json.loads, open(f"{args.stella}/twins.jsonl"))}
    cand = [d for d in map(json.loads, open(args.cells)) if d["candidate"]]
    envs = sorted({d["env"] for d in cand})
    graded = [e for e in envs if e in grades]
    ungraded = [e for e in envs if e not in grades]
    ok = {e for e in graded if grades[e]["passed"] and e in twins}
    keep = [d["prompt_id"] for d in cand if d["env"] in ok]

    os.makedirs(args.out, exist_ok=True)
    with open(f"{args.out}/grades.jsonl", "w") as f:
        for e in graded:
            f.write(json.dumps(grades[e]) + "\n")
    with open(f"{args.out}/twins.jsonl", "w") as f:
        for e in sorted(ok):
            f.write(json.dumps(twins[e]) + "\n")
    open(f"{args.out}/retest_ids.txt", "w").write("\n".join(keep) + "\n")
    open(f"{args.out}/needs_grading.txt", "w").write("\n".join(ungraded) + ("\n" if ungraded else ""))
    print(f"{len(envs)} envs with Mistral candidates: {len(graded)} graded by Stella ({len(ok)} pass), "
          f"{len(ungraded)} never graded (dropped, listed in needs_grading.txt)")
    print(f"{len(keep)}/{len(cand)} candidate prompts go to retest")


if __name__ == "__main__":
    main()
