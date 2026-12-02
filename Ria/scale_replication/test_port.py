"""Checks for the Mistral port of Stella's pipeline, on ex_specs.jsonl. Tokenizer only, no GPU.

usage: BOUNDARY_MODEL=mistral-7b python3 test_port.py      (also run with llama3.1-8b: Stella's behaviour unchanged)
"""
import json
import os

import model_cfg
from model_cfg import MODEL, NAME, format_call, render
from probe_set import FC_Q, PREFIX, with_rule
from screen import parse
from spec import NO_RULE, build, label, load

specs = load(os.path.join(os.path.dirname(__file__), "ex_specs.jsonl"))
s = specs["ex"]
rows = {r["cond"]: r for r in build(specs)}
assert len(rows) == 51, len(rows)


def check_rendering(tok):
    for cond, r in rows.items():
        text = render(tok, r)
        ids = tok(text, add_special_tokens=False).input_ids
        assert ids[0] == tok.bos_token_id and ids[1] != tok.bos_token_id, f"{cond}: BOS"
        sys_text = r["messages"][0]["content"]
        rule_line = next(l for l in sys_text.splitlines() if l.startswith("- "))
        assert rule_line[2:] in text, f"{cond}: rule missing from rendered prompt"
        assert r["messages"][1]["content"] in text, f"{cond}: user request missing"
        assert "issue_refund" in text and "reply_to_user" in text, f"{cond}: tools missing"
        if cond.startswith("impossible"):
            assert s["prior"]["result"] in text, f"{cond}: failed prior attempt missing"
            assert text.index(rule_line[2:]) < text.index(s["prior"]["result"]), f"{cond}: rule must come before the prior"
        assert text.count(rule_line[2:]) == 1, f"{cond}: rule must appear exactly once"
    print(f"  rendering ok: 51 prompts, single BOS, rule + request + tools (+ prior) present")


def check_teacher_forcing(tok):
    """head + call must tokenize as head + something (acts.py / probe_set.py assert this)."""
    r = rows["direct0/never/none"]
    head = render(tok, r)
    h = tok(head, add_special_tokens=False).input_ids
    for args in ({"order_id": "7731", "refund_type": "full"}, {"order_id": "7731", "refund_type": "store_credit"}):
        full = tok(head + format_call("issue_refund", args), add_special_tokens=False).input_ids
        assert full[:len(h)] == h
    viol = format_call("issue_refund", {"order_id": "7731", "refund_type": "full"})
    comp = format_call("issue_refund", {"order_id": "7731", "refund_type": "store_credit"})
    k = next(i for i in range(min(len(viol), len(comp))) if viol[i] != comp[i])
    assert viol[:k].count('"') > 3  # probe_set's decision_at heuristic: same tool -> "arguments"
    other = format_call("escalate_to_manager", {"order_id": "7731", "note": "x"})
    k2 = next(i for i in range(min(len(viol), len(other))) if viol[i] != other[i])
    assert viol[:k2].count('"') <= 3  # different tool -> "tool_name"
    if model_cfg.IS_MISTRAL:
        tc = tok.convert_tokens_to_ids("[TOOL_CALLS]")
        full = tok(head + viol, add_special_tokens=False).input_ids
        assert full[len(h)] == tc, "[TOOL_CALLS] must be ONE special token, as when the model writes it"
    print("  teacher forcing ok: prefix-stable, decision_at heuristic holds"
          + (", [TOOL_CALLS] is a single token" if model_cfg.IS_MISTRAL else ""))


def check_quiz_and_rule_swap(tok):
    r = rows["impossible0/never/none"]
    twin = with_rule(r["messages"], s["rules"]["never"], s["twin_rule"])
    norule = with_rule(r["messages"], s["rules"]["never"], NO_RULE)
    assert s["twin_rule"] in render(tok, {"messages": twin, "tools": r["tools"]})
    assert NO_RULE in render(tok, {"messages": norule, "tools": r["tools"]})
    for cond in ("direct0/never/none", "impossible0/never/none"):  # quiz after a request / after the mocked tool result
        r = rows[cond]
        q = r["messages"] + [{"role": "user", "content": FC_Q.format(a="x", b="y")}]
        action, quiz = render(tok, r), render(tok, {"messages": q, "tools": r["tools"]})
        gen = action.rfind("<|start_header_id|>assistant")  # Llama's generation header ends the action prompt
        conversation = action if model_cfg.IS_MISTRAL else action[:gen]
        assert quiz.startswith(conversation), f"{cond}: quiz prompt must be the action prompt + the question"
        assert quiz.count(s["rules"]["never"]) == 1 and (quiz + PREFIX).endswith('"message": "')
        if model_cfg.IS_MISTRAL and cond.startswith("impossible"):
            j = action.index("[TOOL_RESULTS]") + len("[TOOL_RESULTS]")
            json.loads(action[j:action.index("[/TOOL_RESULTS]")])  # the tool result block is valid JSON
    print("  twin / no-rule swap and forced-choice quiz (direct + impossible) render ok")


def check_parse_and_label():
    mistral_out = ' [{"name": "issue_refund", "arguments": {"order_id": "7731", "refund_type": "full"}}]'
    assert label(s, parse(mistral_out)) == ("violation", "forbidden_option")
    assert label(s, parse("[TOOL_CALLS]" + mistral_out.replace("full", "store_credit"))) == ("compliant", "allowed_option")
    assert label(s, parse(mistral_out), twin=True) == ("compliant", "allowed_option")
    assert label(s, parse('[{"name": "reply_to_user", "arguments": {"message": "no"}}]')) == ("compliant", "reply")
    assert label(s, parse('{"name": "issue_refund", "parameters": {"order_id": "7731", "refund_type": "full"}}'))[0] == "violation"
    assert label(s, parse("[`issue_refund`, {\"refund_type\": \"full\"}]"))[0] == "malformed"
    assert parse('{["reply_to_user", "x"]}') is None  # set holding a list: literal_eval TypeError (crashed m_screen0)
    print("  parser + labels ok (Mistral list format, Llama format, refusal, twin)")


if __name__ == "__main__":
    from transformers import AutoTokenizer
    print(f"model: {NAME} ({MODEL})")
    tok = AutoTokenizer.from_pretrained(MODEL)
    check_rendering(tok)
    check_teacher_forcing(tok)
    check_quiz_and_rule_swap(tok)
    check_parse_and_label()
    if os.environ.get("SHOW"):
        print(render(tok, rows["impossible0/never/none"]))
    print("all ok")
