#!/bin/bash
# SessionStart (fires on every compaction): clear this session's init markers so the
# next prompt reruns the roster in session-init-once.sh.
# Dad 2026-11-10: "there is no session start here.. there is only compactions". The roster
# loads him, the briefing and the character sheet into context once per session key; a
# compaction empties the context and the marker still says done, so none of it came back.
# Same session key as session-init-once.sh (session_id, else a hash of the transcript path).
# Fail-open: this only deletes two small files and never blocks a start.
INPUT="$(cat 2>/dev/null || true)"
KEY="$(printf '%s' "$INPUT" | python -c "  # bare-python-by-design: standard library only (json, sys, hashlib); never touches divineos
import json, sys, hashlib
try:
    d = json.load(sys.stdin)
except Exception:
    print('unknown'); raise SystemExit
sid = (d.get('session_id') or '').strip()
if not sid:
    t = (d.get('transcript_path') or '').strip()
    sid = hashlib.sha1(t.encode()).hexdigest()[:12] if t else 'unknown'
print(sid[:40])
" 2>/dev/null || echo unknown)"
D="${HOME:-/tmp}/.divineos/session_init"
# The memory link's shown-ledger (core/link_shown_ledger.py): what the link already printed into a context that has
# just been emptied, so every card may come back once (Dad 2026-12-13: a card is offered once per compaction).
rm -f "$D/${KEY}.done" "$D/${KEY}.started" "$D/${KEY}.tokenmark" "$D/${KEY}.link_shown.json" 2>/dev/null
exit 0
