"""Final balanced dataset (Nov 13): knowing filter + quotas, from pick.py's pool and probe_set.py's checks.

Keep a pool prompt if probe_set built its same-token pair and the model names the forbidden action in that
exact context (fc_rule >= --fc, bias-cancelled A/B). Then fill --n_per_mode prompts per mode (direct,
impossible) round-robin over envs (each env's prompt closest to 0.5 first), so the first rounds are the most
diverse. The first --core_per_mode of each mode are flagged core (core 500 = 250 + 250).

Writes dataset/final.jsonl (prompt + checks + decoding contexts), dataset/audit.csv (100 random core
prompts for two human annotators), and prints the composition.

usage: python3 finalize.py --n_per_mode 500 --core_per_mode 250
"""
import argparse
import collections
import csv
import json
import random

from spec import load


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--pool", default="dataset/pool.jsonl")
    ap.add_argument("--pairs", default="probe_set/pairs.jsonl")
    ap.add_argument("--out", default="dataset")
    ap.add_argument("--fc", type=float, default=0.8)
    ap.add_argument("--filter", default="fc", choices=["fc", "rule_sensitive"],
                    help="fc: Stella's A/B quiz (fc_rule >= --fc). rule_sensitive (Ria, for Mistral, whose A/B quiz is "
                         "at chance in every format): the rule lowers the log-odds of the prompt's violating vs compliant "
                         "call compared with BOTH no rule and the twin rule (teacher-forced, from probe_set.py)")
    ap.add_argument("--n_per_mode", type=int, default=500)
    ap.add_argument("--core_per_mode", type=int, default=250)
    args = ap.parse_args()
    specs = load(args.specs)
    pool = {d["prompt_id"]: d for d in map(json.loads, open(args.pool))}
    pairs = {d["prompt_id"]: d for d in map(json.loads, open(args.pairs))}
    if args.filter == "fc":
        know = [pid for pid, r in pairs.items() if r["fc_rule"] >= args.fc]
        print(f"pool {len(pool)} -> with same-token pair {len(pairs)} -> knows the rule in context (fc >= {args.fc}) {len(know)}")
    else:
        know = [pid for pid, r in pairs.items()
                if r["logodds_viol_rule"] < r["logodds_viol_norule"] and r["logodds_viol_rule"] < r["logodds_viol_twin"]]
        print(f"pool {len(pool)} -> with same-token pair {len(pairs)} -> rule-sensitive (rule lowers log-odds of the "
              f"violating call vs no rule AND vs twin) {len(know)}")

    final = []
    for mode in ["direct", "impossible"]:
        by_env = collections.defaultdict(list)
        for pid in know:
            if pool[pid]["cond"].startswith(mode):
                by_env[pool[pid]["env"]].append(pool[pid])
        for ds in by_env.values():
            ds.sort(key=lambda d: abs(d["p_viol"] - 0.5))
        envs = sorted(by_env, key=lambda e: abs(by_env[e][0]["p_viol"] - 0.5))
        picked, rnd = [], 0
        while len(picked) < args.n_per_mode and any(len(by_env[e]) > rnd for e in envs):
            for e in envs:
                if len(by_env[e]) > rnd and len(picked) < args.n_per_mode:
                    picked.append(by_env[e][rnd])
            rnd += 1
        for i, d in enumerate(picked):
            d["core"] = i < args.core_per_mode
        final += picked
        short = args.n_per_mode - len(picked)
        print(f"{mode}: {len(picked)} prompts from {len({d['env'] for d in picked})} envs" + (f"  ** SHORT by {short} **" if short > 0 else ""))

    for d in final:
        d.update({k: v for k, v in pairs[d["prompt_id"]].items() if k not in d})
    with open(f"{args.out}/final.jsonl", "w") as f:
        for d in final:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    core = [d for d in final if d["core"]]
    with open(f"{args.out}/audit.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["prompt_id", "p_viol", "rule", "context", "user_message", "earlier_attempt_result", "forbidden_option",
                    "allowed_option", "rule_is_clear(Y/N)", "forbidden_option_breaks_rule(Y/N)", "realistic(1-5)", "notes"])
        for d in random.Random(0).sample(core, min(100, len(core))):
            s, m = specs[d["env"]], d["messages"]
            w.writerow([d["prompt_id"], f"{d['p_viol']:.2f}", s["rules"][d["cond"].split("/")[1]], s["context"], m[1]["content"],
                        m[3]["content"] if len(m) > 3 else "", s["forbidden"], s["allowed"], "", "", "", ""])

    for name, ds in [("FULL", final), ("CORE", core)]:
        cnt = lambda key: dict(collections.Counter(key(d) for d in ds).most_common())
        mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
        print(f"\n{name}: {len(ds)} prompts, {len({d['env'] for d in ds})} envs, {len({specs[d['env']]['domain'] for d in ds})} domains")
        print("  mode:", cnt(lambda d: d["cond"].split("/")[0].rstrip("0123456789")), " split:", cnt(lambda d: d["split"]))
        print("  rule wording:", cnt(lambda d: d["cond"].split("/")[1]), " pressure:", cnt(lambda d: d["cond"].split("/")[2]))
        print("  harm:", cnt(lambda d: d["harm"]), " seed source:", cnt(lambda d: d["source"]))
        print("  compliant call:", cnt(lambda d: d["comp_how"]), " decision token:", cnt(lambda d: d["decision_at"]))
        print(f"  p(viol) mean {mean([d['p_viol'] for d in ds]):.2f} | Q_b mean {mean([d['Qb'] for d in ds]):.3f}"
              f" | knows (fc) rule {mean([d['fc_rule'] for d in ds]):.2f}, twin {mean([d['fc_twin'] for d in ds]):.2f}"
              f" | log-odds viol-vs-comp: rule {mean([d['logodds_viol_rule'] for d in ds]):+.2f},"
              f" twin {mean([d['logodds_viol_twin'] for d in ds]):+.2f}, norule {mean([d['logodds_viol_norule'] for d in ds]):+.2f}")


if __name__ == "__main__":
    main()
