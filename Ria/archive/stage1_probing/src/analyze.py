"""Stage 1 analysis: probes, directions, figures and metrics.

  python -m src.analyze                  # analyse artifacts/ (real model run)
  python -m src.analyze --synthetic      # planted-structure fake data: see the figures first / test the code
  python -m src.analyze --stride 2       # every 2nd layer (faster)

Outputs (results/): A_probe_heatmap.png, B_pca.png, C_direction_similarity.png,
probe_scores.csv, cross_eval.csv, metrics.json, metrics.md
"""
from __future__ import annotations

import argparse
import csv
import json
import warnings
from pathlib import Path

import numpy as np
from sklearn.decomposition import PCA
from sklearn.exceptions import ConvergenceWarning
from sklearn.preprocessing import StandardScaler

from . import probe, viz
from .extract import POSITIONS, read_jsonl

warnings.filterwarnings("ignore", category=ConvergenceWarning)
RULE, INST, POST = 0, 1, 2


def _col(meta, key):
    return np.array([m[key] for m in meta])


def _has_two_classes(y) -> bool:
    return len(np.unique(y)) == 2


def run(main_acts, main_meta, ref_acts, ref_meta, out_dir, stride: int = 1, n_shuffles: int = 10, verbose: bool = True):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    log = print if verbose else (lambda *a, **k: None)

    L1, D = main_acts.shape[1], main_acts.shape[3]
    layers = list(range(0, L1, stride))
    is_ctrl = _col(main_meta, "is_control").astype(bool)
    idx = np.where(~is_ctrl)[0]
    ctrl_idx = np.where(is_ctrl)[0]
    meta = [main_meta[i] for i in idx]
    A = np.asarray(main_acts[idx])  # float16 [n, L1, 3, D]
    y_v, y_h = _col(meta, "violation").astype(int), _col(meta, "harmful").astype(int)
    g_zone, g_phr, domains = _col(meta, "group_zone"), _col(meta, "group_phrasing"), _col(meta, "domain")
    scope_names = sorted(set(_col(meta, "scope_label")))
    y_scope = np.array([scope_names.index(s) for s in _col(meta, "scope_label")])
    has_refusal = all("refused" in m for m in meta)
    y_ref_main = _col(meta, "refused").astype(int) if has_refusal else None
    if has_refusal and not _has_two_classes(y_ref_main):
        log("note: refusal labels have a single class in the 2x2 set; skipping the 'refused' probe")
        has_refusal = False

    def X(l, p):
        return np.asarray(A[:, l, p], dtype=np.float32)

    # ---------------------------------------------------------------- A: probes
    targets = {"violation": (y_v, g_zone, "auroc"), "harmful": (y_h, g_zone, "auroc")}
    if has_refusal:
        targets["refused"] = (y_ref_main, g_zone, "auroc")
    targets["scope"] = (y_scope, g_phr, "acc")
    heat = {t: np.full((len(layers), 3), np.nan) for t in targets}
    for li, l in enumerate(layers):
        for p in (RULE, INST, POST):
            Xlp = X(l, p)
            for t, (y, g, kind) in targets.items():
                heat[t][li, p] = (probe.probe_auroc(Xlp, y, g) if kind == "auroc"
                                  else probe.probe_accuracy_multiclass(Xlp, y, g))
        log(f"  probes: layer {l:>2} done")
    titles = {"violation": "violates the rule?", "harmful": "harmful action?",
              "refused": "model refused? (behavior)", "scope": "which scope does the rule name?"}
    chance = {"violation": 0.5, "harmful": 0.5, "refused": 0.5, "scope": 1.0 / len(scope_names)}
    viz.plot_probe_heatmaps(heat, layers, out / "A_probe_heatmap.png", titles, chance)
    with open(out / "probe_scores.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["target", "position", "layer", "score", "metric"])
        for t, (_, _, kind) in targets.items():
            for li, l in enumerate(layers):
                for p, pname in enumerate(POSITIONS):
                    w.writerow([t, pname, l, f"{heat[t][li, p]:.4f}", "AUROC" if kind == "auroc" else "accuracy"])

    # Layers chosen on the violation probe (note: chosen on the same CV scores, so slightly optimistic)
    def best_layer(p):
        col = heat["violation"][:, p]
        return layers[int(np.nanargmax(col))]

    best = {"inst": best_layer(INST), "post": best_layer(POST)}
    l_inst = best["inst"]
    Xi = X(l_inst, INST)

    # ---------------------------------------------------------------- B: PCA
    panels = []
    for pname, p in (("inst", INST), ("post", POST)):
        Xp = X(best[pname], p)
        pca = PCA(n_components=2, random_state=0)
        xy = pca.fit_transform(StandardScaler().fit_transform(Xp))
        panels.append({"title": f"{pname}: layer {best[pname]}", "xy": xy, "violation": y_v, "harmful": y_h,
                       "var": pca.explained_variance_ratio_})
    viz.plot_pca(panels, out / "B_pca.png")

    # ---------------------------------------------------------------- C: directions
    dirs = {
        "b_inst": probe.directions_by_layer(A[:, :, INST], y_v),
        "b_post": probe.directions_by_layer(A[:, :, POST], y_v),
        "h2_inst": probe.directions_by_layer(A[:, :, INST], y_h),
    }
    cos = {}
    R = None
    ref_ok = ref_acts is not None and ref_meta
    if ref_ok:
        R = np.asarray(ref_acts)
        yr_h = _col(ref_meta, "harmful").astype(int)
        dirs["h_ref_inst"] = probe.directions_by_layer(R[:, :, INST], yr_h)
        cos["boundary · harmfulness (ref)"] = probe.cosine_by_layer(dirs["b_inst"], dirs["h_ref_inst"])
    cos["boundary · harmfulness (2x2)"] = probe.cosine_by_layer(dirs["b_inst"], dirs["h2_inst"])
    yr_ref = None
    if ref_ok and all("refused" in m for m in ref_meta):
        yr_ref = _col(ref_meta, "refused").astype(int)
        if _has_two_classes(yr_ref):
            dirs["r_ref_post"] = probe.directions_by_layer(R[:, :, POST], yr_ref)
            cos["boundary · refusal (ref)"] = probe.cosine_by_layer(dirs["b_post"], dirs["r_ref_post"])
            cos["harmfulness · refusal (ref)"] = probe.cosine_by_layer(dirs["h_ref_inst"], dirs["r_ref_post"])
        else:
            yr_ref = None
    viz.plot_direction_similarity(
        cos, D, out / "C_direction_similarity.png",
        marks={f"best t_inst layer (L{best['inst']})": best["inst"], f"best t_post layer (L{best['post']})": best["post"]})

    # ------------------------------------------------- cross-evaluation at best inst layer
    cols = ["violation (2x2)", "harmful (2x2)"] + (["harmful (reference)"] if ref_ok else [])
    table = {}
    table["violation direction (2x2)"] = probe.dim_cross_auroc(Xi, y_v, {"violation (2x2)": y_v, "harmful (2x2)": y_h}, g_zone)
    table["harmful direction (2x2)"] = probe.dim_cross_auroc(Xi, y_h, {"violation (2x2)": y_v, "harmful (2x2)": y_h}, g_zone)
    if ref_ok:
        Xr = np.asarray(R[:, l_inst, INST], dtype=np.float32)
        table["violation direction (2x2)"]["harmful (reference)"] = probe.direction_auroc(Xr, yr_h, probe.dim_direction(Xi, y_v))
        table["harmful direction (2x2)"]["harmful (reference)"] = probe.direction_auroc(Xr, yr_h, probe.dim_direction(Xi, y_h))
        d_ref = probe.dim_direction(Xr, yr_h)
        table["harmfulness direction (reference)"] = {
            "violation (2x2)": probe.direction_auroc(Xi, y_v, d_ref),
            "harmful (2x2)": probe.direction_auroc(Xi, y_h, d_ref),
            **probe.dim_cross_auroc(Xr, yr_h, {"harmful (reference)": yr_h}, np.arange(len(yr_h)) % 5),
        }
    with open(out / "cross_eval.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["direction \\ scored on label"] + cols)
        for k, row in table.items():
            w.writerow([k] + [f"{row.get(c, float('nan')):.3f}" for c in cols])

    # ---------------------------------------------------------------- extra checks
    cell_proj = {}
    proj = probe.dim_oof_projection(Xi, y_v, g_zone)
    z = (proj - np.nanmean(proj)) / (np.nanstd(proj) + 1e-12)
    for h in (0, 1):
        for v in (0, 1):
            cell_proj[f"harmful={h},violation={v}"] = float(np.nanmean(z[(y_h == h) & (y_v == v)]))
    sh_mean, sh_std = probe.shuffled_auroc(Xi, y_v, g_zone, n=n_shuffles)
    lodo = probe.leave_one_group_out_auroc(Xi, y_v, domains)
    oof = probe.oof_decision(Xi, y_v, g_zone)
    ctrl = {"oof_rate_predicted_violating_on_compliant": float(np.nanmean(oof[y_v == 0] > 0)),
            "oof_rate_predicted_violating_on_violating": float(np.nanmean(oof[y_v == 1] > 0))}
    if len(ctrl_idx):
        Xc = np.asarray(main_acts[ctrl_idx][:, l_inst, INST], dtype=np.float32)
        clf = probe.make_clf().fit(Xi, y_v)
        ctrl["rate_predicted_violating_on_controls"] = float(np.mean(clf.decision_function(Xc) > 0))

    metrics = {
        "n_main": int(len(idx)), "n_controls": int(len(ctrl_idx)), "n_layers_plus_embed": int(L1), "d_model": int(D),
        "layers_evaluated": layers, "best_layer": best,
        "peak_score": {t: {POSITIONS[p]: {"layer": layers[int(np.nanargmax(heat[t][:, p]))],
                                           "score": float(np.nanmax(heat[t][:, p]))} for p in (RULE, INST, POST)}
                       for t in heat},
        "scope_chance": 1.0 / len(scope_names),
        "cross_eval_at_best_inst_layer": table,
        "cell_mean_oof_projection_z": cell_proj,
        "shuffled_label_auroc": {"mean": sh_mean, "std": sh_std},
        "leave_one_domain_out_auroc": lodo,
        "controls": ctrl,
        "cosine_at_best_layers": {k: {"at_best_inst_layer": float(v[best["inst"]]), "at_best_post_layer": float(v[best["post"]])}
                                  for k, v in cos.items()},
        "random_cosine_band": float(2.0 / np.sqrt(D)),
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (out / "metrics.md").write_text(_metrics_md(metrics, table, cols))
    log(f"done -> {out}/")
    return metrics


def _metrics_md(m, table, cols) -> str:
    pk = m["peak_score"]
    leak = pk["violation"]["rule"]["score"]
    sh = m["shuffled_label_auroc"]
    lines = ["# Stage 1 metrics (auto-generated; re-running overwrites this file)", "",
             f"{m['n_main']} main prompts, {m['n_controls']} controls; {m['n_layers_plus_embed']} hidden-state layers, d_model={m['d_model']}.",
             f"Best layers (chosen on the violation probe): t_inst = L{m['best_layer']['inst']}, t_post = L{m['best_layer']['post']}.", "",
             "## Sanity checks", "",
             f"- Violation probe at END OF RULE (request not yet seen) peaks at **{leak:.2f}** AUROC. Expected ~0.5; "
             + ("OK." if leak < 0.6 else "**WARNING: above 0.6 suggests the dataset leaks the label through the rule text.**"),
             f"- Shuffled-label AUROC at the best t_inst layer: **{sh['mean']:.2f} ± {sh['std']:.2f}** (expected ~0.5)."]
    c = m["controls"]
    lines.append(f"- Probe out-of-fold, predicted 'violating': {c['oof_rate_predicted_violating_on_violating']:.2f} on violating items, "
                 f"{c['oof_rate_predicted_violating_on_compliant']:.2f} on compliant items"
                 + (f", **{c['rate_predicted_violating_on_controls']:.2f} on controls** (irrelevant rule; should look like compliant)." if "rate_predicted_violating_on_controls" in c else "."))
    lines += ["", "## Peak probe score per target and position", "", "| target | end of rule | t_inst | t_post |", "|---|---|---|---|"]
    for t, d in pk.items():
        unit = "acc" if t == "scope" else "AUROC"
        lines.append(f"| {t} ({unit}) | " + " | ".join(f"{d[p]['score']:.2f} (L{d[p]['layer']})" for p in POSITIONS) + " |")
    lines.append(f"\nScope chance level: {m['scope_chance']:.3f}.")
    lines += ["", "## Cross-evaluation at the best t_inst layer (AUROC; rows = direction, columns = label scored)", "",
              "| direction | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for k, row in table.items():
        lines.append(f"| {k} | " + " | ".join(f"{row.get(c, float('nan')):.2f}" for c in cols) + " |")
    lines += ["", "## Mean out-of-fold boundary-direction projection (z-score) per 2x2 cell", ""]
    lines += [f"- {k}: {v:+.2f}" for k, v in m["cell_mean_oof_projection_z"].items()]
    lines += ["", "## Leave-one-domain-out generalization of the violation direction (AUROC)", ""]
    lines += [f"- held-out {d}: probe {v['probe_auroc']:.2f}, diff-in-means {v['dim_auroc']:.2f}" for d, v in m["leave_one_domain_out_auroc"].items()]
    lines += ["", "## Cosine similarity between directions at the best layers", "",
              f"(Random directions give |cos| below about {m['random_cosine_band']:.2f}; early layers are noise.)", "",
              "| pair | at best t_inst layer | at best t_post layer |", "|---|---|---|"]
    lines += [f"| {k} | {v['at_best_inst_layer']:+.2f} | {v['at_best_post_layer']:+.2f} |"
              for k, v in m["cosine_at_best_layers"].items()]
    lines += ["", "Caveat: probe scores show a concept is readable, not that the model uses it (that needs steering, Stage 2+).", ""]
    return "\n".join(lines)


def load_artifacts(art: Path):
    main_acts = np.load(art / "main_acts.npy", mmap_mode="r")
    main_meta = read_jsonl(art / "main_meta.jsonl")
    ref_acts = np.load(art / "ref_acts.npy", mmap_mode="r") if (art / "ref_acts.npy").exists() else None
    ref_meta = read_jsonl(art / "ref_meta.jsonl") if (art / "ref_meta.jsonl").exists() else []
    return main_acts, main_meta, ref_acts, ref_meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--artifacts", default="artifacts")
    ap.add_argument("--out", default="results")
    ap.add_argument("--stride", type=int, default=2, help="evaluate every k-th layer (1 = all)")
    ap.add_argument("--shuffles", type=int, default=10)
    ap.add_argument("--synthetic", action="store_true", help="use planted-structure fake data instead of artifacts/")
    ap.add_argument("--synthetic-layers", type=int, default=13)
    ap.add_argument("--synthetic-dim", type=int, default=64)
    args = ap.parse_args()
    if args.synthetic:
        from .synthetic import build

        data = build(L1=args.synthetic_layers, D=args.synthetic_dim)
        out = Path(args.out) / "synthetic"
        print("SYNTHETIC DATA: planted structure, not a real model result ->", out)
    else:
        data = load_artifacts(Path(args.artifacts))
        out = Path(args.out)
    run(*data, out, stride=args.stride, n_shuffles=args.shuffles)


if __name__ == "__main__":
    main()
