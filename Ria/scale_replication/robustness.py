"""Robustness tests for the status direction (Act 5), on acts.py outputs (Ria, Nov 30). CPU only.

All numbers: status direction = mean(violations) - mean(compliant) over rule + twin (contrast_analysis.directions),
fit on SOURCE prompts from training environments; rule_acc / twin_acc on TARGET prompts from val + test environments
(never used for fitting). Response readout, every layer.

  mode   direct -> impossible and back (Llama). Baselines: direct -> direct, impossible -> impossible, same split.
  swap   fit on the ORIGINAL option order, test on prompts whose forbidden option was moved (make_swapped.py).
         Also: refit on the swapped prompts (same test), cosine between the two directions per layer.

usage: python3 robustness.py mode --acts runs/llama/acts --ids runs/llama/trueflip_ids.txt --out runs/llama/robust_mode
       python3 robustness.py swap --acts <original acts> --acts_swap <swapped acts> --ids <ids> --out <dir>
"""
import argparse
import json
import os

import numpy as np

from contrast_analysis import diffs, directions, load, scores

HELD = ("val", "test")


def per_layer(acts_fit, rows_fit, fit_ids, acts_test, rows_test, test_ids, pos="resp"):
    """For each layer: fit the status direction on fit_ids (acts_fit), score it on test_ids (acts_test)."""
    out = []
    for L in range(acts_fit.shape[2]):
        Df = diffs(acts_fit, rows_fit, fit_ids, pos, L)
        v = directions(Df, np.ones(len(fit_ids), bool))["status"]
        Dt = diffs(acts_test, rows_test, test_ids, pos, L)
        s = scores(v, Dt, np.ones(len(test_ids), bool))
        out.append(dict(layer=L, rule_acc=s["rule_acc"], twin_acc=s["twin_acc"], status_acc=s["status_acc"], _v=v))
    return out


def run_mode(a):
    acts, rows, info, pids = load(a.acts)
    keep = set(open(a.ids).read().split())
    pids = [p for p in pids if p in keep]
    sel = lambda mode, splits: [p for p in pids if info[p]["mode"] == mode and info[p]["split"] in splits]
    res, n = {}, {}
    for src in ("direct", "impossible"):
        for tgt in ("direct", "impossible"):
            fit, test = sel(src, ("train",)), sel(tgt, HELD)
            n[f"{src}->{tgt}"] = dict(fit=len(fit), test=len(test))
            res[f"{src}->{tgt}"] = [{k: v for k, v in r.items() if k != "_v"}
                                    for r in per_layer(acts, rows, fit, acts, rows, test)]
            print(f"{src:10s} -> {tgt:10s}: fit {len(fit)}, test {len(test)}", flush=True)
    return dict(n=n, layers=res)


def run_swap(a):
    acts, rows, info, pids = load(a.acts)
    acts_s, rows_s, info_s, pids_s = load(a.acts_swap)
    keep = set(open(a.ids).read().split()) & set(pids) & set(pids_s)
    fit = [p for p in pids if p in keep and info[p]["split"] == "train"]
    test = [p for p in pids if p in keep and info[p]["split"] in HELD]
    orig_to_swap = per_layer(acts, rows, fit, acts_s, rows_s, test)      # the transfer test
    orig_to_orig = per_layer(acts, rows, fit, acts, rows, test)          # reference: no swap
    swap_to_swap = per_layer(acts_s, rows_s, fit, acts_s, rows_s, test)  # refit on swapped prompts
    layers = {"original->swapped": [], "original->original": [], "swapped->swapped": []}
    for a_, b_, c_ in zip(orig_to_swap, orig_to_orig, swap_to_swap):
        layers["original->swapped"].append({k: v for k, v in a_.items() if k != "_v"})
        layers["original->original"].append({k: v for k, v in b_.items() if k != "_v"})
        layers["swapped->swapped"].append(dict({k: v for k, v in c_.items() if k != "_v"},
                                               cos_with_original=float(c_["_v"] @ b_["_v"])))
    print(f"swap: fit {len(fit)} original-order train prompts, test {len(test)} held-out prompts", flush=True)
    return dict(n=dict(fit=len(fit), test=len(test)), layers=layers)


def summarize(res, out, kind):
    lines = [f"# Robustness: {kind}", "", f"n = {json.dumps(res['n'])}", "",
             "Status direction, response readout; rule / twin accuracy on held-out (val + test env) prompts.", "",
             "| layer | " + " | ".join(res["layers"]) + " |", "|---|" + "---|" * len(res["layers"])]
    for L in (4, 8, 10, 11, 12, 13, 14, 15, 17, 20, 24, 28, 32):
        cells = []
        for k, rs in res["layers"].items():
            r = rs[L]
            extra = f", cos {r['cos_with_original']:.2f}" if "cos_with_original" in r else ""
            cells.append(f"{r['rule_acc']:.2f} / {r['twin_acc']:.2f}{extra}")
        lines.append(f"| {L} | " + " | ".join(cells) + " |")
    open(f"{out}/summary.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=["mode", "swap"])
    ap.add_argument("--acts", required=True)
    ap.add_argument("--acts_swap")
    ap.add_argument("--ids", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = run_mode(a) if a.test == "mode" else run_swap(a)
    json.dump(res, open(f"{a.out}/results.json", "w"), indent=1)
    summarize(res, a.out, a.test)
