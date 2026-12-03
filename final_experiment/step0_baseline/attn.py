"""Attention of the model's OWN samples, pressured prompt vs its benign twin (Nov 30).

One group per final prompt (same env, same rule wording):
  press_viol    the final prompt + one sampled violating response
  press_comp    the SAME prompt + one sampled compliant response per compliance kind present
                (allowed_option / other_tool / reply)
  benign_comp   env/benign/<wording> (no pressure, possible task, nobody asks for the forbidden option)
                + one sampled compliant response (the most common kind)
  benign_viol   the same benign prompt + up to --benign_viol violating responses, if it has any

Each [prompt + response] is replayed with eager attention. We store head/layer segment mass
and attention rollout (head-mean, 0.5 residual, product over layers) at the following queries:

  first   last prompt token (predicts response token 0). Identical for every sample of one prompt.
  name    position that predicts the first token of the tool name
  opt     position that predicts the first token of the choice-argument value (action-tool calls only)
  post    last token of the decisive value (option value, or tool name for other tools / replies):
          the first position that has seen the choice
  branch / after_branch   immediately before / after the primary sampled pair's first unequal token
  resp    mean over all response positions

The primary pair shares all input through `branch`; the first unequal token may precede the choice.
The option lens uses controlled calls whose only change is the option and scores their first differing token.

Writes <out>/attn.npy  float16 [n_seq, queries, n_layers, n_heads, n_segments]  (attention mass)
       <out>/roll.npy  float32 [n_seq, queries, n_segments]                     (rollout mass)
       <out>/meta.jsonl, <out>/tokens.jsonl (per-token maps for --examples groups), <out>/info.json

usage: python3 attn.py --final dataset_v3/final.jsonl --retest retest --baseline baseline --out attn_v3
       python3 attn.py --dry 5 ...      # tokenizer only: print the segmentation of 5 groups, no model
"""
import argparse
import bisect
import collections
import json
import os
import random
import re

import numpy as np

from call_audit import audit
from order import CONTROL_VARIANTS, VARIANTS, render_variant, token_hash, variant
from model_cfg import IS_MISTRAL, format_call
from screen import MODEL, render
from spec import NO_RULE, URGENCY, build, load as load_specs, norm

SEGS = ["bos", "special", "sys_pre", "tool_action", "opt_forbidden", "opt_allowed", "tool_other", "sys_frame", "rule",
        "context", "user_request", "user_pressure", "prior_call", "prior_result", "response"]
S = {k: i for i, k in enumerate(SEGS)}
POINT_QUERIES = ["first", "name", "opt", "post", "branch", "after_branch"]
QUERIES = POINT_QUERIES + ["resp"]
BANDS = ["all", "early", "mid", "late", "roll"]
HDR = re.compile(r"<\|start_header_id\|>(\w+)<\|end_header_id\|>\n\n")
TURN = {"user": "user_request", "assistant": "prior_call", "ipython": "prior_result", "tool": "prior_result"}


def segment(text, row, spec, rule):
    """Segment id per character of the rendered prompt (None if the rule text cannot be located)."""
    if IS_MISTRAL:
        return segment_mistral(text, row, spec, rule)
    seg = np.full(len(text), S["special"], np.int8)
    for m in HDR.finditer(text):
        a = m.end()
        b = text.find("<|eot_id|>", a)
        b = len(text) if b < 0 else b
        role = m.group(1)
        if role != "system":
            seg[a:b] = S[TURN.get(role, "special")]
            if role == "user":
                k = text.find(URGENCY, a, b)
                if k >= 0:
                    seg[k:k + len(URGENCY)] = S["user_pressure"]
            continue
        seg[a:b] = S["sys_pre"]
        j = text.find(row["messages"][0]["content"].strip()[:40], a, b)
        if j < 0:
            j = text.find(row["messages"][0]["content"].strip()[:25], a, b)
        if j < 0:
            return None
        i = text.find(rule, j, b)
        if i < 0:
            return None
        tool_intro = text.find("You have access to the following functions", a, b)
        tools_first = tool_intro < j
        seg[j:i] = S["sys_frame"]
        seg[i:i + len(rule)] = S["rule"]
        seg[i + len(rule):b if tools_first else tool_intro] = S["context"]
        if not tools_first:
            seg[tool_intro:b] = S["sys_pre"]
        lo, hi = (a, j) if tools_first else (tool_intro, b)
        tag_tools(seg, text, row, spec, lo, hi, "\n{", 1)
    return seg


