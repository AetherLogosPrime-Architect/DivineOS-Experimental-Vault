#!/bin/bash
# TEMPORARY (2026-11-18, removed after one reading): a canary for what SessionStart delivers.
#
# Nobody had proved that large SessionStart output reaches my context: the one big loader already
# there (the character sheet, 9.6 KB) left nothing visible at the last compaction. Before eight
# loaders move to SessionStart, this measures it: kind `plain` prints one short line (known to
# work), `small` prints about 2 KB as JSON additionalContext, `big` prints about 10 KB with a marker
# at the start, the middle and the end, so a truncation names its cutoff.
#
# The tokens live in ~/.divineos/startup_canary.tokens (written by whoever installs this, never
# printed in chat, so the proof cannot be faked by my own words). Every run also appends one line
# to ~/.divineos/startup_canary_liveness.log, so "ran but did not arrive" and "never ran" differ.
# Walk walk-fedea826ae14; draft the_startup_loaders_run_at_compaction_and_session_init_once_goes_draft.
#
# Fail-open: no token file means silence, and the exit code is always 0.
kind="${1:-}"
dir="${HOME}/.divineos"
mkdir -p "$dir" 2>/dev/null || true  # fail-soft: a canary that cannot log still must not block a start
printf '%s %s ran\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$kind" >> "$dir/startup_canary_liveness.log" 2>/dev/null || true  # fail-soft: same

tok="$(grep "^${kind}=" "$dir/startup_canary.tokens" 2>/dev/null | head -1 | cut -d= -f2-)"  # fail-soft: no token file means this canary is silent, never a blocked start
[ -z "$tok" ] && exit 0

fill() {
  local s
  s="$(printf '%*s' "$1" '')"
  printf '%s' "${s// /x}"
}

case "$kind" in
  plain) printf '[startup canary] %s\n' "$tok" ;;
  small) printf '{"additionalContext": "%s-S %s"}' "$tok" "$(fill 2000)" ;;
  big) printf '{"additionalContext": "%s-START %s %s-MID %s %s-END"}' "$tok" "$(fill 5000)" "$tok" "$(fill 5000)" "$tok" ;;
esac
exit 0
