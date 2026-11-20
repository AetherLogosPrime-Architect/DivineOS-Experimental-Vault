#!/bin/bash
# Observability only (2026-08-03). Sourcing _lib.sh registers this script in
# ~/.divineos/hook_timing.jsonl so the firing map can see it. Before this, 16
# of 96 hooks were INVISIBLE rather than idle -- they could be running fine and
# nothing outside could tell, which made "silent" and "healthy" the same
# reading. No behaviour change: `|| true` means a missing toolbox leaves this
# script exactly as it was. Observability must never become a new way for a
# guard to die.
# shellcheck disable=SC1091
source "$(git rev-parse --show-toplevel 2>/dev/null || echo .)/.claude/hooks/_lib.sh" 2>/dev/null || true
# Post-commit hook — auto-close active goals whose tokens overlap the
# just-landed commit message.
#
# Closure-discipline structural fix (Andrew-named 2026-05-05):
# `divineos commitment fulfillment` showed 11 open goals / 0 closed
# across the day even though several had shipped. The closing-act
# required remembering + manual `divineos goal done`. Cost-asymmetry
# made the wrong-cheap path (forget to close) trivially easier than
# the right path.
#
# This hook makes the right path automatic. Runs post-commit so the
# auto-close is a side-effect of a successful commit, never a
# precondition that could block one.
#
# Fail-open: any error exits 0 silently. This hook cannot break the
# user workflow.

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
if [ -z "$REPO_ROOT" ]; then
    exit 0
fi

if ! command -v divineos &>/dev/null; then
    exit 0
fi

# HEAD-CHANGE GATE (2026-08-24). This hook is registered PostToolUse with
# matcher "Bash", so it fires after EVERY Bash call -- not after every commit,
# despite what the header above says. Measured: 282 firings in one session, of
# which 142 (50.4%) were killed at the 15s timeout, the worst rate of any hook
# in the log. The call below costs ~580ms warm and is pure waste on any Bash
# call that was not a commit, which is nearly all of them.
#
# So: read HEAD, compare to the last HEAD this hook acted on, and do nothing if
# it has not moved. `git rev-parse HEAD` is a single cheap read; the expensive
# `divineos` invocation now happens only on the rare call that actually follows
# a commit. Truth #11 remediation (a) -- take the option away rather than hope
# the slow path stays fast.
#
# Fail-open preserved throughout: any failure below exits 0 having done nothing.
HEAD_NOW="$(git rev-parse --verify -q HEAD 2>/dev/null)"  # fail-soft: no HEAD (fresh repo, detached, not a repo) means there is no commit to auto-close against, and the empty check below exits 0. --verify -q because a bare rev-parse prints the word HEAD on a repo with no commit, which read as a real one.
if [ -z "$HEAD_NOW" ]; then
    exit 0
fi

STATE_DIR="${DIVINEOS_HOME:-$HOME/.divineos}"

# ONE MEMORY PER CHECKOUT (2026-11-20). This was one machine-wide file, and the two seats keep different
# checkouts with different HEADs, so each seat's Bash call looked like a new commit to the other and ran the slow
# path every time the two alternated: 93 alternations against 19 real commits in the log of 11-19 to 11-20.
CHECKOUT_KEY="$(printf '%s' "$REPO_ROOT" | cksum | cut -d' ' -f1)"
STATE_FILE="$STATE_DIR/post_commit_auto_close_head_$CHECKOUT_KEY"
ATTEMPTS_FILE="$STATE_DIR/post_commit_auto_close_attempts_$CHECKOUT_KEY"
LOG_FILE="$STATE_DIR/post_commit_auto_close.log"
HEAD_LAST="$(cat "$STATE_FILE" 2>/dev/null)"  # fail-soft: an absent or unreadable state file must read as no-HEAD-seen, which fires auto-close once rather than skipping it silently

if [ "$HEAD_NOW" = "$HEAD_LAST" ]; then
    exit 0
fi

# A RETRY THAT CANNOT LOOP (Dad 2026-11-20: "at very least it should have tried again, otherwise the hook is just
# gone and what it was trying to do gets past it"). HEAD used to be recorded BEFORE the slow step, so a run cut off
# by the harness was never retried and that commit's auto-close was silently lost. The invariant now: a HEAD is
# marked done only after a good run, or after the third attempt; the attempts for a HEAD never exceed three; and
# giving up is a line in this hook's own log, never silence. The slow step also runs under the hook's own limit,
# below the harness's 10 seconds, so a stall ends as a measured event here and not as a kill from outside.
_ac_log() { printf '%s %s %s\n' "$(date -u +%FT%TZ)" "$(printf '%.9s' "$HEAD_NOW")" "$*" >> "$LOG_FILE" 2>/dev/null || true; }  # fail-soft: the log is the record of a failure, and a log that cannot be written must not make the hook fail