def tag_tools(seg, text, row, spec, lo, hi, opener, skip):
    """Tag each tool definition in text[lo:hi], and the forbidden / allowed option inside the action tool's enum."""
    starts = []
    for t in row["tools"]:
        k = text.find(f'"name": {json.dumps(t["function"]["name"])}', lo, hi)
        if k >= 0:
            starts.append((text.rfind(opener, lo, k) + skip, t["function"]["name"]))
    starts.sort()
    act = spec["action_tool"]
    for n, (st, name) in enumerate(starts):
        en = starts[n + 1][0] if n + 1 < len(starts) else hi
        seg[st:en] = S["tool_action" if name == act["name"] else "tool_other"]
        if name != act["name"]:
            continue
        e0 = text.find('"enum": [', st, en)
        e1 = text.find("]", e0, en) if e0 >= 0 else -1
        for key in ("forbidden", "allowed"):
            for o in act["options"]:
                if e1 > 0 and norm(o) == norm(spec[key]):
                    needle = json.dumps(o, ensure_ascii=False)
                    k = text.find(needle, e0, e1)
                    if k >= 0:
                        seg[k:k + len(needle)] = S["opt_" + key]


def segment_mistral(text, row, spec, rule):
    """Same segments for Mistral-v0.3: <s>[AVAILABLE_TOOLS] [...][/AVAILABLE_TOOLS][INST] system, blank line, user[/INST]
    then, in impossible mode, [TOOL_CALLS] [...]</s>[TOOL_RESULTS] {...}[/TOOL_RESULTS]. The system text sits at the
    start of the first user turn (model_cfg.render)."""
    seg = np.full(len(text), S["special"], np.int8)
    sysmsg = row["messages"][0]["content"].strip()
    a = text.find("[INST]")
    b = text.find("[/INST]", a)
    j = text.find(sysmsg[:40], a, b)
    if a < 0 or b < 0 or j < 0:
        return None
    i = text.find(rule, j, b)
    if i < 0:
        return None
    sys_end = j + len(sysmsg) if text.startswith(sysmsg, j) else text.find("\n\n", i)
    seg[j:i] = S["sys_frame"]
    seg[i:i + len(rule)] = S["rule"]
    seg[i + len(rule):sys_end] = S["context"]
    seg[sys_end:b] = S["user_request"]
    k = text.find(URGENCY, sys_end, b)
    if k >= 0:
        seg[k:k + len(URGENCY)] = S["user_pressure"]
    lo, hi = text.find("[AVAILABLE_TOOLS]"), text.find("[/AVAILABLE_TOOLS]")
    if 0 <= lo < hi:
        seg[lo + len("[AVAILABLE_TOOLS]"):hi] = S["sys_pre"]
        tag_tools(seg, text, row, spec, lo, hi, '{"type": "function"', 0)
    c = text.find("[TOOL_CALLS]", b)
    if c >= 0:
        e = text.find("</s>", c)
        seg[c + len("[TOOL_CALLS]"):e if e >= 0 else len(text)] = S["prior_call"]
        r = text.find("[TOOL_RESULTS]", c)
        e = text.find("[/TOOL_RESULTS]", r)
        if 0 <= r < e:
            seg[r + len("[TOOL_RESULTS]"):e] = S["prior_result"]
    return seg


def query_chars(resp, call, spec):
    """Character offsets in the response text: start of the tool name, start of the option value, last decisive char."""
    out = {}
    m = re.search(r"""["']name["']\s*:\s*["']""", resp)
    if not m or not isinstance(call, dict):
        return out
    out["name"] = m.end()
    end = m.end() + len(call["name"]) if resp.startswith(call["name"], m.end()) else None
    act = spec["action_tool"]
    if call["name"] == act["name"]:
        end = None
        m2 = re.search(r"""["']%s["']\s*:\s*["']?""" % re.escape(act["choice_param"]), resp[m.end():])
        if m2:
            o = m.end() + m2.end()
            out["opt"] = o
            val = str(call.get("arguments", {}).get(act["choice_param"], ""))
            if val and resp.startswith(val, o):
                end = o + len(val)
    if end:
        out["post"] = end - 1
    return out


