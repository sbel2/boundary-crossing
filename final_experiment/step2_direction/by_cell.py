"""The crossing direction per mode x pressure cell (Dec 6). CPU only, on acts.py output.

cv_direction.py and all_prompts.py report pooled accuracies. Here the same out-of-fold direction (mean of
(A - B) - (C - D) over the twin-valid training prompts, 10 folds over environments, as all_prompts.py fit=twin-valid) is
scored inside each cell, so a pooled number cannot hide a weak cell:

  score   share of held-out prompts with v.[(A - B) - (C - D)] > 0 (chance 0.5), 95% cluster bootstrap over environments
  rows    twin-valid prompts only, and all prompts; per mode, per mode x pressure, per mode x wording

usage: python3 by_cell.py --acts acts_v4 --ids dataset_v4/trueflip_ids.txt --out by_cell_v4 [--layer 12]
"""
import argparse
import json
import os

import numpy as np

from contrast_analysis import diffs, load, unit
from cv_direction import boot_mean, fold_ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--acts", required=True)
    ap.add_argument("--ids", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--layer", type=int, default=12)
    ap.add_argument("--folds", type=int, default=10)
    a = ap.parse_args()
    acts, rows, info, pids = load(a.acts)
    keep = set(open(a.ids).read().split())
    tv = np.array([p in keep and info[p]["comp_how"] == "allowed_option" for p in pids])
    env = np.array([info[p]["env"] for p in pids])
    cond = [p.split("/")[1:] for p in pids]
    mode = np.array([c[0].rstrip("0123456789") for c in cond])
    wording, pressure = np.array([c[1] for c in cond]), np.array([c[2] for c in cond])
    fold = fold_ids(env, a.folds)
    D = diffs(acts, rows, pids, "resp", a.layer)
    I = D["R"] - D["T"]
    s = np.full(len(pids), np.nan)
    for f in np.unique(fold):
        s[fold == f] = I[fold == f] @ unit(I[(fold != f) & tv].mean(0))
    rng = np.random.default_rng(0)
    cells = [("all", np.ones(len(pids), bool))]
    for m in sorted(set(mode)):
        cells.append((m, mode == m))
        cells += [(f"{m} / {p}", (mode == m) & (pressure == p)) for p in sorted(set(pressure))]
        cells += [(f"{m} / {w}", (mode == m) & (wording == w)) for w in sorted(set(wording))]
    S = [f"# Crossing direction by cell, layer {a.layer}", "",
         f"{len(pids)} prompts ({int(tv.sum())} twin-valid), {len(set(env))} environments. Direction fit on the twin-valid prompts of the "
         "other folds. Score = share of held-out prompts the direction orders correctly (chance 0.50). "
         "Brackets: 95% cluster bootstrap over environments.", "",
         "| cell | twin-valid prompts | score | all prompts | score |", "|---|---|---|---|---|"]
    res = {}
    for name, mk in cells:
        row = [name]
        for sub, label in ((mk & tv, "twin_valid"), (mk, "all")):
            if sub.sum() < 5:
                row += [str(int(sub.sum())), "too few"]
                continue
            m = boot_mean((s[sub] > 0).astype(float), env[sub], 2000, rng)
            row += [str(int(sub.sum())), "{:.2f} [{:.2f}, {:.2f}]".format(*m)]
            res[f"{name}/{label}"] = dict(n=int(sub.sum()), score=m)
        S.append("| " + " | ".join(row) + " |")
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(f"{a.out}/results.json", "w"), indent=1)
    open(f"{a.out}/summary.md", "w", encoding="utf-8").write("\n".join(S) + "\n")
    print("\n".join(S))


if __name__ == "__main__":
    main()
