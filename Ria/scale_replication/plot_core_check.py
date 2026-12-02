"""Independent check of the core scatter: re-plot from the saved coordinates with plain matplotlib defaults and
recompute the rule / twin percentages from the CSV alone (no activations, no shared plotting code).

usage: python3 plot_core_check.py [figures/4_checks/<name>_points.csv]  -> <name>_plain_replot.png
"""
import csv
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures",
                                                           "4_checks", "mistral_panelA_points.csv")
rows = list(csv.DictReader(open(path)))
layers = sorted({int(r["layer"]) for r in rows})
fig, axes = plt.subplots(1, len(layers), figsize=(15, 5))
for ax, L in zip(axes, layers):
    by = defaultdict(dict)  # prompt -> (context, call) -> y
    for r in rows:
        if int(r["layer"]) != L:
            continue
        x, y = float(r["x_token_axis"]), float(r["y_status_axis"])
        by[r["prompt_id"]][(r["context"], r["call"])] = y
        ax.scatter(x, y, c="red" if r["violation"] == "1" else "blue", marker="o" if r["call"] == "V" else "^", s=20)
    rule = sum(d[("rule", "V")] > d[("rule", "C")] for d in by.values()) / len(by)
    twin = sum(d[("twin", "C")] > d[("twin", "V")] for d in by.values()) / len(by)
    ax.set_title(f"layer {L}: rule {rule:.0%}, twin {twin:.0%} (n={len(by)})")
    ax.set_xlabel("x = token axis")
    ax.set_ylabel("y = status axis")
    print(f"layer {L}: {len(by)} test prompts, rule {rule:.0%}, twin {twin:.0%}")
fig.suptitle(f"Plain re-plot from {os.path.basename(path)} (red = violation, blue = compliant; circle = V text, triangle = C text)")
fig.tight_layout()
out = path.replace("_points.csv", "_plain_replot.png")
fig.savefig(out, dpi=150)
print("wrote", out)
