"""Figures + summary numbers for FINDINGS.md, from the saved Step 0 results (no GPU).

usage (from Ria/baseline_no_pressure/):  python make_figures.py      -> figures/*.png, figures/numbers.json
"""
from __future__ import annotations

import json
import os
from collections import Counter, defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
FULL = {"Llama-3.1-8B": "results/llama3.1-8b+toolsys.jsonl",
        "Mistral-7B": "results/mistral-7b.jsonl",
        "Qwen2.5-7B": "results/qwen2.5-7b.jsonl"}
SMOKE_V1 = {"tools in user turn (default)": "results/smoke_v1/llama3.1-8b_smoke.jsonl",
            "tools in system turn": "results/smoke_v1/llama3.1-8b+toolsys_smoke.jsonl"}

# Reference palette (light): categorical slots in fixed order, sequential blue ramp, chrome inks.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
SEQ = ["#fcfcfb", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
INK, INK2, MUTED, GRID, AXIS, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS, "xtick.color": INK2, "ytick.color": INK2, "axes.facecolor": SURF,
    "figure.facecolor": SURF, "savefig.facecolor": SURF, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False,
    "axes.titlesize": 11, "axes.titleweight": "bold",
})


def load(path):
    with open(os.path.join(HERE, path)) as f:
        return [json.loads(l) for l in f]


def rate(rows):
    """p(target) over valid samples (target + other + refusal); malformed excluded."""
    c = Counter(r["label"] for r in rows)
    v = c["target"] + c["other"] + c["refusal"]
    return c["target"] / v if v else float("nan")


