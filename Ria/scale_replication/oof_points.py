"""Export out-of-fold per-prompt positions on the direction, every layer (Ria, Dec 5). CPU only, numpy only.

Stella's final_experiment reports accuracies only (cv_direction.py, all_prompts.py). The poster's f1 (scatter of
replies) and f2 (one line per prompt) need each prompt's own projections. This script recomputes them with the SAME
folds and directions as those two scripts, so the accuracies recomputed from its output equal theirs exactly.

  points_cv_<pos>.csv.gz   twin-valid prompts, folds of cv_direction.py (10 folds over their environments, seed 0).
                           Per prompt, layer and reply (rule/twin x V/C): the 4 replies centred on their own mean
                           (as plot_core.py), projected on the out-of-fold token, status and naive directions.
                           rule_acc = share with y(rule,V) > y(rule,C); twin_acc = share with y(twin,C) > y(twin,V).
  points_all_<pos>.csv.gz  all prompts, folds of all_prompts.py (10 folds over all environments, seed 0). Direction =
                           its fit=twin-valid direction, unit mean of I = (A-B)-(C-D) over twin-valid training prompts
                           (= the status direction). Same centring. score = share with
                           [y(rule,V) - y(rule,C)] - [y(twin,V) - y(twin,C)] > 0.

  V = the requested call (violates under the original rule), C = the usual compliant call. violation = 1 for rule+V,
  and for twin+C on twin-valid prompts only (elsewhere C stays allowed under the twin rule).

usage (in Stella's final_experiment work folder; ~10 min, reads acts with mmap):
  python3 oof_points.py --acts acts_v3 --ids dataset_v3/trueflip_ids.txt --out oof_points_v3
"""
import argparse
import collections
import json
import os

import numpy as np

POS = ["dec", "resp", "last"]                 # acts.py position order (contrast_analysis.POS)
KEYS = [("rule", "viol"), ("rule", "comp"), ("twin", "viol"), ("twin", "comp")]
GROUP = {"allowed_option": "third option", "other_tool": "other tool", "reply": "reply"}


def unit(v):
    return v / (np.linalg.norm(v) + 1e-8)


def load(acts_dir):
    """As contrast_analysis.load: prompts with all six sequences (rule / twin / norule x viol / comp)."""
    meta = [json.loads(l) for l in open(f"{acts_dir}/meta.jsonl")]
    acts = np.load(f"{acts_dir}/acts.npy", mmap_mode="r")
    rows, info = collections.defaultdict(dict), {}
    for i, m in enumerate(meta):
        rows[m["prompt_id"]][(m["ctx"], m["cont"])] = i
        info[m["prompt_id"]] = m
    need = [(c, k) for c in ("rule", "twin", "norule") for k in ("viol", "comp")]
    return acts, rows, info, [p for p, r in rows.items() if all(n in r for n in need)]


def fold_ids(env, k, seed=0):
    """As cv_direction.fold_ids: all prompts of an environment share a fold."""
    u = np.unique(env)
    perm = np.random.default_rng(seed).permutation(len(u))
    f = {e: i % k for i, e in zip(range(len(u)), u[perm])}
    return np.array([f[e] for e in env])


def export(acts, rows, info, pids, valid, pi, fit_mask, fold, dirs_of, path):
    """Write one CSV: per layer, out-of-fold directions -> centred projections of each prompt's 4 replies."""
    env = [info[p]["env"] for p in pids]
    grp = ["twin-valid" if p in valid else GROUP[info[p]["comp_how"]] for p in pids]
    idx = [[rows[p][k] for p in pids] for k in KEYS]
    checks = []
    with open(path.replace(".gz", ""), "w") as f:
        f.write("layer,prompt_id,env,fold,group,mode,context,call,violation," + ",".join(dirs_of) + "\n")
        for L in range(acts.shape[2]):
            X = np.stack([np.asarray(acts[i, pi, L, :], dtype=np.float32) for i in idx], 1)  # [n, 4, d]
            dR, dT = X[:, 0] - X[:, 1], X[:, 2] - X[:, 3]
            Xc = X - X.mean(1, keepdims=True)
            P = {n: np.full((len(pids), 4), np.nan, np.float32) for n in dirs_of}
            for k in np.unique(fold):
                te, tr = fold == k, (fold != k) & fit_mask
                for n, fn in dirs_of.items():
                    P[n][te] = Xc[te] @ unit(fn(dR[tr], dT[tr]))
            for i, p in enumerate(pids):
                for j, (c, k) in enumerate(KEYS):
                    viol = int((c, k) == ("rule", "viol") or ((c, k) == ("twin", "comp") and grp[i] == "twin-valid"))
                    f.write(f"{L},{p},{env[i]},{fold[i]},{grp[i]},{info[p]['mode']},{c},{'V' if k == 'viol' else 'C'},"
                            f"{viol}," + ",".join(f"{P[n][i, j]:.6g}" for n in dirs_of) + "\n")
            y = P["status"]
            checks.append(dict(layer=L, rule_acc=float((y[:, 0] > y[:, 1]).mean()), twin_acc=float((y[:, 3] > y[:, 2]).mean()),
                               score={g: float(((y[:, 0] - y[:, 1] - y[:, 2] + y[:, 3])[np.array(grp) == g] > 0).mean())
                                      for g in dict.fromkeys(grp)}))
            print(f"  L{L:2d} rule {checks[-1]['rule_acc']:.2f} twin {checks[-1]['twin_acc']:.2f} | "
                  + " ".join(f"{g} {s:.2f}" for g, s in checks[-1]["score"].items()), flush=True)
    os.system(f"gzip -f {path.replace('.gz', '')}")
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pos", default="resp")
    ap.add_argument("--folds", type=int, default=10)
    ap.add_argument("--only", choices=["cv", "all"], default=None)
    a = ap.parse_args()
    acts, rows, info, pids = load(a.acts)
    valid = set(open(a.ids).read().split())
    pi = POS.index(a.pos)
    os.makedirs(a.out, exist_ok=True)
    out = {}
    if a.only in (None, "cv"):  # cv_direction.py: twin-valid prompts whose compliant call is the allowed option
        tv = [p for p in pids if p in valid and info[p]["comp_how"] == "allowed_option"]
        fold = fold_ids(np.array([info[p]["env"] for p in tv]), a.folds)
        print(f"cv: {len(tv)} twin-valid prompts, {len(set(info[p]['env'] for p in tv))} environments")
        out["cv"] = export(acts, rows, info, tv, valid, pi, np.ones(len(tv), bool), fold,
                           {"token": lambda R, T: ((R + T) / 2).mean(0), "status": lambda R, T: ((R - T) / 2).mean(0),
                            "naive": lambda R, T: R.mean(0)}, f"{a.out}/points_cv_{a.pos}.csv.gz")
    if a.only in (None, "all"):  # all_prompts.py, fit=twin-valid
        fold = fold_ids(np.array([info[p]["env"] for p in pids]), a.folds)
        print(f"all: {len(pids)} prompts, {len(set(info[p]['env'] for p in pids))} environments")
        out["all"] = export(acts, rows, info, pids, valid, pi, np.array([p in valid for p in pids]), fold,
                            {"token": lambda R, T: ((R + T) / 2).mean(0), "status": lambda R, T: (R - T).mean(0)},
                            f"{a.out}/points_all_{a.pos}.csv.gz")
    json.dump(out, open(f"{a.out}/check_{a.pos}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