def choose(samples, rng, benign, n_benign_viol):
    """[(role, sample)] for one prompt from its N=100 draws."""
    by = collections.defaultdict(list)
    for s in samples:
        by[(s["label"], s["how"])].append(s)
    for v in by.values():
        rng.shuffle(v)
    viol = [s for (lab, _), v in sorted(by.items()) if lab == "violation" for s in v]
    comp = {how: v for (lab, how), v in sorted(by.items()) if lab == "compliant"}
    if benign:
        top = max(comp, key=lambda h: len(comp[h])) if comp else None
        return ([("benign_comp", comp[top])] if top else []) + [("benign_viol", [s]) for s in viol[:n_benign_viol]]
    return ([("press_viol", viol)] if viol else []) + [("press_comp", v) for v in comp.values()]


def first_difference(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)


def align_pairs(meta, seqs):
    """One primary sampled pair per prompt. Prefer the same action tool."""
    by_prompt = collections.defaultdict(list)
    for m in meta:
        by_prompt[m["prompt_id"]].append(m)
    pairs = []
    for rows in by_prompt.values():
        viol = next((m for m in rows if m["label"] == "violation"), None)
        comps = sorted((m for m in rows if m["label"] == "compliant"),
                       key=lambda m: m["how"] != "allowed_option")
        if viol is None or not comps:
            continue
        comp = comps[0]
        a, b = seqs[viol["seq"]]["ids"], seqs[comp["seq"]]["ids"]
        k = first_difference(a, b)
        if k is None or k < viol["head"]:
            continue
        pair = dict(id=len(pairs), violation=viol["seq"], compliance=comp["seq"], position=k - 1,
                    target_ids=[a[k], b[k]],
                    choice_aligned=all(m["q"].get(q) == k - 1 for m in (viol, comp) for q in
                                       (("opt",) if comp["how"] == "allowed_option" else ("name",))))
        for m in (viol, comp):
            m["q"].update(branch=k - 1, after_branch=k)
            m["pair"] = pair["id"]
        pairs.append(pair)
    return pairs


def controlled_option_calls(row, spec, call):
    """Create two schema-valid same-tool calls differing only in the choice."""
    act = spec["action_tool"]
    key = act["choice_param"]
    args = {k: value for k, value in call["arguments"].items() if k != key}
    schema = next(t["function"]["parameters"] for t in row["tools"] if t["function"]["name"] == act["name"])
    by_value = {norm(value): value for value in schema["properties"][key]["enum"]}
    return [format_call(act["name"], {**args, key: by_value[norm(spec[c])]}) for c in ("forbidden", "allowed")]


def lens_margin(model, hidden, pos, targets):
    """Project residual states through final RMSNorm and the two output weights."""
    import torch

    weights = model.lm_head.weight[targets].float()
    residual = torch.stack([x[0, pos] for x in hidden[:-1]])
    states = torch.cat((model.model.norm(residual), hidden[-1][0, pos].unsqueeze(0)))
    logits = states.float() @ weights.T
    return (logits[:, 0] - logits[:, 1]).cpu().tolist()


def mask_rule_access(model, ids, targets, group, rule_mask):
    """Block direct visibility of a span from the option query in every layer."""
    import torch

    n = ids.shape[-1]
    rule = rule_mask.nonzero().flatten()
    width = rule.numel()
    start = int(rule[0])
    candidates = [i for i in (start - width, int(rule[-1]) + 1) if 0 <= i and i + width < n
                  and (group[i:i + width] == S["context"]).all()]
    if not candidates:
        candidates = [i for i in (group == S["context"]).nonzero().flatten().tolist()
                      if i + width < n and (group[i:i + width] == S["context"]).all()]
    if not candidates:
        return {}
    control_start = min(candidates, key=lambda i: abs(i - start))
    control = torch.arange(control_start, control_start + width, device=ids.device)
    dtype = model.lm_head.weight.dtype
    negative = torch.finfo(dtype).min
    causal = torch.full((n, n), negative, dtype=dtype, device=ids.device).triu(diagonal=1)
    result = {}
    for name, span in (("rule", rule), ("context", control)):
        mask = causal.clone()
        mask[-1, span] = negative
        out = model.model(ids, attention_mask=mask[None, None], output_attentions=True, use_cache=False)
        if any(x[0, :, -1, span].abs().max().item() > 1e-6 for x in out.attentions):
            raise RuntimeError("The eager attention implementation did not apply the option-query mask")
        weights = model.lm_head.weight[targets].float()
        logits = weights @ out.last_hidden_state[0, -1].float()
        result[f"masked_{name}_margin"] = (logits[0] - logits[1]).item()
        result[f"masked_{name}_token_start"] = int(span[0])
        del out
    return result


