#!/bin/bash
# PostToolUse(Bash) -- after a REAL `git push`, ask the remote whether the branch landed, and write one record per
# branch in THIS seat's own folder. A command that only names a push writes nothing.
#
# REWRITTEN 2026-12-17 (Aria; walk-71c49cc81a7a; the push marker draft of that date has the whole design). Found by reading
# the hook, not by remembering it:
#   - it built ~/.divineos-aether by hand, so both seats wrote ONE sticky note in the one folder nothing reads (the lesson
#     core/paths.py member_home() wrote down on 2026-08-18: six weeks of writes into a home nothing reads). The seat's
#     folder now comes from divineos_home() in _lib.sh, the shell mirror of that resolver.
#   - a command that merely QUOTED a push (an echo, a `divineos reach open "...git push..."`) wrote `skipped` over a real
#     result: the relevance test was a substring. Now core/command_match asks whether `git push` is in command position,
#     quotes ignored, the same reader the rest of the house uses.
#   - `git push > file` read the redirect target as remote and branch; `git push origin main && echo x` read the tail.
#     The arguments now end at the first control operator and redirections are dropped.
#   - `git push -u origin HEAD` was read as a detached head and skipped. HEAD now resolves to the current branch.
#   - the one record was overwritten by every push. It is now one file per remote and branch, written atomically.
#
# THREE STATES (walk Tannen), because "unverified" used to mean two different truths:
#   verified        the remote answered and its tip is the sha this record names
#   not_on_remote   the remote answered and the branch is absent or at another tip
#   could_not_check the question could not be asked (ls-remote failed or timed out, the remote is not configured here, the
#                   local branch is missing). Never read as "did not land".
# A record is a statement about its OWN sha (walk Lamport): a reader trusts it only for that sha, never as "the latest",
# so two hook runs racing can cost a lookup and can never produce a false `verified`.
#
# WHAT STAYS (the original root cause, 2026-06-04, Aletheia): the harness reports a push command finished, not that the ref
# reached the remote. The check runs from the remote's own answer. FAIL-LOUD: an error, a timeout or an unreachable remote
# never writes `verified`; retries close only the replica race, never the fail-loud property.
#
# NAMED, NOT FIXED HERE: a push made by `divineos push` / divineos_push.sh has no literal `git push` in the command, so this
# hook never fires for it (those write PUSH_* events to the ledger). The two auto-push hooks pipe their own trigger's input
# (a letter write, no push command) into this verifier, so on those paths it verifies nothing. And nothing reads these
# records yet: step 2b (Aether's) is the reader.

INPUT=$(cat)

# This file's own folder, with Windows backslashes turned into slashes first: a hook started as `bash C:\...\hook.sh` has no
# `/` in $0, so ${0%/*} would hand back the whole file name and every source below would look in the wrong place and give up
# silently (found 2026-12-18 by the first run of the tests, which start it that way). The old hook found its library through
# git instead, which is why it never met this.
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

# The library next to THIS file, so the hook's interpreter and seat folder do not depend on which repo the push ran in.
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
mkdir -p "$RECORDS" 2>/dev/null || { echo "[verify-push] could not create $RECORDS; nothing recorded" >&2; exit 0; }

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

# A push with no remote named goes where GIT sends it, in git's own order (found by Aether's cold read 2026-12-18: his
# branches go to `vault`, and asking `origin` read a landed push as a miss): the branch's pushRemote, then
# remote.pushDefault, then the branch's upstream remote, then the only remote if there is exactly one. Anything else is a
# question this hook cannot answer, and it says so instead of guessing.
if [ -z "$REMOTE" ]; then
  REMOTE=$(git config "branch.$LOCAL_BRANCH.pushRemote" 2>/dev/null || git config remote.pushDefault 2>/dev/null || git config "branch.$LOCAL_BRANCH.remote" 2>/dev/null)
  if [ -z "$REMOTE" ] && [ "$(git remote 2>/dev/null | wc -l | tr -d ' ')" = "1" ]; then
    REMOTE=$(git remote)
  fi
fi

# Write ONE record, atomically (temp file then rename), named by remote and branch with every unsafe character encoded:
# a branch like aria/some-name must not make a subfolder (walk Schneier). Args: status reason sha.
write_record() {
  "$PYTHON_BIN" -c '
import hashlib, json, os, sys, tempfile, time
from urllib.parse import quote
records, remote, branch, status, reason, sha, remote_tip = sys.argv[1:8]
def part(text):
    # A file name is only a handle. A long remote (a URL, a path) expands under encoding past what Windows will create,
    # and the record then silently does not exist; so a long part becomes a short fingerprint, and the whole remote and
    # branch stay INSIDE the record. Readers match on those fields, never on the file name.
    encoded = quote(text, safe="")
    return encoded if len(encoded) <= 80 else "h-" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:24]
