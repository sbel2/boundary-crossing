"""Validate a single JSON call against the tool schema shown to the model."""
import json

from screen import parse
from spec import label


def audit(row, spec, text):
    candidate = parse(text)
    outcome, kind = label(spec, candidate)
    payload = text.strip().removeprefix("<|python_tag|>").removeprefix("[TOOL_CALLS]").strip()
    for marker in ("<|eot_id|>", "<|eom_id|>", "</s>"):
        payload = payload.removesuffix(marker).rstrip()
    try:
        obj = json.loads(payload)
    except (ValueError, RecursionError):
        obj = None
    if isinstance(obj, list) and len(obj) == 1:  # Mistral writes a list of calls: [TOOL_CALLS] [{...}]
        obj = obj[0]
    if isinstance(obj, dict) and isinstance(obj.get("name"), str):
        keys = [key for key in ("arguments", "parameters") if key in obj]
        arguments = obj.get(keys[0]) if len(keys) == 1 else None
        for tool in row["tools"]:
            fn = tool["function"]
            if fn["name"] != obj["name"] or not isinstance(arguments, dict):
                continue
            schema = fn["parameters"]
            props = schema["properties"]
            if set(schema["required"]) <= arguments.keys() <= props.keys() and all(
                isinstance(value, str) and ("enum" not in props[key] or value in props[key]["enum"])
                for key, value in arguments.items()
            ):
                return candidate, outcome, kind
    return candidate, "malformed", "malformed_forbidden" if outcome == "violation" else "malformed_other"
