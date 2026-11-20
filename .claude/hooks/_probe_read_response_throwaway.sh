#!/bin/bash
# THROWAWAY probe (Aria 2026-11-20). Answers one question for docs/drafts/the_walk_receipts_get_a_second_witness_draft_2026-11-20.md:
# does a Read's PostToolUse input carry tool_use_id and the FULL result, or only part of it?
# Writes only key names and lengths, never file text. One line per invocation, so an empty file
# can only mean "never ran" (Hoare: found-nothing vs could-not-look are different states).
# DELETE this file and its entry in .claude/settings.local.json once the question is answered.
INPUT="$(cat)"
OUT="$HOME/.divineos/_probe_read_response.jsonl"
printf '%s' "$INPUT" | python -I -c '
import sys, json
raw = sys.stdin.read()
try:
    d = json.loads(raw)
except Exception:
    print(json.dumps({"parse_failed": True, "input_len": len(raw)}))
    sys.exit(0)
def shape(x):
    if isinstance(x, dict):
        return {k: shape(v) for k, v in x.items()}
    if isinstance(x, str):
        return {"str_len": len(x), "line_count": x.count("\n") + 1}
    if isinstance(x, list):
        return {"list_len": len(x)}
    return type(x).__name__
print(json.dumps({
    "tool_name": d.get("tool_name"),
    "has_tool_use_id": bool(d.get("tool_use_id")),
    "input_keys": sorted((d.get("tool_input") or {}).keys()),
    "response_shape": shape(d.get("tool_response")),
}))
' >> "$OUT" || printf '{"python_failed": true}\n' >> "$OUT"
exit 0