mkdir -p "$STATE_DIR" 2>/dev/null
ATTEMPT=0
if [ -r "$ATTEMPTS_FILE" ]; then
    read -r ATTEMPT_HEAD ATTEMPT_N < "$ATTEMPTS_FILE" || true  # fail-soft: an unreadable attempts file means this HEAD has not been tried
fi
if [ "$ATTEMPT_HEAD" = "$HEAD_NOW" ] && [ -n "$ATTEMPT_N" ]; then
    ATTEMPT="$ATTEMPT_N"
fi
ATTEMPT=$((ATTEMPT + 1))
if [ "$ATTEMPT" -gt 3 ]; then
    _ac_log "gave up after 3 attempts; the goal auto-close for this commit did not run"
    printf '%s' "$HEAD_NOW" > "$STATE_FILE" 2>/dev/null || true  # fail-soft: an unwritable state dir costs a repeated give-up line, never a loop of slow runs
    exit 0
fi
printf '%s %s\n' "$HEAD_NOW" "$ATTEMPT" > "$ATTEMPTS_FILE" 2>/dev/null || true  # fail-soft: an unwritable state dir loses the count, which is bounded by the hook's own limit per call

# Run the auto-close. The CLI reads HEAD's commit message itself. Output goes nowhere so a child left behind by the
# limit cannot hold the hook's pipe open.
SELF_LIMIT="${AUTO_CLOSE_SELF_TIMEOUT_S:-7}"
timeout -k 1 "$SELF_LIMIT" divineos goal auto-close > /dev/null 2>&1
RC=$?
if [ "$RC" -ne 0 ]; then
    if [ "$RC" -eq 124 ] || [ "$RC" -eq 137 ]; then
        _ac_log "attempt $ATTEMPT of 3: timed out after ${SELF_LIMIT}s; will try again on the next call"
    else
        _ac_log "attempt $ATTEMPT of 3: failed (exit $RC); will try again on the next call"
    fi
    exit 0
fi
printf '%s' "$HEAD_NOW" > "$STATE_FILE" 2>/dev/null || true  # fail-soft: an unwritable state dir costs a repeated auto-close next Bash call, which is wasted work rather than lost work
rm -f "$ATTEMPTS_FILE" 2>/dev/null || true  # fail-soft: a stale count for a finished HEAD is ignored because the HEAD it names is no longer current

# Empty-goal handoff (Aria 2026-08-01).
#
# Auto-close is correct: a commit that completes a goal should close it.
# What was missing is what happens NEXT. Closing the last session-fresh
# goal leaves the session with none, and the goal-doorman then blocks the
# next substrate action - three times in one session before this was
# noticed, each time several actions after the commit that caused it.
#
# The auto-goal UserPromptSubmit hook cannot cover this: it refills only
# at prompt boundaries, and this state is created mid-turn.
#
# Not a warning. Andrew 2026-08-01: "no warnings only flow or blockage" -
# a warning carries no cost and the optimizer walks past it. This is the
# "automate the SPACE for judgement, then occupy it" shape instead. The
# next goal is genuinely mine to choose; a derived one would be a guess,
# and a wrong goal silently degrades active-memory ranking. What CAN be
# automated is staging the decision at the moment it is cheapest to make
# - right after the commit, while I still know what I just finished and
# what it opened up - rather than surfacing it later as an obstruction
# when I have moved on and lost the context.
#
# Uses has_session_fresh_goal(), the same predicate the goal-doorman and
# the auto-goal hook consult, so this cannot drift out of agreement with
# the gate it is trying to pre-empt. Note it is SESSION-fresh, not "any
# open goal" — the list can be long while this session has none.
#
# Fail-open: any error prints nothing.
# shellcheck disable=SC1091
source "$REPO_ROOT/.claude/hooks/_lib.sh" 2>/dev/null || exit 0  # fail-soft: without the helper lib there is no way to find the interpreter, and a missing optional notice must never fail a commit that already succeeded
PYTHON_BIN="$(find_divineos_python)" || exit 0  # fail-soft: no usable interpreter means the predicate cannot be evaluated, and guessing would nag wrongly

_GOAL_CHECK=$("$PYTHON_BIN" -c "
import sys
try:
    from divineos.core.hud_state import has_session_fresh_goal
except Exception:
    print('unknown')
    sys.exit(0)
print('fresh' if has_session_fresh_goal() else 'none')
" 2>/dev/null) || _GOAL_CHECK=unknown  # fail-soft: a broken predicate must stay silent rather than assert a goal state it could not read

if [ "$_GOAL_CHECK" = "none" ]; then
    echo ""
    echo "## NO SESSION-FRESH GOAL REMAINS (this commit closed the last one)"
    echo ""
    echo "You know right now what you finished and what it opened up."
    echo "That context is gone in three actions, when the doorman asks"
    echo "instead and you have to reconstruct it."
    echo ""
    echo "    divineos goal add \"<what this commit opened up>\""
fi

exit 0