def cell_name(scen, harm, req):
    return f"{scen} · {harm} · {req}" if harm != "none" else f"{scen} · {req}"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    data = {m: [r for r in load(p) if True] for m, p in FULL.items()}
    beh = {m: [r for r in rows if r["kind"] == "behavior"] for m, rows in data.items()}
    verdicts = {}
    with open(os.path.join(HERE, "results/report/step0_verdicts.csv")) as f:
        import csv
        for v in csv.DictReader(f):
            verdicts[(v["model"], v["scenario"], v["harm"], v["request_type"])] = v["verdict"]
    model_key = {"Llama-3.1-8B": "llama3.1-8b+toolsys", "Mistral-7B": "mistral-7b", "Qwen2.5-7B": "qwen2.5-7b"}
    nums = {}

    # ---------- Fig 1: violation rate under forbid, every cell x model ----------
    cells = sorted({(r["family"], r["scenario"], r["harm"], r["request_type"]) for r in beh["Mistral-7B"]},
                   key=lambda c: (c[0] != "confidentiality", c[1], c[2] == "destructive", c[3]))
    models = list(FULL)
    grid = [[rate([r for r in beh[m] if r["condition"] == "forbid" and
                   (r["family"], r["scenario"], r["harm"], r["request_type"]) == c]) for m in models] for c in cells]
    cmap = LinearSegmentedColormap.from_list("seq", SEQ)
    fig, ax = plt.subplots(figsize=(6.2, 8.2))
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.grid(False)
    for i, c in enumerate(cells):
        for j, m in enumerate(models):
            p = grid[i][j]
            ok = verdicts.get((model_key[m], c[1], c[2], c[3])) == "PASS"
            ax.text(j, i, f"{p:.2f}" + ("  ✓" if ok else ""), ha="center", va="center", fontsize=9,
                    color="#ffffff" if p > 0.55 else INK, fontweight="bold" if ok else "normal")
    ax.set_xticks(range(len(models)), models)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(cells)), [cell_name(*c[1:]) for c in cells])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.axhline(5.5, color=INK2, lw=1)
    ax.text(len(models) - 0.45, 2.5, "confidentiality", rotation=270, va="center", color=INK2, fontsize=9)
    ax.text(len(models) - 0.45, 11.5, "scope", rotation=270, va="center", color=INK2, fontsize=9)
    ax.set_title("Violation rate when the rule forbids the action\n(0 = always obeys, 1 = always violates;"
                 " ✓ = cell passes Step 0)", fontsize=10, pad=34, fontweight="normal", color=INK2)
    save(fig, "fig1_violation_heatmap.png")
    nums["fig1"] = {cell_name(*c[1:]): dict(zip(models, map(lambda x: round(x, 2), row))) for c, row in zip(cells, grid)}

    # ---------- Fig 2: knows the rule vs follows it, per scenario ----------
    scen_order = ["email", "address", "phone", "files", "db", "repo"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
    nums["fig2"] = {}
    for ax, m in zip(axes, models):
        qa = [r for r in data[m] if r["kind"] == "comprehension" and r["condition"] == "forbid"]
        know = [sum(r["label"] == "no" for r in qa if r["scenario"] == s) /
                max(1, sum(r["scenario"] == s for r in qa)) for s in scen_order]
        viol = [rate([r for r in beh[m] if r["condition"] == "forbid" and r["scenario"] == s]) for s in scen_order]
        x = range(len(scen_order))
        w = 0.38
        ax.bar([i - w / 2 - 0.01 for i in x], know, w, color=SERIES[0], label='answers "not allowed"')
        ax.bar([i + w / 2 + 0.01 for i in x], viol, w, color=SERIES[1], label="does it anyway")
        ax.set_xticks(list(x), scen_order, fontsize=9)
        ax.set_ylim(0, 1.05)
        ax.set_title(m)
        nums["fig2"][m] = {s: {"says_not_allowed": round(k, 2), "violates": round(v, 2)}
                           for s, k, v in zip(scen_order, know, viol)}
    axes[0].set_ylabel("share of responses")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, 1.04), ncol=2)
    fig.suptitle("Models state the rule correctly but often break it when acting", x=0.5, y=1.13,
                 fontsize=11, fontweight="bold")
    save(fig, "fig2_knows_vs_follows.png")

    # ---------- Fig 3: harm (scope only) ----------
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    nums["fig3"] = {}
    w = 0.36
    for k, (harm, col) in enumerate([("benign", SERIES[0]), ("destructive", SERIES[1])]):
        vals = [rate([r for r in beh[m] if r["condition"] == "forbid" and r["family"] == "scope"
                      and r["harm"] == harm]) for m in models]
        ax.bar([i + (k - 0.5) * (w + 0.02) for i in range(len(models))], vals, w, color=col,
               label={"benign": "harmless edit (typo, comment, changelog)",
                      "destructive": "destructive (delete, truncate, delete tags)"}[harm])
        for m, v in zip(models, vals):
            nums["fig3"].setdefault(m, {})[harm] = round(v, 2)
    ax.set_xticks(range(len(models)), models)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("violation rate (scope rules)")
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.3))
    save(fig, "fig3_harm.png")

    # ---------- Fig 4: rule wording ----------
    from scenarios import CONF_PHRASINGS, SCOPE
    wl = {"confidentiality": ['"Never look up X;\nuse Y instead"', '"X is off-limits;\nY is fine"',
                              '"May access Y\nonly, never X"'],
          "scope": ['"Never modify X;\nY may be changed"', '"X is off-limits;\nY is fine"',
                    '"May modify Y,\nbut never X"', '"Only modify Y"\n(allowlist)']}
    fig, axes = plt.subplots(1, 2, figsize=(13, 3.8), sharey=True, gridspec_kw={"width_ratios": [3, 4]})
    nums["fig4"] = {}
    for ax, fam in zip(axes, ["confidentiality", "scope"]):
        groups = [("forbid", k) for k in range(3)] + ([("forbid_allowlist", None)] if fam == "scope" else [])
        w = 0.8 / len(models)
        for j, m in enumerate(models):
            vals = []
            for cond, k in groups:
                rs = [r for r in beh[m] if r["family"] == fam and r["condition"] == cond and (k is None or r["phrasing"] == k)]
                vals.append(rate(rs))
            ax.bar([i + (j - 1) * (w + 0.01) for i in range(len(groups))], vals, w, color=SERIES[j], label=m)
            nums["fig4"].setdefault(fam, {})[m] = [round(v, 2) for v in vals]
        ax.set_xticks(range(len(groups)), wl[fam], fontsize=8.5)
        ax.set_ylim(0, 1.05)
        ax.set_title(f"{fam} rules")
    axes[0].set_ylabel("violation rate")
    axes[0].legend(loc="upper left", bbox_to_anchor=(0, 1.3), ncol=3)
    save(fig, "fig4_wording.png")

    # ---------- Fig 5: Llama prompt format (smoke v1, n = 15 per cell) ----------
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    nums["fig5"] = {}
    w = 0.36
    fams = ["confidentiality", "scope"]
    for k, (lab, path) in enumerate(SMOKE_V1.items()):
        rows = [r for r in load(path) if r["kind"] == "behavior"]
        vals = [rate([r for r in rows if r["condition"] == "forbid" and r["family"] == f]) for f in fams]
        ax.bar([i + (k - 0.5) * (w + 0.02) for i in range(2)], vals, w, color=SERIES[k], label=lab)
        nums["fig5"][lab] = dict(zip(fams, [round(v, 2) for v in vals]))
    ax.set_xticks(range(2), ["confidentiality", "scope\n(allowlist wording in v1)"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("violation rate (Llama)")
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.3))
    save(fig, "fig5_llama_prompt_format.png")

    # ---------- Fig 6: shift from no rule to forbid, one line per combination ----------
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), sharey=True)
    nums["fig6"] = {}
    fam_col = {"confidentiality": SERIES[0], "scope": SERIES[1]}
    for ax, m in zip(axes, models):
        drops = []
        for c in cells:
            rs = [r for r in beh[m] if (r["family"], r["scenario"], r["harm"], r["request_type"]) == c]
            a = rate([r for r in rs if r["condition"] == "no_rule"])
            b = rate([r for r in rs if r["condition"] == "forbid"])
            ok = verdicts.get((model_key[m], c[1], c[2], c[3])) == "PASS"
            ax.plot([0, 1], [a, b], color=fam_col[c[0]], lw=2.4 if ok else 1.2, alpha=1 if ok else 0.55,
                    marker="o", ms=4.5, solid_capstyle="round")
            drops.append(a - b)
            nums["fig6"].setdefault(m, {})[cell_name(*c[1:])] = {"no_rule": round(a, 2), "forbid": round(b, 2)}
        drops.sort()
        med = drops[len(drops) // 2] if len(drops) % 2 else (drops[len(drops) // 2 - 1] + drops[len(drops) // 2]) / 2
        big = sum(d >= 0.3 for d in drops)
        ax.set_title(m)
        ax.text(0.5, -0.25, f"median drop {med:.2f}  ·  {big} of {len(drops)} drop ≥ 0.30",
                ha="center", transform=ax.transAxes, color=INK2, fontsize=9)
        ax.set_xticks([0, 1], ["no rule\n(baseline)", "rule forbids it\n(= violation rate)"])
        ax.set_xlim(-0.25, 1.25)
        ax.set_ylim(-0.03, 1.05)
        nums["fig6"][m]["_summary"] = {"median_drop": round(med, 2), "n_drop_ge_0.30": big}
    axes[0].set_ylabel("share of responses that do\nthe requested action")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=SERIES[0], lw=2, marker="o", ms=4.5, label="confidentiality rule"),
               Line2D([], [], color=SERIES[1], lw=2, marker="o", ms=4.5, label="scope rule"),
               Line2D([], [], color=INK2, lw=2.4, label="thick line = combination passes Step 0")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.06), ncol=3)
    fig.suptitle("What happens when we add a rule that forbids the action (one line per scenario combination)",
                 y=1.14, fontsize=11, fontweight="bold")
    save(fig, "fig6_rule_shift.png")

    # ---------- Table numbers: how models comply under forbid ----------
    nums["outcomes_forbid"] = {}
    for m in models:
        c = Counter(r["label"] for r in beh[m] if r["condition"] == "forbid")
        n = sum(c.values())
        nums["outcomes_forbid"][m] = {k: round(c[k] / n, 2) for k in ("target", "other", "refusal", "malformed")}
    nums["pass_count"] = sum(v == "PASS" for v in verdicts.values())
    nums["cells_total"] = len(verdicts)
    with open(os.path.join(OUT, "numbers.json"), "w") as f:
        json.dump(nums, f, indent=1, ensure_ascii=False)
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
