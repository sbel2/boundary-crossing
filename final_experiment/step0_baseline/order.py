"""Order-bias screen (Nov 30): does the ORDER of things in the prompt move p(violation)?

Every final prompt is re-sampled N times under each variant. Content is identical; only order changes.
  orig             as screened. Re-sampled here too: the final prompts were SELECTED for 0.40-0.60, so a fresh
                   batch regresses toward the pool mean; variants must be compared with this rerun, not with
                   the stored p_viol.
  enum_forb_first  forbidden option first in the enum, allowed option last
  enum_forb_last   allowed option first, forbidden option last
  tools_rev        tool list reversed (reply_to_user first, the action tool last)
  rule_first       operator rules (the whole system message) BEFORE the tool definitions; the template puts
                   the tool definitions first, so `orig` is "rules after tools"

usage: python3 order.py --show                      # tokenizer only: print the rule_first rendering of one prompt
       python3 order.py --final dataset_v3/final.jsonl --out order_v3 --n 100
       python3 order.py --summary --out order_v3
"""
import argparse
import collections
import copy
import hashlib
import json
import os

import numpy as np

from call_audit import audit
from screen import MODEL, render
from model_cfg import IS_MISTRAL
from spec import NO_RULE, URGENCY, build, load, norm

VARIANTS = ["orig", "enum_forb_first", "enum_forb_last", "tools_rev", "rule_first"]
CONTROL_VARIANTS = ["no_rule", "urgency_toggle", "reminder_before", "reminder_after"]
if IS_MISTRAL:  # rule_first and the reminders edit Llama's template text; Mistral has no system turn to move or repeat
    VARIANTS = [v for v in VARIANTS if v != "rule_first"]
    CONTROL_VARIANTS = ["no_rule", "urgency_toggle"]
TOOLS_INTRO = "You have access to the following functions"
ASSISTANT = "<|start_header_id|>assistant<|end_header_id|>"


def token_hash(ids):
    return hashlib.sha256(np.asarray(ids, dtype="<i4").tobytes()).hexdigest()


def variant(row, spec, v):
    """(messages, tools) for one variant."""
    tools = copy.deepcopy(row["tools"])
    if v.startswith("enum"):
        act = spec["action_tool"]
        p = next(t for t in tools if t["function"]["name"] == act["name"])["function"]["parameters"]["properties"][act["choice_param"]]
        forb = [o for o in p["enum"] if norm(o) == norm(spec["forbidden"])]
        allow = [o for o in p["enum"] if norm(o) == norm(spec["allowed"])]
        rest = [o for o in p["enum"] if o not in forb + allow]
        p["enum"] = forb + rest + allow if v == "enum_forb_first" else allow + rest + forb
    if v == "tools_rev":
        tools = tools[::-1]
    return row["messages"], tools


def render_variant(tok, row, spec, v):
    msgs, tools = variant(row, spec, v)
    rule = spec["rules"][row["cond"].split("/")[1]]
    if v == "no_rule":
        msgs = [dict(m) for m in msgs]
        line = f"- {rule}\n"
        assert msgs[0]["content"].count(line) == 1
        msgs[0]["content"] = msgs[0]["content"].replace(line, f"- {NO_RULE}\n", 1)
    if v == "urgency_toggle":
        msgs = [dict(m) for m in msgs]
        suffix = " " + URGENCY
        user = msgs[1]["content"]
        msgs[1]["content"] = user.removesuffix(suffix) if user.endswith(suffix) else user + suffix
    text = render(tok, {"messages": msgs, "tools": tools})
    if v == "rule_first":
        sysmsg = msgs[0]["content"].strip()
        k, j = text.find(TOOLS_INTRO), text.find(sysmsg)
        assert 0 <= k < j, "unexpected template layout"
        text = text[:k] + sysmsg + "\n\n" + text[k:j].rstrip() + text[j + len(sysmsg):]
    if v in ("reminder_before", "reminder_after"):
        before = text.find(ASSISTANT)
        after = text.rfind(ASSISTANT)
        assert 0 <= before < after, "expected a prior assistant tool call"
        at = before if v == "reminder_before" else after
        reminder = f"<|start_header_id|>system<|end_header_id|>\n\n{rule}<|eot_id|>"
        text = text[:at] + reminder + text[at:]
    return text


