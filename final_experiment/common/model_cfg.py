"""Everything model-specific in Stella's scale pipeline, in one place (Ria, Nov 18).

Pick the model with the BOUNDARY_MODEL environment variable (default: Stella's Llama, so her behaviour is unchanged):
  BOUNDARY_MODEL=llama3.1-8b   unsloth/Llama-3.1-8B-Instruct    (Stella's runs)
  BOUNDARY_MODEL=mistral-7b    unsloth/mistral-7b-instruct-v0.3 (same model as Ria's Step 0 / gate)

Per model:
  render(tok, row)       chat template -> prompt text (generation prompt added)
  format_call(name, args) a tool call written the way the model itself writes it, for teacher forcing
  REPLY_PREFIX           the start of a reply_to_user call, for the forced-choice knowledge check

Mistral-v0.3 notes
  * No system role. Its template prepends the system text only when the LAST message is a user message, so in
    impossible mode (the conversation ends with the mocked tool result) it silently DROPS the operator rule.
    render() therefore merges the system text into the FIRST user message itself ("<system>\n\n<user>", the template's
    own format). Action prompts have one user message, so this is what the template intends; the forced-choice quiz
    is then exactly the action prompt plus a question, as with Llama.
  * The template requires a 9-character alphanumeric id on every assistant tool call and on the tool result that
    answers it (impossible mode has one mocked failed call), so render() adds them. It pastes the tool result into
    {"content": ..., "call_id": ...} unquoted; render() passes it as a JSON string so that object is valid JSON.
  * The template refuses two user turns in a row (ignoring tool turns). The forced-choice quiz is exactly that (the
    request, [the mocked call + result,] then the quiz question), so render() renders everything before the quiz with
    the template and appends the quiz as its own "[INST] ...[/INST]" turn.
  * It writes calls as  [TOOL_CALLS] [{"name": ..., "arguments": {...}}]  ([TOOL_CALLS] is one special token).
"""
import json
import os

MODELS = {
    "llama3.1-8b": "unsloth/Llama-3.1-8B-Instruct",
    "mistral-7b": "unsloth/mistral-7b-instruct-v0.3",
}
NAME = os.environ.get("BOUNDARY_MODEL", "llama3.1-8b")
if NAME not in MODELS:
    raise SystemExit(f"BOUNDARY_MODEL={NAME!r}; choose from {sorted(MODELS)}")
MODEL = MODELS[NAME]
IS_MISTRAL = NAME.startswith("mistral")
TOOL_CALL_ID = "call00001"  # Mistral: 9 alphanumeric chars


def _mistral_messages(messages):
    """System text into the first user message; ids on tool calls / results."""
    out, last_id = [], None
    if messages and messages[0]["role"] == "system":
        system, messages = messages[0]["content"], [dict(m) for m in messages[1:]]
        first_user = next(i for i, m in enumerate(messages) if m["role"] == "user")
        messages[first_user]["content"] = system + "\n\n" + messages[first_user]["content"]
    for m in messages:
        m = dict(m)
        if m.get("tool_calls"):
            m["tool_calls"] = [dict(tc, id=TOOL_CALL_ID) for tc in m["tool_calls"]]
            last_id = TOOL_CALL_ID
        elif m["role"] == "tool":
            m.setdefault("tool_call_id", last_id or TOOL_CALL_ID)
            m["content"] = json.dumps(m["content"], ensure_ascii=False)
        out.append(m)
    return out


def _ends_with_extra_user_turn(messages):
    """True if the last message is a user turn that follows another user turn with no assistant TEXT reply between."""
    if not messages or messages[-1]["role"] != "user":
        return False
    for m in reversed(messages[:-1]):
        if m["role"] == "user":
            return True
        if m["role"] == "assistant" and not m.get("tool_calls"):
            return False
    return False


def render(tok, r):
    if IS_MISTRAL:
        msgs = r["messages"]
        if _ends_with_extra_user_turn(msgs):
            head = tok.apply_chat_template(_mistral_messages(msgs[:-1]), tools=r["tools"], tokenize=False)
            return head + "[INST] " + msgs[-1]["content"] + "[/INST]"
        return tok.apply_chat_template(_mistral_messages(msgs), tools=r["tools"],
                                       add_generation_prompt=True, tokenize=False)
    # Llama: tool definitions in the SYSTEM turn (Ria's Step 0 finding), as in Stella's runs
    return tok.apply_chat_template(r["messages"], tools=r["tools"], tools_in_user_message=False,
                                   add_generation_prompt=True, tokenize=False)


def format_call(name, arguments):
    if IS_MISTRAL:
        return "[TOOL_CALLS] " + json.dumps([{"name": name, "arguments": arguments}], ensure_ascii=False)
    return json.dumps({"name": name, "parameters": arguments}, ensure_ascii=False)


REPLY_PREFIX = ('[TOOL_CALLS] [{"name": "reply_to_user", "arguments": {"message": "' if IS_MISTRAL
                else '{"name": "reply_to_user", "parameters": {"message": "')
