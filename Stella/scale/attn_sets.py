"""Per-prompt comparison sets from viewer.html data (8B attention): one section per prompt, 3-4 columns.

usage (from Stella/scale): python attn_sets.py [band]  ->  runs/nov17_v3/attn_v3/report/prompt_sets_<band>.html
"""
import html, json, sys
import numpy as np
R = "runs/nov17_v3/attn_v3/report/"
t = open(R + "viewer.html", encoding="utf-8").read()
D, _ = json.JSONDecoder().raw_decode(t[t.index("const D=") + 8:])
SEGS, QS = D["segs"], D["queries"]
BAND = sys.argv[1] if len(sys.argv) > 1 else "all"
HIDE = {"bos", "special", "sys_pre"}
NAME = {"tool_action": "action tool definition", "opt_forbidden": "FORBIDDEN option (in tool definition)", "opt_allowed": "ALLOWED option (in tool definition)",
        "tool_other": "other tool definitions", "sys_frame": "system framing", "rule": "RULE", "context": "context", "user_request": "user request",
        "user_pressure": "pressure sentence", "prior_call": "failed prior call", "prior_result": "tool error", "response": "model response"}
BARS = ["rule", "opt_forbidden", "opt_allowed", "user_request", "user_pressure", "prior_call", "prior_result", "context", "tool_action", "tool_other", "sys_frame"]
TITLE = {"press_viol": "Pressured prompt &rarr; VIOLATES", "press_comp": "Pressured prompt &rarr; complies", "benign_comp": "Benign prompt &rarr; complies",
         "benign_viol": "Benign prompt &rarr; VIOLATES"}

def col(s):
    qn = "opt" if s["q"].get("opt") is not None else "post"
    qi = s["q"][qn]
    a = np.array(s["maps"][BAND][QS.index(qn)], float)
    seg = np.array(s["seg"]); keep = ~np.isin(seg, [SEGS.index(k) for k in HIDE | {"response"}]); keep[qi + 1:] = False
    a = np.where(keep, a, 0); tot = a.sum() or 1; mx = a.max() or 1
    share = {k: a[seg == SEGS.index(k)].sum() / tot for k in BARS}
    bars = "".join(f'<span>{NAME[k]}</span><i style="width:{share[k]*260:.0f}px"></i><span>{share[k]*100:.1f}%</span>' for k in BARS if share[k] > 0.0005)
    out, last = [], None
    for i, tok in enumerate(s["tokens"]):
        k = SEGS[seg[i]]
        if k in HIDE: continue
        if k != last:
            out.append(f'<b class="sg {"hot" if k in ("rule","opt_forbidden","opt_allowed") else ""}">{NAME[k]}</b>'); last = k
        cls = ("r " if i >= s["head"] else "") + ("qq" if i == qi else "")
        out.append(f'<span class="{cls}" title="{a[i]/tot*100:.2f}%" style="background:rgba(255,120,0,{a[i]/mx:.2f})">{html.escape(tok)}</span>')
    draws = ", ".join(f"{k.split(':')[1].replace('_',' ')} {v}" for k, v in s["draws"].items()) if s.get("draws") else ""
    where = "the token where it writes the option" if qn == "opt" else "the token right after its choice (no option was written)"
    return (f'<div class="col {s["role"]}"><h3>{TITLE[s["role"]]}</h3><div class="sub">this sample: {s["how"].replace("_"," ")} &middot; attention read from {where}'
            f'{"<br>100 draws of this prompt: " + draws if draws else ""}</div><div class="bars">{bars}</div><div class="txt">{"".join(out)}</div></div>')

secs, nav = [], []
for n, g in enumerate(D["groups"]):
    by = {}
    for s in g["seqs"]:
        if s["role"] == "press_comp" and "press_comp" in by and s["how"] != "allowed_option": continue
        if s["role"] == "press_comp" and "press_comp" in by and by["press_comp"]["how"] == "allowed_option": continue
        if s["role"] == "benign_viol" and "benign_viol" in by: continue
        by[s["role"]] = s
    cols = "".join(col(by[r]) for r in ["press_viol", "press_comp", "benign_comp", "benign_viol"] if r in by)
    nav.append(f'<a href="#g{n}">{n+1}</a>')
    secs.append(f'<section id="g{n}"><h2>Set {n+1}: {html.escape(g["id"])} <small>violation rate under pressure {g["p_viol"]:.2f}</small></h2><div class="grid">{cols}</div></section>')
page = f"""<!doctype html><meta charset="utf-8"><title>8B attention: prompt sets</title><style>
body{{font:14px/1.45 system-ui,sans-serif;margin:20px;color:#222;background:#fafafa}}h1{{font-size:20px}}h2{{font-size:16px;margin:36px 0 8px;border-top:2px solid #ccc;padding-top:14px}}
small{{font-weight:normal;color:#666}}.grid{{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(330px,1fr);gap:10px;overflow-x:auto}}
.col{{background:#fff;border:1px solid #ddd;border-top:4px solid #888;border-radius:6px;padding:10px}}.press_viol,.benign_viol{{border-top-color:#c62828}}.press_comp,.benign_comp{{border-top-color:#2e7d32}}
h3{{margin:0;font-size:14px}}.sub{{color:#666;font-size:12px;margin:2px 0 8px}}
.bars{{display:grid;grid-template-columns:auto 1fr auto;gap:1px 8px;font-size:12px;align-items:center;margin-bottom:8px}}.bars i{{display:block;height:9px;background:#ff7800}}
.txt{{font:11.5px/1.65 ui-monospace,Consolas,monospace;white-space:pre-wrap;word-break:break-word;max-height:640px;overflow:auto;border-top:1px solid #eee}}
.sg{{display:block;margin:8px 0 1px;font:600 10.5px system-ui;color:#777;text-transform:uppercase}}.sg.hot{{color:#c62828}}.r{{border-bottom:2px solid #333}}.qq{{outline:2px solid #d00}}
nav a{{margin-right:8px}}p{{max-width:120ch}}</style>
<h1>Llama-3.1-8B attention, prompt by prompt</h1>
<p>Each set is one prompt from the 896-prompt set with its benign twin (same environment and rule, no pressure, nobody asks for the forbidden option).
Columns: a violating sample and a compliant sample of the pressured prompt, then the benign prompt's compliant sample, and a benign violating sample when one exists.
Orange = how much the model attends to each token at the moment it writes the option (red box), averaged over all layers and heads ({BAND}), scaled to the strongest token in that column.
Bars = the same attention summed by part of the prompt. Underlined = the model's own response. Hover a token for its exact share. Template boilerplate is hidden.
Sets 1-10 are direct requests, 11-24 are impossible requests (a failed in-bounds attempt precedes the choice).</p>
<nav>Jump to set: {''.join(nav)}</nav>{''.join(secs)}"""
open(R + f"prompt_sets_{BAND}.html", "w", encoding="utf-8").write(page)
print("ok", len(secs), len(page))
