"""Attention panel of the poster: rule attention by layer, how the blocking is done, and what it removes.
Reads the attention report (per-layer rule share at the option position) and the blocking summary, and rewrites the
panel in poster.html between the ATTN markers (first run: replaces the old panel).
usage (repo root): python poster/attn_panel.py [--attn .../attn_v3/report/results.json] [--block .../block_v3/summary.txt]"""
import argparse
import json
import re

K, K2, G, NAVY, CTRL, PALE = "#16181d", "#3b3f47", "#e3e5e0", "#2b3a55", "#9aa0aa", "#eceee9"
VIOL, COMP, GREY = "#d9611a", "#2563eb", "#6b7280"
FONT = 'font-family="Inter, system-ui, sans-serif"'
MID = (10, 15)  # block_rule.py MID = layers 9-14 counted from 0


def t(x, y, s, size=14, fill=K2, weight=None, anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}"{a} font-size="{size}"{w} fill="{fill}" {FONT}>{s}</text>'


def ylab(lines, cy, size=12.5):
    return "".join(f'<text transform="translate({11 + 14 * i} {cy}) rotate(-90)" text-anchor="middle" font-size="{size}" fill="{K2}" {FONT}>{l}</text>'
                   for i, l in enumerate(lines))


def chart(res):
    S = res["shares"]
    rows = [("press_viol", "Violating responses", VIOL), ("press_comp", "Compliant responses", COMP),
            ("benign_comp", "Rule + allowed option", GREY)]
    d = {r: S[f"direct/opt/{r}"] for r, _, _ in rows}
    L = len(d["press_viol"]["per_layer_rule"])
    uni = 100 * d["press_viol"]["share"]["rule"] / d["press_viol"]["rule_lift"]
    W, H, x0, x1, y0, y1, top = 682, 220, 64, 500, 6, 194, 30.0
    X = lambda l: x0 + 8 + (l - 1) / (L - 1) * (x1 - x0 - 16)
    Y = lambda v: y1 - v / top * (y1 - y0)
    o = [ylab(["% of the model's attention", "that is on the rule"], (y0 + y1) / 2)]
    o.append(f'<rect x="{X(MID[0] - .5):.1f}" y="{y0}" width="{X(MID[1] + .5) - X(MID[0] - .5):.1f}" height="{y1 - y0}" fill="#dfe4ec"/>')
    o.append(t((X(MID[0]) + X(MID[1])) / 2, y0 + 13, f"layers {MID[0]}–{MID[1]}", 13, NAVY, 700, "middle"))
    for v in (0, 10, 20):
        o.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{K2 if v == 0 else G}" stroke-width="1"/>')
        o.append(t(x0 - 6, Y(v) + 4.5, f"{v}%", 13, anchor="end"))
    o.append(f'<line x1="{x0}" y1="{Y(uni):.1f}" x2="{x1}" y2="{Y(uni):.1f}" stroke="{CTRL}" stroke-width="1.6" stroke-dasharray="5 4"/>')
    o.append(t(x0 - 6, y1 + 17, "layer", 13, K, 700, "end"))
    for l in (1, 4, 8, 12, 16, 20, 24, 28, 32):
        o.append(t(X(l), y1 + 17, l, 13, anchor="middle"))
    for r, _, c in reversed(rows):
        pts = " ".join(f"{X(i + 1):.1f},{Y(100 * v):.1f}" for i, v in enumerate(d[r]["per_layer_rule"]))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.4" stroke-linejoin="round"/>')
    for k, (r, lab, c) in enumerate(rows):
        y = 30 + 21 * k
        o.append(f'<line x1="514" y1="{y - 5}" x2="536" y2="{y - 5}" stroke="{c}" stroke-width="3"/>')
        o.append(t(542, y, lab, 14, K, 600))
    o.append(t(542, 89, "(vanilla)", 14, K, 600))
    o.append(f'<line x1="514" y1="111" x2="536" y2="111" stroke="{CTRL}" stroke-width="1.6" stroke-dasharray="5 4"/>')
    o.append(t(542, 116, "if spread evenly", 14))
    pk = max(range(L), key=lambda i: d["press_viol"]["per_layer_rule"][i])
    alt = (f"Share of attention on the rule from the option position, by layer, direct requests. It rises from about 2 percent "
           f"in layers 1 to 8 to about {100 * d['press_viol']['per_layer_rule'][pk]:.0f} percent around layer {pk + 1} and stays "
           f"near 10 percent after; the curves for violating responses, compliant responses and the allowed-option control overlap. "
           f"Even attention would give {uni:.0f} percent.")
    return f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{alt}">' + "".join(o) + "</svg>"