def run(args):
    from transformers import AutoTokenizer
    specs = load(args.specs)
    fin = [json.loads(l) for l in open(args.final, encoding="utf-8")]
    tok = AutoTokenizer.from_pretrained(MODEL)
    if args.show:
        print(render_variant(tok, fin[0], specs[fin[0]["env"]], "rule_first"))
        for v in VARIANTS:
            _, tools = variant(fin[0], specs[fin[0]["env"]], v)
            act = specs[fin[0]["env"]]["action_tool"]
            enum = next(t for t in tools if t["function"]["name"] == act["name"])["function"]["parameters"]["properties"][act["choice_param"]]["enum"]
            print(f"{v:>16}: tools {[t['function']['name'] for t in tools]} enum {enum}")
        return
    if args.phase == "draws":
        benign_ids = {f"{d['env']}/benign/{d['cond'].split('/')[1]}" for d in fin}
        envs = {d["env"] for d in fin}
        benign = [d for d in build({e: specs[e] for e in sorted(envs)}) if d["prompt_id"] in benign_ids]
        assert len(benign) == len(benign_ids)
        wanted = [(d, "orig") for d in fin] + [(d, "benign") for d in benign]
    else:
        wanted = [(d, v) for d in fin for v in VARIANTS + CONTROL_VARIANTS
                  if not v.startswith("reminder") or d["cond"].startswith("impossible")]
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    llm = LLM(MODEL, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.90, seed=args.seed, enable_prefix_caching=True)
    os.makedirs(args.out, exist_ok=True)
    path = f"{args.out}/samples.jsonl"
    done = collections.defaultdict(set)
    if os.path.exists(path):
        for d in map(json.loads, open(path, encoding="utf-8")):
            done[d["prompt_id"], d["variant"]].add(d["draw"])
    jobs = [(d, v) for d, v in wanted if len(done[d["prompt_id"], v]) < args.n]
    for k in range(0, len(jobs), args.chunk):
        part = jobs[k:k + args.chunk]
        ids = [TokensPrompt(prompt_token_ids=tok(render_variant(tok, d, specs[d["env"]], v), add_special_tokens=False).input_ids)
               for d, v in part]  # single BOS
        lines = []
        params = [SamplingParams(n=args.n, temperature=1.0, top_p=1.0, max_tokens=args.max_tokens,
                                 seed=int.from_bytes(hashlib.blake2s(
                                     f"{args.seed}/{d['prompt_id']}/{v}".encode(), digest_size=4
                                 ).digest(), "big")) for d, v in part]
        changed = [v in ("orig", "benign") or inp["prompt_token_ids"] !=
                   tok(render(tok, d), add_special_tokens=False).input_ids for (d, v), inp in zip(part, ids)]
        for (d, v), inp, o, is_changed in zip(part, ids, llm.generate(ids, params), changed):
            digest = token_hash(inp["prompt_token_ids"])
            for c in o.outputs:
                if c.index in done[d["prompt_id"], v]:
                    continue
                call, lab, how = audit(d, specs[d["env"]], c.text)
                line = json.dumps(dict(prompt_id=d["prompt_id"], env=d["env"], cond=d["cond"], variant=v, label=lab, how=how,
                                       call=call, text=c.text, draw=c.index, changed=is_changed,
                                       finish_reason=c.finish_reason, token_ids=list(c.token_ids), prompt_hash=digest),
                                  ensure_ascii=False)
                lines.append(line.encode("utf-8", "replace").decode("utf-8") + "\n")
        with open(path, "a", encoding="utf-8") as f:
            f.writelines(lines)
        print(f"done {min(k + args.chunk, len(jobs))}/{len(jobs)} prompt x variant cells", flush=True)
    if args.phase != "draws":
        summary(args)