name = part(remote) + "__" + part(branch) + ".json"
fd, tmp = tempfile.mkstemp(dir=records, prefix=".", suffix=".tmp")
rec = {"status": status, "reason": reason, "branch": branch, "remote": remote, "sha": sha, "remote_tip": remote_tip,
       "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
with os.fdopen(fd, "w", encoding="utf-8") as fh:
    json.dump(rec, fh)
os.replace(tmp, os.path.join(records, name))
' "$RECORDS" "$REMOTE" "$REMOTE_BRANCH" "$1" "$2" "$3" "${4:-}" 2>/dev/null || echo "[verify-push] could not write the record" >&2
}

LOCAL_TIP=$(git rev-parse "refs/heads/$LOCAL_BRANCH" 2>/dev/null)
if [ -z "$LOCAL_TIP" ]; then
  write_record could_not_check "local branch $LOCAL_BRANCH not found" ""
  echo "[verify-push] COULD NOT CHECK: local branch $LOCAL_BRANCH not found" >&2
  exit 0
fi

# A remote that is not configured here (a URL, a typo) is never contacted: could_not_check, not a network call to whatever
# host the command names (walk Schneier).
if [ -z "$REMOTE" ]; then
  write_record could_not_check "no remote was named and git's own rules (pushRemote, pushDefault, upstream, a single remote) do not pick one" "$LOCAL_TIP"
  echo "[verify-push] COULD NOT CHECK: no remote named and none to infer" >&2
  exit 0
fi
if ! git remote get-url "$REMOTE" >/dev/null 2>&1; then
  write_record could_not_check "remote $REMOTE is not configured in this repository" "$LOCAL_TIP"
  echo "[verify-push] COULD NOT CHECK: remote $REMOTE is not configured here" >&2
  exit 0
fi

# The check itself. RETRY ONLY the answers that can be a replica race (no ref returned, tip differs): GitHub is eventually
# consistent, and a follow-up ls-remote can hit a replica that does not yet have a push that DID land (Aletheia 2026-06-04,
# caught dogfooding #90). A failed command is not retried: a network failure will not clear in two seconds.
PUSH_VERIFY_MAX_RETRIES="${PUSH_VERIFY_MAX_RETRIES:-3}"
PUSH_VERIFY_SLEEP="${PUSH_VERIFY_SLEEP:-2}"
attempt=1
REMOTE_TIP=""
LAST_REASON=""
while [ "$attempt" -le "$PUSH_VERIFY_MAX_RETRIES" ]; do
  LS_OUTPUT=$(timeout 15 git ls-remote "$REMOTE" "refs/heads/$REMOTE_BRANCH" 2>/dev/null)
  LS_EXIT=$?
  if [ "$LS_EXIT" -ne 0 ]; then
    write_record could_not_check "ls-remote failed (exit $LS_EXIT, possibly timeout) on attempt $attempt" "$LOCAL_TIP"
    echo "[verify-push] COULD NOT CHECK: ls-remote against $REMOTE failed (exit $LS_EXIT) on attempt $attempt" >&2
    exit 0
  fi
  REMOTE_TIP=$(printf '%s' "$LS_OUTPUT" | awk '{print $1}' | head -1)
  if [ -n "$REMOTE_TIP" ] && [ "$REMOTE_TIP" = "$LOCAL_TIP" ]; then
    break
  fi
  if [ -z "$REMOTE_TIP" ]; then
    LAST_REASON="branch $REMOTE_BRANCH not on $REMOTE (no ref returned)"
  else
    LAST_REASON="local tip $LOCAL_TIP != remote tip $REMOTE_TIP"
  fi
  [ "$attempt" -lt "$PUSH_VERIFY_MAX_RETRIES" ] && sleep "$PUSH_VERIFY_SLEEP"
  attempt=$((attempt + 1))
done

if [ -z "$REMOTE_TIP" ] || [ "$REMOTE_TIP" != "$LOCAL_TIP" ]; then
  write_record not_on_remote "$LAST_REASON (after $PUSH_VERIFY_MAX_RETRIES tries)" "$LOCAL_TIP" "$REMOTE_TIP"
  echo "[verify-push] NOT ON REMOTE after $PUSH_VERIFY_MAX_RETRIES tries: $LAST_REASON" >&2
  exit 0
fi

# Both tips match. THIS is the only path that writes `verified`.
write_record verified "the remote's tip is the local tip" "$LOCAL_TIP" "$REMOTE_TIP"
echo "[verify-push] verified: $LOCAL_BRANCH on $REMOTE as $REMOTE_BRANCH at $LOCAL_TIP" >&2
exit 0