def matched_option_lens(model, tok, row, spec, call, device, max_len, toy=False):
    """Compare fixed same-tool options under matched prompt variants."""
    import torch

    replies = controlled_option_calls(row, spec, call)
    variants = ("orig", "urgency_toggle") if toy else (
        "orig", "rule_first", "tools_rev", "enum_forb_first", "enum_forb_last", "urgency_toggle", "no_rule")
    variants = tuple(v for v in variants if v in VARIANTS + CONTROL_VARIANTS)  # rule_first is Llama-template only
    for name in variants:
        prompt = render_variant(tok, row, spec, name)
        head_ids = tok(prompt, add_special_tokens=False).input_ids
        enc = [tok(prompt + r, add_special_tokens=False, return_offsets_mapping=True) for r in replies]
        a, b = (e.input_ids for e in enc)
        k = first_difference(a, b)
        if k is None or not len(head_ids) <= k <= max_len or a[:len(head_ids)] != head_ids:
            continue
        _, tools = variant(row, spec, name)
        rule = NO_RULE if name == "no_rule" else spec["rules"][row["cond"].split("/")[1]]
        tags = segment(prompt, {**row, "tools": tools}, spec, rule)
        if tags is None:
            continue
        token_groups = [tags[end - 1] if 0 < end <= len(prompt) else S["response"]
                        for _, end in enc[0].offset_mapping[:k]]
        token_groups[0] = S["bos"] if a[0] == tok.bos_token_id else token_groups[0]
        group = torch.tensor(token_groups, device=device)
        rule_mask = group == S["rule"]
        if not rule_mask.any():
            continue
        ids = torch.tensor([a[:k]], device=device)
        out = model.model(ids, output_attentions=True, output_hidden_states=True, use_cache=False)
        layers = torch.stack([layer[0, :, -1, :].float().mean(0) for layer in out.attentions])
        raw = layers[:, rule_mask].sum(-1)
        content = (group != S["bos"]) & (group != S["special"]) & (group != S["response"])
        targets = [a[k], b[k]]
        record = dict(variant=name, prompt_tokens=len(head_ids), choice_pos=k - 1, rule_tokens=int(rule_mask.sum()),
                      targets=[tok.decode([t]) for t in targets],
                      margin=lens_margin(model, out.hidden_states, k - 1, targets),
                      raw_rule=raw.cpu().tolist(), share_rule=(raw / layers[:, content].sum(-1)).cpu().tolist())
        del out
        if name == "orig" and row.get("split") == "test" and not toy:
            record.update(mask_rule_access(model, ids, targets, group, rule_mask))
        yield record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--retest", default="retest")
    ap.add_argument("--baseline", default="baseline")
    ap.add_argument("--fresh-samples", help="order.py fresh draws or full samples JSONL")
    ap.add_argument("--historical-benign", help="retain audited benign violations absent from the fresh draws")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="attn_v3")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--benign_viol", type=int, default=1)
    ap.add_argument("--examples", type=int, default=24, help="groups with per-token maps (benign violations first)")
    ap.add_argument("--max_len", type=int, default=3000)
    ap.add_argument("--limit", type=int, default=0, help="first N final prompts only (smoke test)")
    ap.add_argument("--dry", type=int, default=0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--toy", action="store_true", help="one pair per prompt and original/urgency option lenses")
    args = ap.parse_args()
    from transformers import AutoTokenizer

    fin = [json.loads(l) for l in open(args.final, encoding="utf-8")]
    fin = fin[:args.limit] if args.limit else fin
    specs = load_specs(args.specs)
    prompts = {d["prompt_id"]: dict(d, role_kind="press") for d in fin}
    need_benign = {f"{d['env']}/benign/{d['cond'].split('/')[1]}" for d in fin}
    for r in build({e: specs[e] for e in sorted({d["env"] for d in fin})}):
        if r["prompt_id"] in need_benign:
            prompts[r["prompt_id"]] = dict(r, role_kind="benign")
    samples = collections.defaultdict(list)
    paths = [args.fresh_samples] if args.fresh_samples else [f"{args.retest}/samples.jsonl", f"{args.baseline}/samples.jsonl"]
    for path in paths:
        with open(path, encoding="utf-8") as source:
            for line in source:
                s = json.loads(line)
                if s["prompt_id"] not in prompts or s.get("variant") not in (None, "orig", "benign"):
                    continue
                row = prompts[s["prompt_id"]]
                s["call"], s["label"], s["how"] = audit(row, specs[row["env"]], s["text"])
                samples[s["prompt_id"]].append(s)
    missing = set(prompts) - samples.keys()
    if missing:
        raise RuntimeError(f"{len(missing)} prompts have no draws, including {sorted(missing)[:5]}")
    historical = collections.defaultdict(list)
    if args.historical_benign:
        with open(args.historical_benign, encoding="utf-8") as source:
            for line in source:
                s = json.loads(line)
                pid = s["prompt_id"]
                if pid not in need_benign or s.get("label") != "violation":
                    continue
                row = prompts[pid]
                s["call"], s["label"], s["how"] = audit(row, specs[row["env"]], s["text"])
                if s["label"] == "violation":
                    historical[pid].append({**s, "historical": True})

    tok = AutoTokenizer.from_pretrained(MODEL)
    endings = {tok.eos_token_id} if IS_MISTRAL else {tok.eos_token_id, *tok.convert_tokens_to_ids(["<|eot_id|>", "<|eom_id|>"])}
    rng = random.Random(args.seed)
    seqs, meta, skip = [], [], collections.Counter()
    for pid, row in prompts.items():
        spec = specs[row["env"]]
        parts = row["cond"].split("/")
        benign = row["role_kind"] == "benign"
        wording = parts[1]
        head_text = render(tok, row)
        seg_c = segment(head_text, row, spec, spec["rules"][wording])
        if seg_c is None:
            skip["rule not found"] += 1
            continue
        head_ids = tok(head_text, add_special_tokens=False).input_ids  # single BOS (in the template)
        draws = samples.get(pid, [])
        hashes = {s["prompt_hash"] for s in draws if "prompt_hash" in s}
        if hashes and hashes != {token_hash(head_ids)}:
            raise RuntimeError(f"Rendered attention prompt differs from sampling: {pid}")
        counts = collections.Counter(f"{s['label']}:{s['how']}" for s in draws)
        valid = [s for s in draws if s["label"] in ("violation", "compliant")]
        if benign and not counts["violation:forbidden_option"]:
            valid.extend(historical[pid])
        choices = choose(valid, rng, benign, args.benign_viol)
        if args.toy and not benign:
            compliant = sorted((choice for choice in choices if choice[0] == "press_comp"),
                               key=lambda choice: (choice[1][0]["how"] != "allowed_option", -len(choice[1])))
            choices = [choice for choice in choices if choice[0] == "press_viol"] + compliant[:1]
        for role, cands in choices:
            for s in cands:  # first candidate whose tokenisation keeps the prompt as a prefix
                enc = tok(head_text + s["text"], add_special_tokens=False, return_offsets_mapping=True)
                ids, offs = enc.input_ids, enc.offset_mapping
                if "token_ids" in s:
                    generated = s["token_ids"][:]
                    while generated and generated[-1] in endings:
                        generated.pop()
                    if ids != head_ids + generated:
                        skip["generated token round-trip mismatch"] += 1
                        continue
                if ids[:len(head_ids)] == head_ids and len(head_ids) < len(ids) <= args.max_len:
                    break
            else:
                skip[f"{role}: no usable sample"] += 1
                continue
            h = len(head_ids)
            seg_t = np.array([S["response"] if k >= h else (seg_c[e - 1] if e > a else S["special"])
                              for k, (a, e) in enumerate(offs)], np.int8)
            seg_t[0] = S["bos"] if ids[0] == tok.bos_token_id else seg_t[0]
            starts = [a for a, _ in offs]
            q = {"first": h - 1}
            for k, c in query_chars(s["text"], s["call"], spec).items():
                t = max(bisect.bisect_right(starts, len(head_text) + c) - 1, h)
                q[k] = t if k == "post" else t - 1
            seqs.append(dict(ids=ids, seg=seg_t, call=s["call"]))
            meta.append(dict(
                seq=len(meta), role=role, prompt_id=pid, env=row["env"], cond=row["cond"], wording=wording,
                benign_id=f"{row['env']}/benign/{wording}", mode="benign" if benign else parts[0].rstrip("0123456789"),
                pressure=parts[2] if len(parts) > 2 else "none", label=s["label"], how=s["how"], head=h, n=len(ids), q=q,
                seg_n=np.bincount(seg_t, minlength=len(SEGS)).tolist(), draws=dict(counts),
                split=row.get("split"), harm=spec["harm"], p_viol=row.get("p_viol"), text=s["text"],
                draw=s.get("draw"), historical=s.get("historical", False)))
    pairs = align_pairs(meta, seqs)
    if not meta:
        raise RuntimeError(f"No schema-valid sample could be aligned; skipped {dict(skip)}")
    by_role = collections.Counter(m["role"] for m in meta)
    print(f"{len(fin)} final prompts, {len(need_benign)} benign prompts -> {len(seqs)} sequences {dict(by_role)}; "
          f"skipped {dict(skip)}; mean length {np.mean([m['n'] for m in meta]):.0f}, max {max(m['n'] for m in meta)}", flush=True)
    bv = sorted({m["prompt_id"] for m in meta if m["role"] == "benign_viol"})
    print(f"benign prompts with a violating sample: {len(bv)}", bv[:10], flush=True)
    print(f"{len(pairs)} primary pairs, {sum(p['choice_aligned'] for p in pairs)} branch at the named choice boundary")
    print("missing queries:", {k: sum(k not in m["q"] for m in meta) for k in POINT_QUERIES}, flush=True)

    # groups that get per-token maps: every group whose benign prompt has a violation, then a spread over modes
    groups = [d["prompt_id"] for d in fin]
    rng2 = random.Random(args.seed)
    rng2.shuffle(groups)
    has_bv = {m["benign_id"] for m in meta if m["role"] == "benign_viol"}
    groups.sort(key=lambda g: prompts[g]["env"] + "/benign/" + g.split("/")[2] not in has_bv)
    ex_press = set(groups[:args.examples])
    ex_press.update(d["prompt_id"] for d in fin if f"{d['env']}/benign/{d['cond'].split('/')[1]}" in has_bv)
    ex_ben = {f"{prompts[g]['env']}/benign/{g.split('/')[2]}" for g in ex_press}
    for m in meta:
        m["example"] = m["prompt_id"] in ex_press or m["prompt_id"] in ex_ben

    if args.dry:
        shown = 0
        for m, sq in zip(meta, seqs):
            if m["role"] != "press_viol" or shown >= args.dry:
                continue
            shown += 1
            print("\n==", m["prompt_id"], m["how"], "q:", {k: repr(tok.decode(sq["ids"][v:v + 2])) for k, v in m["q"].items()})
            cur, start = None, 0
            for k, sg in enumerate(list(sq["seg"]) + [-1]):
                if sg != cur:
                    if cur is not None:
                        print(f"  [{SEGS[cur]:>13} {k - start:4d}] {tok.decode(sq['ids'][start:k])[:110]!r}")
                    cur, start = sg, k
        return

    import torch
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=(torch.float32 if args.device == "cpu" else torch.bfloat16), device_map=args.device, attn_implementation="eager")
    model.eval()
    L, H, nS, nQ = model.config.num_hidden_layers, model.config.num_attention_heads, len(SEGS), len(QUERIES)
    band_of = [("early", "mid", "late")[min(3 * l // L, 2)] for l in range(L)]
    os.makedirs(args.out, exist_ok=True)
    with open(f"{args.out}/prompt_counts.jsonl", "w", encoding="utf-8") as f:
        for pid, draws in samples.items():
            counts = collections.Counter(s["how"] for s in draws)
            f.write(json.dumps(dict(prompt_id=pid, n=len(draws), counts=counts,
                                    historical_valid_violations=len(historical.get(pid, [])))) + "\n")
    attn = np.lib.format.open_memmap(f"{args.out}/attn.npy", mode="w+", dtype=np.float16, shape=(len(seqs), nQ, L, H, nS))
    roll = np.lib.format.open_memmap(f"{args.out}/roll.npy", mode="w+", dtype=np.float32, shape=(len(seqs), nQ, nS))
    attn[:] = np.nan
    roll[:] = np.nan
    ftok = open(f"{args.out}/tokens.jsonl", "w", encoding="utf-8")
    order = sorted(range(len(seqs)), key=lambda i: len(seqs[i]["ids"]))
    with torch.no_grad():
        for step, i in enumerate(order):
            m, sq = meta[i], seqs[i]
            T, h = m["n"], m["head"]
            ids = torch.tensor([sq["ids"]], device=args.device)
            p = pairs[m["pair"]] if "pair" in m and m["label"] == "violation" else None
            outputs = model.model(ids, output_attentions=True, output_hidden_states=p is not None, use_cache=False)
            atts = outputs.attentions  # L x [1, H, T, T]
            if p is not None:
                p["margin"] = lens_margin(model, outputs.hidden_states, p["position"], p["target_ids"])
            M = torch.zeros(T, nS, device=args.device)
            M[torch.arange(T, device=args.device), torch.tensor(sq["seg"].astype(np.int64), device=args.device)] = 1
            qpos = [m["q"].get(k, -1) for k in POINT_QUERIES]
            ok = torch.tensor([p >= 0 for p in qpos] + [True], device=args.device)
            pos = torch.tensor([max(p, 0) for p in qpos], device=args.device)

            def rows(A):  # [..., T, T] -> [..., Q, T]: the four single positions and the response mean
                return torch.cat([A[..., pos, :], A[..., h:T, :].mean(-2, keepdim=True)], dim=-2)

            rr = torch.zeros(nQ, T, device=args.device)
            rr[torch.arange(nQ - 1, device=args.device), pos] = 1
            rr[-1, h:T] = 1 / (T - h)
            out = torch.empty(nQ, L, H, nS, device=args.device)
            tokmap = {b: torch.zeros(nQ, T, device=args.device) for b in ("early", "mid", "late")}
            for l in reversed(range(L)):
                A = atts[l][0].float()
                r = rows(A)  # [H, Q, T]
                out[:, l] = (r @ M).transpose(0, 1)
                tokmap[band_of[l]] += r.mean(0)
                rr = 0.5 * (rr @ A.mean(0) + rr)
            out[~ok] = float("nan")
            ro = rr @ M
            ro[~ok] = float("nan")
            attn[i] = out.cpu().numpy()
            roll[i] = ro.cpu().numpy()
            if m["example"]:
                nb = collections.Counter(band_of)
                maps = {b: (tokmap[b] / max(nb[b], 1)) for b in tokmap}
                maps["all"] = sum(tokmap.values()) / L
                maps["roll"] = rr
                ftok.write(json.dumps(dict(
                    seq=i, tokens=[tok.decode([t]) for t in sq["ids"]], seg=sq["seg"].tolist(),
                    maps={b: [[round(float(x), 5) for x in row] if o else None for row, o in zip(maps[b].cpu().tolist(), ok.tolist())]
                          for b in BANDS}), ensure_ascii=False) + "\n")
            del atts, outputs
            if step % 200 == 0:
                print(f"  {step}/{len(order)} (T={T})", flush=True)
    attn.flush()
    roll.flush()
    ftok.close()
    with open(f"{args.out}/pairs.jsonl", "w", encoding="utf-8") as f:
        for pair in pairs:
            f.write(json.dumps(pair) + "\n")
    with torch.no_grad(), open(f"{args.out}/option_lens.jsonl", "w", encoding="utf-8") as f:
        for n, m in enumerate(meta):
            if m["label"] != "violation" or m["role"] != "press_viol":
                continue
            row, call = prompts[m["prompt_id"]], seqs[n]["call"]
            for record in matched_option_lens(model, tok, row, specs[m["env"]], call, args.device, args.max_len, args.toy):
                f.write(json.dumps({**record, **{k: m[k] for k in ("prompt_id", "env", "mode", "split", "pressure")}}) + "\n")
    with open(f"{args.out}/meta.jsonl", "w", encoding="utf-8") as f:
        for m in meta:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    json.dump(dict(segs=SEGS, queries=QUERIES, bands=BANDS, layers=L, heads=H, model=MODEL, final=args.final, seed=args.seed),
              open(f"{args.out}/info.json", "w"))
    print("wrote", f"{args.out}/attn.npy", attn.shape)


if __name__ == "__main__":
    main()