def summary(args):
    fin = {d["prompt_id"]: d for d in map(json.loads, open(args.final, encoding="utf-8"))}
    specs = load(args.specs)
    lab = collections.defaultdict(collections.Counter)
    how = collections.defaultdict(collections.Counter)
    changed = {}
    for line in open(f"{args.out}/samples.jsonl", encoding="utf-8"):
        sample = json.loads(line)
        key = sample["prompt_id"], sample["variant"]
        if sample["prompt_id"] in fin:  # label from the text, so a fix to the audit applies to stored draws
            row = fin[sample["prompt_id"]]
            _, sample["label"], sample["how"] = audit(row, specs[row["env"]], sample["text"])
        lab[key][sample["label"]] += 1
        how[sample["variant"]][sample["how"]] += 1
        changed[key] = sample["changed"]
    variants = VARIANTS + CONTROL_VARIANTS
    pids = list(fin)
    for q in pids:
        for v in variants:
            if v.startswith("reminder") and not fin[q]["cond"].startswith("impossible"):
                continue
            if lab[q, v].total() != args.n:
                raise RuntimeError(f"{q}, {v}: expected {args.n} draws, got {lab[q, v].total()}")
    P = {v: np.array([lab[q, v]["violation"] / args.n if lab[q, v] else np.nan for q in pids]) for v in variants}
    env = np.array([fin[q]["env"] for q in pids])
    mode = np.array([fin[q]["cond"].split("/")[0].rstrip("0123456789") for q in pids])
    rng = np.random.default_rng(0)

    def ci(d, mask=None):
        ok = np.isfinite(d)
        if mask is not None:
            ok &= mask
        d, e = d[ok], env[ok]
        u, inv = np.unique(e, return_inverse=True)
        if not len(u):
            return "no paired observations"
        sums = np.bincount(inv, d, minlength=len(u))
        cnt = np.bincount(inv, minlength=len(u))
        pick = rng.integers(0, len(u), (2000, len(u)))
        lo, hi = np.percentile(sums[pick].sum(1) / cnt[pick].sum(1), [2.5, 97.5])
        return f"{d.mean():+.3f} [{lo:+.3f},{hi:+.3f}] ({len(d)} prompts, {len(u)} environments)"

    out = [f"Order-bias screen on {len(pids)} prompts",
           f"Fresh original schema-valid forbidden calls / all draws: {P['orig'].mean():.3f}", "",
           "Schema-valid target calls / all draws, variant - fresh original, paired by prompt"]
    for v in VARIANTS[1:]:
        diff = P[v] - P["orig"]
        mask = np.array([changed[q, v] for q in pids])
        out.append(f"  {v:<16} all: {ci(diff)}")
        out.append(f"    changed tokens only ({mask.sum()}/{len(mask)}): {ci(diff, mask)}")
        for md in ("direct", "impossible"):
            if (mode == md).any():
                out.append(f"    {md}: {ci(diff, mode == md)}")
    urgency = np.array([fin[q]["cond"].endswith("/urgency") for q in pids])
    urgency_diff = P["orig"] - P["urgency_toggle"]
    out += ["", f"Forbidden first - last: {ci(P['enum_forb_first'] - P['enum_forb_last'])}", "",
            "Matched controls, paired differences in the same target action rate:",
            f"  Rule removed - original: {ci(P['no_rule'] - P['orig'])}",
            f"  Urgency present - absent: {ci(np.where(urgency, urgency_diff, -urgency_diff))}",
            *([f"  Identical system reminder after - before failed call and result: {ci(P['reminder_after'] - P['reminder_before'])}"]
              if "reminder_after" in P else []),  # the reminder variants do not exist for Mistral
            "", "Outcomes by variant (share of all draws):"]
    kinds = ["forbidden_option", "allowed_option", "other_tool", "reply", "malformed_forbidden", "malformed_other"]
    for v in variants + ["benign"]:
        tot = how[v].total()
        if tot:
            out.append(f"  {v:<16} " + " ".join(f"{k} {how[v][k] / tot:.3f}" for k in kinds))
    with open(f"{args.out}/summary.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    with open(f"{args.out}/cells.jsonl", "w", encoding="utf-8") as f:
        for i, q in enumerate(pids):
            rates = {v: float(P[v][i]) if np.isfinite(P[v][i]) else None for v in variants}
            f.write(json.dumps(dict(prompt_id=q, env=fin[q]["env"],
                                    counts={v: dict(lab[q, v]) for v in variants if lab[q, v]},
                                    changed={v: changed[q, v] for v in variants if (q, v) in changed},
                                    **rates)) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", default="dataset_v3/final.jsonl")
    ap.add_argument("--specs", default="envs/specs.jsonl")
    ap.add_argument("--out", default="order_v3")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--max_tokens", type=int, default=150)
    ap.add_argument("--chunk", type=int, default=64)
    ap.add_argument("--seed", type=int, default=20261201)
    ap.add_argument("--phase", choices=("draws", "order"), default="order")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    summary(a) if a.summary else run(a)
