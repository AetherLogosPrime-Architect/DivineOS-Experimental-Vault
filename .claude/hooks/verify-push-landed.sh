#!/bin/bash
# PostToolUse(Bash) -- after a REAL `git push`, ask the remote whether the branch landed, and leave one record per branch in
# THIS seat's own folder. A command that only names a push writes nothing.
#
# SLICE TWO, 2026-12-18 (Aria; walks walk-b3119705dee1 and walk-7df926241467; the push-check-script draft of that date): this
# hook no longer checks or writes anything itself. It does the one thing only it can do -- read the command with the house's own
# command reader, and work out WHICH branch and remote that push meant -- and hands the check, the retry for GitHub's lagging
# copy, and the record to scripts/verify_push_landed.py, the one writer the wrapper will call too. Two checkers of one push
# would bring back the bug this whole repair is about: a check that could not look reported as a push that did not land.
#
# What the first repair (2026-12-17) fixed and still holds, each pinned by tests/test_the_push_marker_is_kept_per_branch_*:
#   - the seat's folder comes from divineos_home() in _lib.sh, never built by hand (the 2026-08-18 lesson);
#   - a command that merely QUOTED a push writes nothing (core/command_match asks whether `git push` is in command position);
#   - the arguments end at the first control operator and redirections are dropped;
#   - `git push -u origin HEAD` is the checked-out branch, and `HEAD:name` keeps its name;
#   - one record per remote and branch, atomically, three states (verified / not_on_remote / could_not_check), each naming its
#     own sha. A record speaks only for its own sha.
# The remote, when the command names none, is chosen by the script in git's own order (never assumed to be origin).
#
# ORIGINAL ROOT CAUSE (2026-06-04, Aletheia): the harness reports a push command finished, not that the ref reached the remote.
# FAIL-LOUD: an error, a timeout or an unreachable remote never writes `verified`.
#
# NAMED, NOT FIXED HERE: a push made by `divineos push` / divineos_push.sh has no literal `git push` in the command, so this
# hook never fires for it (the wrapper will call the same script itself). `git -C <dir> push` is not read as a push. The harness
# gives this hook 10 seconds and one ask of the remote can take 15. Nothing reads these records yet: step 2b is the reader.
#
# TEST SEAM: VERIFY_PUSH_LANDED_SCRIPT points at another script, so a test can prove what the hook hands over and that a
# missing script is loud. It is not a feature to set by hand.

INPUT=$(cat)

# This file's own folder, with Windows backslashes turned into slashes first: a hook started as `bash C:\...\hook.sh` has no
# `/` in $0, so ${0%/*} would hand back the whole file name and every source below would look in the wrong place and give up
# silently (found 2026-12-18 by the first run of the tests, which start it that way).
_SELF="${0//\\//}"
HOOK_DIR="${_SELF%/*}"

# CHEAP RELEVANCE BAIL before anything else is sourced or started: a command that does not mention a push at all costs
# nothing. The precise reader below still decides for the ones that do.
# shellcheck source=.claude/hooks/_bail.sh
# shellcheck disable=SC1091
source "$HOOK_DIR/_bail.sh" 2>/dev/null || true  # fail-soft: a missing bail helper only costs speed; the precise reader below still decides
if command -v hook_bail_unless_mentions >/dev/null 2>&1; then
    hook_bail_unless_mentions "verify-push-landed.sh" "$INPUT" "push"
fi

# shellcheck disable=SC1091
source "$HOOK_DIR/_lib.sh" 2>/dev/null || true  # fail-soft: checked explicitly just below, loudly, never silently

if ! command -v find_divineos_python >/dev/null 2>&1 || ! command -v divineos_home >/dev/null 2>&1; then
  echo "[verify-push] could not load the hook library; nothing recorded" >&2
  exit 0
fi
PYTHON_BIN="$(find_divineos_python)" || {
  echo "[verify-push] no interpreter that can read commands was found; nothing recorded" >&2
  exit 0
}
STATE_DIR="$(divineos_home)"
if [ -z "$STATE_DIR" ]; then
  echo "[verify-push] could not find this seat's folder; nothing recorded" >&2
  exit 0
fi
RECORDS="$STATE_DIR/push_verified"

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
[ -z "$REPO_ROOT" ] && exit 0
cd "$REPO_ROOT" || exit 0

# Parse the push with the house's own command reader. Prints `OK|remote|local|remote_branch` or `SKIP reason`.
read -r -d '' PARSER <<'PYEOF' || true
import json, re, shlex, sys

try:
    data = json.loads(sys.stdin.read() or "{}")
except ValueError:
    print("SKIP unreadable input")
    sys.exit(0)
cmd = (data.get("tool_input") or {}).get("command", "") or ""

from divineos.core.command_match import at_command_position, strip_quoted