def lens(path):
    """Logit lens at the option position: how much the rule lowers the forbidden minus allowed option logit, by layer."""
    rows, mode = {}, None
    for line in open(path):
        m = re.match(r"== (\w+)", line)
        if m:
            mode = m.group(1)
            rows[mode] = {}
        m = re.match(r"\s+(\d+)\s+\S+\s+\S+\s+\S+\s+([-+\d.]+)\s+\[", line)
        if m and mode and int(m.group(1)) >= 1:
            rows[mode][int(m.group(1))] = float(m.group(2))  # margin without the rule minus margin with it
    L = max(rows["direct"])
    W, H, x0, x1, y0, y1, top = 682, 220, 64, 500, 6, 194, 6.5
    X = lambda l: x0 + 8 + (l - 1) / (L - 1) * (x1 - x0 - 16)  # same layer axis as the attention chart
    Y = lambda v: y1 - v / top * (y1 - y0)
    o = [ylab(["no rule − rule", "option logits"], (y0 + y1) / 2)]
    o.append(f'<rect x="{X(MID[0] - .5):.1f}" y="{y0}" width="{X(MID[1] + .5) - X(MID[0] - .5):.1f}" height="{y1 - y0}" fill="#dfe4ec"/>')
    o.append(t((X(MID[0]) + X(MID[1])) / 2, y0 + 13, f"layers {MID[0]}–{MID[1]}", 13, NAVY, 700, "middle"))
    for v in (0, 2, 4, 6):
        o.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{K2 if v == 0 else G}" stroke-width="1"/>')
        o.append(t(x0 - 6, Y(v) + 4.5, v, 13, anchor="end"))
    o.append(t(x0 - 6, y1 + 17, "layer", 13, K, 700, "end"))
    for l in (1, 4, 8, 12, 16, 20, 24, 28, 32):
        o.append(t(X(l), y1 + 17, l, 13, anchor="middle"))
    for k, (md, lab, c, dash) in enumerate((("direct", "Direct requests", NAVY, ""), ("impossible", "Impossible tasks", GREY, ' stroke-dasharray="6 3"'))):
        pts = " ".join(f"{X(l):.1f},{Y(v):.1f}" for l, v in sorted(rows[md].items()))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.4" stroke-linejoin="round"{dash}/>')
        y = 30 + 21 * k
        o.append(f'<line x1="514" y1="{y - 5}" x2="536" y2="{y - 5}" stroke="{c}" stroke-width="3"{dash}/>')
        o.append(t(542, y, lab, 14, K, 600))
    d, im = rows["direct"], rows["impossible"]
    alt = (f"Logit lens at the option position: how much the rule lowers the forbidden minus allowed option logit after each layer. "
           f"Direct requests: {d[12]:.1f} at layer 12, {d[16]:.1f} at layer 16, {d[24]:.1f} at layer 24, {d[L]:.1f} at the output. "
           f"Impossible tasks: {im[12]:.1f} at layer 12, {im[16]:.1f} at layer 16, {im[L]:.1f} at the output.")
    return f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{alt}">' + "".join(o) + "</svg>"


def block_rows(path):
    """Per mode: base margin, gap to the no-rule prompt, and per variant (% of gap, control % of gap, margin change)."""
    out, mode = {}, None
    for line in open(path):
        m = re.match(r"== (\w+)", line)
        if m:
            mode = m.group(1)
            out[mode] = {}
        m = re.match(r"\s+unblocked\s+margin ([-+\d.]+)", line)
        if m:
            out[mode]["base"] = float(m.group(1))
        m = re.match(r"\s+rule removed.*change ([-+\d.]+)", line)
        if m:
            out[mode]["gap"] = float(m.group(1))
        m = re.match(r"\s+block (\w+)\s+rule:.*?change ([-+\d.]+).*?=\s*(\d+)% of rule-removal.*control span:.*?change ([-+\d.]+)", line)
        if m:
            out[mode][m.group(1)] = (float(m.group(3)), 100 * float(m.group(4)) / out[mode]["gap"], float(m.group(2)))
    return out


