#!/bin/bash
# HOOK-ROLE: permanent -- a compaction is an event only the harness sees, and only a registered hook can hear it; nothing inside the OS can know the context was emptied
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
rm -f "$D/${KEY}.done" "$D/${KEY}.started" 2>/dev/null

# After a compaction the briefing must print to the reader before anything changes anything
# (docs/drafts/the_briefing_must_print_to_the_reader_after_every_compaction_before_anything_changes_draft_2026-11-29.md,
# walk-aa27125b8fda, prereg-0e9446ee8790). This line only RAISES the marker; the rules live in
# divineos.core.compaction_marker and the refusal and the clear are other hooks. A start that is not a
# compaction raises nothing, and the module says which it was. Failing to raise is NOT silent: a named row
# goes to the liveness log, because "could not look" and "no compaction" must never read the same.
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo ".")"
_outcome="no_divineos_python"
_rc=127
# shellcheck disable=SC1091
if source "$REPO_ROOT/.claude/hooks/_lib.sh" 2>/dev/null; then
    PYBIN="$(find_divineos_python 2>/dev/null)"
    if [ -n "$PYBIN" ]; then
        _outcome="$(printf '%s' "$INPUT" | "$PYBIN" -m divineos.core.compaction_marker 2>&1)"
        _rc=$?
    fi
fi
if [ "$_rc" -ne 0 ] || [ "$_outcome" = "unreadable_payload" ]; then
    _log="${HOME:-/tmp}/.divineos/hook-liveness.log"
    mkdir -p "$(dirname "$_log")" 2>/dev/null || true  # fail-soft: an unwritable log must not cost the start
    printf '{"ts":"%s","hook":"session-init-reset-at-compaction.sh","reason":"compaction_marker_not_raised","detail":"rc=%s outcome=%s"}\n' \
        "$(date -u '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || echo unknown)" "$_rc" "$(printf '%s' "$_outcome" | tr -d '"\n' | cut -c1-120)" \
        >> "$_log" 2>/dev/null || true  # fail-soft: the diagnostic itself must never block a session start
fi
exit 0