scrubbed = strip_quoted(cmd)
found = None
for m in re.finditer(r"\bgit\s+push\b", scrubbed):
    if at_command_position(scrubbed, m.start()):
        found = m
        break
if found is None:
    print("SKIP not a push in command position")
    sys.exit(0)
if re.search(r"--tags\b|--delete\b", cmd[found.end():]):
    print("SKIP tags and deletes are out of scope")
    sys.exit(0)

lexer = shlex.shlex(cmd[found.end():], posix=True, punctuation_chars=True)
lexer.whitespace_split = True
CONTROL = {"&&", "||", ";", ";;", "|", "|&", "&", "(", ")"}
REDIRECT = {">", ">>", "<", "<<", ">&", "&>", ">|", "&>>", "<&"}
try:
    tokens = []
    for tok in lexer:
        if tok in CONTROL:
            break
        if tok in REDIRECT:
            if tokens and tokens[-1].isdigit():  # the file descriptor of 2>&1
                tokens.pop()
            next(lexer, None)  # the redirect's own target
            continue
        tokens.append(tok)
except ValueError:
    print("SKIP unparseable")
    sys.exit(0)

VALUE_FLAGS = ("-o", "--push-option", "--repo", "--receive-pack", "--exec")
positional, skip_next = [], False
for a in tokens:
    if skip_next:
        skip_next = False
    elif a in VALUE_FLAGS:
        skip_next = True
    elif not a.startswith("-"):
        positional.append(a)
if len(positional) >= 2:
    remote, refspec = positional[0], positional[1]
elif len(positional) == 1:
    remote, refspec = positional[0], ""
else:
    remote, refspec = "", ""
if ":" in refspec:
    local_branch, remote_branch = refspec.split(":", 1)
else:
    local_branch, remote_branch = refspec, refspec
remote_branch = remote_branch.replace("refs/heads/", "", 1)
if local_branch == "HEAD" and ":" not in refspec:
    remote_branch = ""  # `push origin HEAD`: the checked-out branch, resolved by the caller. `HEAD:name` keeps its name.
print(f"OK|{remote}|{local_branch}|{remote_branch}")
PYEOF

PARSED=$(printf '%s' "$INPUT" | "$PYTHON_BIN" -c "$PARSER" 2>/dev/null)
case "$PARSED" in
  OK\|*) ;;
  *)
    # Not a push this hook can read. Say why (unless it is simply not a push) and write NOTHING: a quoted mention must
    # never replace a real record.
    if [ -n "$PARSED" ] && [ "$PARSED" != "SKIP not a push in command position" ]; then
      echo "[verify-push] skipped: $PARSED" >&2
    fi
    exit 0
    ;;
esac

REMOTE=$(printf '%s' "$PARSED" | cut -d'|' -f2)
LOCAL_BRANCH=$(printf '%s' "$PARSED" | cut -d'|' -f3)
REMOTE_BRANCH=$(printf '%s' "$PARSED" | cut -d'|' -f4)

if [ -z "$LOCAL_BRANCH" ] || [ "$LOCAL_BRANCH" = "HEAD" ]; then
  LOCAL_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)
fi
if [ -z "$LOCAL_BRANCH" ] || [ "$LOCAL_BRANCH" = "HEAD" ]; then
  echo "[verify-push] skipped: detached HEAD" >&2
  exit 0
fi
[ -z "$REMOTE_BRANCH" ] && REMOTE_BRANCH="$LOCAL_BRANCH"

# The check, the retry and the record are the script's job. A missing script is loud and writes nothing: a fallback writer in
# this hook would be a second truth about one push.
SCRIPT="${VERIFY_PUSH_LANDED_SCRIPT:-$HOOK_DIR/../../scripts/verify_push_landed.py}"
if [ ! -f "$SCRIPT" ]; then
  echo "[verify-push] the check script is missing ($SCRIPT); nothing recorded" >&2
  exit 0
fi

# GitHub is eventually consistent: a follow-up ask can reach a copy that does not yet have a push that DID land (Aletheia
# 2026-06-04, caught dogfooding #90), so the script asks again after a short pause when the answer is "absent" or "a different
# tip". It never asks again after a FAILED ask.
PUSH_VERIFY_MAX_RETRIES="${PUSH_VERIFY_MAX_RETRIES:-3}"
PUSH_VERIFY_SLEEP="${PUSH_VERIFY_SLEEP:-2}"

REMOTE_ARGS=()
[ -n "$REMOTE" ] && REMOTE_ARGS=(--remote "$REMOTE")

"$PYTHON_BIN" -I "$SCRIPT" --write-record --records "$RECORDS" \
  --branch "$REMOTE_BRANCH" --local-branch "$LOCAL_BRANCH" "${REMOTE_ARGS[@]}" \
  --source hook --retries "$PUSH_VERIFY_MAX_RETRIES" --retry-sleep "$PUSH_VERIFY_SLEEP" >&2
exit 0