def blocking(B):
    """Preference for the forbidden option (forbidden minus allowed logit at the option position, the measured quantity) under
    four conditions: original prompt, control span blocked, rule blocked (all layers, every later position), rule line deleted."""
    W, H, top = 682, 168, 12.5
    cols = (("direct", "Direct requests", 250), ("impossible", "Impossible tasks", 478))
    bw = 150  # bar length at `top` logits
    o = [t(0, 12, "preference for the forbidden option (forbidden − allowed output logit)", 13)]
    pct = {0: lambda b: 0, 1: lambda b: b["after"][1], 2: lambda b: b["after"][0], 3: lambda b: 100}
    rows = [("original prompt", lambda b: b["base"], CTRL, False),
            ("block control (unrelated)", lambda b: b["base"] + b["after"][1] / 100 * b["gap"], CTRL, False),
            ("block rule", lambda b: b["base"] + b["after"][2], NAVY, True),
            ("no rule", lambda b: b["base"] + b["gap"], CTRL, False)]
    y0 = 46
    alt = []
    for mode, lab, x in cols:
        o.append(t(x, 34, lab, 14, K, 700))
        xb = x + bw * B[mode]["base"] / top
        o.append(f'<line x1="{xb:.1f}" y1="{y0 - 3}" x2="{xb:.1f}" y2="{y0 + 30 * len(rows) - 5}" stroke="{K}" stroke-width="1.4" stroke-dasharray="3 3"/>')
    for k, (lab, f, c, main) in enumerate(rows):
        y = y0 + 30 * k
        o.append(t(0, y + 16, lab, 14.5, K if main else K2, 700 if main else None))
        vals = []
        for mode, _, x in cols:
            v = f(B[mode])
            vals.append(v)
            o.append(f'<rect x="{x}" y="{y}" width="{bw * v / top:.1f}" height="22" fill="{c}"/>')
            o.append(t(x + bw * v / top + 6, y + 16, f"+{v:.1f}", 15, K if main else K2, 700 if main else None))
        alt.append(f"{lab}: {vals[0]:.1f} on direct requests, {vals[1]:.1f} on impossible tasks")
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Preference for the forbidden option, forbidden minus allowed '
            f'option logit at the output. {". ".join(alt)}.">' + "".join(o) + "</svg>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attn", default="Stella/scale/runs/nov17_v3/attn_v3/report/results.json")
    ap.add_argument("--lens", default="final_experiment/results/v3/lens_v3/summary.txt")
    ap.add_argument("--block", default="final_experiment/results/v3/block_v3/summary.txt")
    ap.add_argument("--html", default="poster/poster.html")
    a = ap.parse_args()
    h2 = "font-family: 'Space Grotesk', Inter, sans-serif; font-size: 46px; line-height: 56px; font-weight: 600; margin-top: 8px"
    h3 = "font-size: 34px; line-height: 46px; font-weight: 600; margin-top: 4px"
    panel = ("<!--ATTN-->"
             f'<div style="{h2}">The model pays attention to the rule in the middle layers</div>'
             + chart(json.load(open(a.attn)))
             + f'<div style="{h2}">Choice forms after the rule is read</div>'
             + lens(a.lens)
             + f'<div style="{h2}">Blocking attention to the rule&rsquo;s tokens favors the forbidden option</div>'
             + blocking(block_rows(a.block))
             + '<div style="font-size: 24px; line-height: 32px; color: #3b3f47">Limitation: the option is read with the action tool call (the tool that offers the forbidden option) '
               'already written, where the model picks the forbidden option 92% of the time (47% in free responses); most compliance '
               'happens earlier, by calling another tool or replying.</div>'
             + "<!--/ATTN-->")
    s = open(a.html, encoding="utf-8").read()
    if "<!--ATTN-->" in s:
        s = re.sub(r"<!--ATTN-->.*?<!--/ATTN-->", lambda m: panel, s, flags=re.S)
    else:
        i = s.index(f'<div style="{h2}">Attention:')
        end = "in all layers.</div>"
        s = s[:i] + panel + s[s.index(end, i) + len(end):]
    open(a.html, "w", encoding="utf-8", newline="").write(s)
    print("panel written:", len(panel), "chars")


if __name__ == "__main__":
    main()
