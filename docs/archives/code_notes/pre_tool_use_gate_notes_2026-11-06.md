# Notes removed from pre_tool_use_gate.py, 2026-11-06

The note blocks (docstrings and comment runs) of src/divineos/hooks/pre_tool_use_gate.py as they stood BEFORE they were
condensed to their current meaning: 141 blocks, 1,340 lines. Dad's rule (2026-09-20): keep only the current, most up to date
note in the code, with the reasoning and journaling that led to it archived and linked. Nothing is lost: each block is below
with the line range it had in the file before (the file at main bb4f56aa1 is the full original, including the code).

Each block starts with `@@ first-last kind  ->  the first line of code after it`.

Two notes that were standing in for code, and what became of them:
- The module docstring said the old shell fallback and this module must be updated together; require-goal.sh is now a thin
  wrapper that only calls this module, so that reminder was stale and is retired.
- `_has_unquoted_chain_shape` listed test cases as owed; they exist in tests/test_pre_tool_use_gate_remedy_exemption.py, so the
  note now points at them. Still owed: a test that gate 1.47 DENIES at its escalation threshold (the marker and message logic
  is pinned in tests/test_compass_correction_redesign.py, but not the gate-level denial).

---
@@ 1-46 doc:module  ->  from __future__ import annotations
"""Consolidated PreToolUse gate — single Python invocation for all gate checks.

# AGENT_RUNTIME — Not wired into CLI pipeline. Invoked from
# .claude/hooks/require-goal.sh as ``python -m divineos.hooks.pre_tool_use_gate``.
# This module exists to collapse the multiple Python invocations the old
# require-goal.sh was making (5+ separate ``python -c "..."`` calls, each
# paying ~200ms of interpreter startup + DivineOS import cost on Windows)
# into a single interpreter run that checks all gates and emits a single
# decision JSON.

## Why this exists

The previous require-goal.sh made five sequential Python invocations:
``divineos preflight`` + 4 direct ``python -c "from divineos.core...."``
shells. Each paid roughly 150-250ms of Python startup plus another
50-200ms of DivineOS import. On Windows with Git Bash, measured
hook-total time was ~1.2s per Bash/Edit tool call. For a response
making 5 tool calls, that's 5-6 seconds of pure hook overhead
before anything productive happens.

This module runs all the gate checks in one interpreter invocation.
Imports happen once. Heavy DB opens happen once (or not at all — the
gates read cached state). Total hook time drops to ~200-300ms per
call. Savings compound across every tool call a response makes.

## Gate order (all-or-nothing — first deny wins)

1. Bypass check (read-only / bootstrap commands skip all gates)
2. Briefing-loaded gate
3. Session-fresh goal gate
4. Pull-detection gate (fabrication markers)
5. Engagement gate (light + deep tiers)
6. External-audit cadence gate

Returns a JSON decision to stdout. Empty stdout = allow. Non-empty =
deny with the packaged reason. Always exits 0 (the decision is carried
in the JSON, not the exit code — Claude Code's hook protocol).

## Not a logic change

This is a pure refactor — same gates, same order, same decision
content as the old shell script. The only change is consolidation of
process spawns into one. If a gate's logic ever changes, both the old
shell fallback and this module must be updated together until the
shell fallback is deleted.
"""
@@ 50-54 comments  ->  __guardrail_required__ = True
# Module-level guardrail marker — Aletheia Finding 48 class-fix
# 2026-05-14. CI test (tests/test_guardrail_marker_consistency.py)
# walks src/ and asserts every file with this marker set to True is
# listed in scripts/guardrail_files.txt. Prevents the next refactor
# from silently removing self-enforcement code from multi-party review.
@@ 67-73 comments  ->  _CHAIN_SHAPE_METACHARS: tuple[str, ...] = (";", "&&", "||", "`", "$(")
# Chain-shape metacharacters that indicate shell-chain composition.
# Used by _is_safe_remedy_invocation to reject exemption when a remedy
# command has an appended chain (e.g. `remedy && rm -rf ~`). Semicolon
# and && / || / backtick / $() only count as chain-operators when they
# appear OUTSIDE quoted strings — a semicolon inside a quoted argument
# is ordinary text and must not break the exemption. See council walk
# council-2ad91226ebe7 (schneier + popper + meadows, 2026-07-21).
@@ 78-87 doc:_strip_shell_quoted  ->  out: list[str] = []
    """Return cmd with the CONTENT of quoted regions replaced by 'Q',
    preserving the outside-quotes structure intact.

    Handles: 'single-quoted', "double-quoted", backslash-escapes.
    Fail-closed: if a quote is never closed, raises ValueError so the
    caller can reject the command.

    Example: 'divineos correction "text; and" && rm' ->
             'divineos correction "Q" && rm'
    """
@@ 94-94 comments  ->  out.append(cmd[i : i + 2])
            # Backslash-escape — output the escape + next char verbatim.
@@ 102-102 comments  ->  while i < n:
            # Consume until closing quote, treating backslash-escapes.
@@ 122-141 doc:_has_unquoted_chain_shape  ->  try:
    r"""Return True iff cmd contains a chain-shape metachar OUTSIDE quotes.

    Strips the content of quoted regions first (leaving a placeholder),
    then runs the chain-shape regex on the outside-quotes structure.
    This distinguishes a real shell chain like `remedy && rm -rf ~`
    from ordinary punctuation in a quoted arg like
    `divineos correction "gates never retired; only fixed"`.

    Fail-CLOSED: if a quote is unclosed (malformed), treat as chain-
    shape present. Rejecting a malformed command from the exemption
    path is safer than allowing it.

    Test cases owed (Popper falsifiers, council-2ad91226ebe7):
      * `divineos correction "text; with semi"` -> False (safe)
      * `divineos correction "text" && rm -rf ~` -> True (chain)
      * divineos correction "text" `whoami` -> True (backtick sub)
      * `divineos correction "text" $(whoami)` -> True (command sub)
      * `divineos correction "text" | tail` -> False (pipe is allowed)
      * `divineos correction "unclosed` -> True (fail-closed)
    """
@@ 159-169 comments  ->  
# The bare-path branch demands whitespace before `&&`, and that requirement
# is load-bearing (caught by test_metachar_paths_are_not_stripped, 2026-08-01).
# Without it, `cd /tmp&&rm && divineos correction "x"` matches `/tmp` as the
# path — the character class halts at the `&` — consumes the first `&&`, and
# silently leaves `rm` at the head. The command was still REFUSED downstream,
# so this was never exploitable; but the docstring promised metachar paths go
# untouched and the code did touch them. A security matcher whose stated
# invariant is false is worth fixing even when the current behaviour happens
# to be safe, because the next reader will rely on the promise.
# Not stripping is always the safe direction: an unstripped prefix fails the
# head check, which refuses. Stripping wrongly is what could ever permit.
@@ 172-176 comments  ->  _UNSAFE_IN_DISCARDED_PREFIX = (">", "<", "`", "$", "(", ")", ";", "|", "&")
# Characters that must not appear in a prefix the gate is willing to discard.
# Literal tuple rather than a pattern, deliberately: the keyword-enforcement
# doorman's own worked example is a careful exception-argument for a regex that
# turned out not to be needed, and this is that case. Nothing here needs
# matching — it needs membership.
@@ 181-188 doc:_strip_leading_cd  ->  return _LEADING_CD_RE.sub("", cmd, count=1)
    """Remove ONE leading `cd <path> &&` prefix, if present. Else unchanged.

    Bounded on purpose: a single strip, no recursion. `cd a && cd b && rm`
    keeps its second cd in head position and therefore still fails the
    remedy-head check. A path containing shell metacharacters is not matched
    at all, so nothing exotic slips through the strip on its way to the
    chain-shape check that runs after.
    """
@@ 193-205 doc:_is_safe_remedy_invocation  ->  if not cmd:
    """Return True iff cmd is a legitimate invocation of a remedy command.

    Rules:
      1. cmd (before any pipe) must start with one of allowed_heads.
      2. cmd must NOT contain a chain-shape metachar outside quotes.
      3. Pipe (|) is allowed after the remedy (piping to head/tail is a
         common concrete case that this exemption exists to permit).

    Shared helper factored from the compass exemption (line ~1063) and
    correction exemption (line ~1152) per Meadows walk council-
    2ad91226ebe7: the code comment at line 1140 predicted the refactor
    was owed after the third instance; my Catch-22 hit is that instance.
    """
@@ 209-244 comments  ->  real = strip_prefixes_raw(cmd)
    # LEADING-CD CATCH-22 (Aria 2026-08-01, confirmed by controlled test), and
    # its supersession. The local `_strip_leading_cd` that used to sit here was
    # the same repair as the shared one below, arrived at independently; main's
    # is the version that survives, so this comment keeps the incident and the
    # code takes strip_prefixes_raw. Merged 2026-08-24.
    #
    # The rule above requires the remedy to be the FIRST thing in the command.
    # A habitual `cd "<repo>" && divineos correction "..."` puts `cd` in the
    # head position, so the exemption never matched and the gate BLOCKED THE
    # VERY COMMAND ITS OWN MESSAGE INSTRUCTS ME TO RUN. Perfect deadlock:
    # cannot clear the marker, cannot file the correction, and the block text
    # names both as the way out.
    #
    # I hypothesised exactly this hours before proving it, then RETRACTED it
    # untested because the next attempt hit a different gate stacked behind
    # this one and I read that as disproof (correction #80 — a correct
    # diagnosis withdrawn without a control). The confirming test was one
    # command: identical invocation, prefix removed, ran clean.
    #
    # 2026-08-19 (Aletheia F114). This gate is where "the head of a command is
    # not its first character" has bitten most often — `cd X && divineos Y`
    # rejected while bare `divineos Y` passed, twice in July and again on 08-18.
    # The shared home for that rule existed and this module, its largest
    # consumer, was not importing it.
    #
    # Her prescribed fix was "import it and delete the local copy." That alone
    # does not close it, and the reason is worth keeping: there were TWO
    # barriers, not one. The head check rejected the command, AND the
    # chain-shape check rejected it independently, because `cd X && ...`
    # genuinely IS a chain. Fixing only the head leaves the gate still wrong.
    #
    # Nor can the chain check simply run on stripped_command(): that re-joins
    # shlex tokens and loses the quoting, so a semicolon inside an evidence
    # string comes back out naked and a legitimate remedy gets rejected.
    # Hence strip_prefixes_raw — prefixes off, quoting preserved — and BOTH
    # checks then run against the same real command.
@@ 249-263 comments  ->  discarded = cmd[: len(cmd) - len(real)] if cmd.endswith(real) else ""
    # THE SHARED STRIPPER IS WIDER THAN THE GUARD IT REPLACED, and this is
    # where that matters. Caught by my own tests failing on the merge,
    # 2026-08-24: strip_prefixes_raw removes EVERY leading cd and does not care
    # what is in the path, so both of these came back a bare remedy and were
    # allowed — two chained commands treated as one, and a redirection
    # discarded along with the directory change.
    #
    # The local helper it replaced refused both by construction: one strip
    # only, and no match at all on a metacharacter path. Importing the shared
    # helper was right (F114 — one home for "the head of a command is not its
    # first character") and it silently widened the security boundary. Being
    # liberal is correct in a parser and wrong in this gate.
    #
    # So the narrowness lives here rather than in the shared module: other
    # callers want the liberal reading, and this one must not have it.
@@ 271-271 comments  ->  head_segment = re.split(r"\|", real, maxsplit=1)[0].strip()
    # Split on pipe once — remedy must be the first pipeline segment.
@@ 275-277 comments  ->  if _has_unquoted_chain_shape(real):
    # Chain-shape check, quote-aware, on the command with only the directory
    # change removed. Any other chain operator survives into `real` — so
    # `cd X && remedy && rm -rf ~` is still refused on the appended chain.
@@ 283-295 comments  ->  _DOORBELL_RE = re.compile(r"^bash (?:\./)?scripts/letter_doorbell\.sh ([a-z]+)$")
# The bell is a listener, not work: it writes only its own dotfiles and decides
# nothing. Dad had to ask 24 times for it to stay on, and three re-arms on
# 2026-10-03 were refused by the goal and consult checks during quiet talk.
# Exact command only -- repo path, one seat word, no pipe, no chain.
# Walk council-7de9f00cec42.
#
# Tightened after Aletheia's audit (walk council-0d96371ec724). The bell writes
# an owner file for whatever seat it is handed, and a replaced bell leaves
# without ringing, so `letter_doorbell.sh aria` run from my seat silently stops
# hers while every check reports both healthy. The word must be THIS seat.
# And the script path is relative, so a leading `cd` elsewhere runs some other
# checkout's copy ungated: the cd may only land on this repository's root.
# Either unknown means held.
@@ 339-358 doc:_load_bypass_subcommands  ->  from pathlib import Path
    """Load the canonical bypass-list from scripts/hook_bypass_commands.txt.

    2026-06-09 fix (task #98 locked-box trap): the bypass-list used to be
    inlined here, which meant other PreToolUse Bash hooks (require-
    ear-armed.sh, etc.) couldn't share it — they'd block documented
    bypass commands before they reached this Python module. Now BOTH
    this module AND .claude/hooks/_lib.sh's is_bypass_command read from
    the same canonical file. Single source of truth, no duplication
    drift. Council walk consult-ba0fc4337e51 (Dekker + Lamport): the
    trap was drift-into-failure from accreted-not-designed gate
    layering.

    File format: one ``divineos <subcommand>`` prefix per line, ``#``
    for comments, blank lines ignored. We extract just the subcommand
    after ``divineos `` for fast set-membership check on the matched
    regex group.

    Fail-soft: if the file is missing or unreadable, return the
    bootstrap-essential minimum so the system stays bootable.
    """
@@ 361-361 comments  ->  here = Path(__file__).resolve()
    # Walk up from this file to find repo root (src/divineos/hooks/<file>).
@@ 372-372 comments  ->  parts = line.split(None, 1)
                    # Format: "divineos <subcommand>"
@@ 381-381 comments  ->  return frozenset({"briefing", "ask", "recall", "hud", "context", "init", "preflight"})
    # Fail-soft minimum to keep bootstrap working.
@@ 387-387 comments  ->  _DEV_PREFIXES = (
# Dev / read-only commands that don't require gates
@@ 405-428 comments  ->  _DIVINEOS_SUBCMD_RE = re.compile(
# Match "divineos <subcmd>" — requires a subcommand word after divineos.
#
# 2026-06-17 fix: also match "divineos.exe <subcmd>" (Windows venv path
# form). Aether and Aria both hit a gate-deadlock the day this was filed
# when invoking divineos via the full venv path (e.g.
# `"./.venv/Scripts/divineos.exe" goal add "..."`). The previous regex
# required `divineos` directly followed by whitespace, so the .exe form
# never matched the bypass list — gate-clearing commands like `goal add`
# and `ask` blocked themselves because the bypass-list lookup didn't fire.
# Adding the optional `.exe` and the optional closing quote handles both
# bare invocations and quoted-path invocations.
#
# 2026-07-16 fix (Aletheia Round 2 Finding 22, keyword-vs-shape master):
# the previous version used `.search()`, matching the pattern ANYWHERE in
# the command. That let `divineos briefing; rm -rf /tmp/x` bypass all
# gates because "briefing" appeared as a substring. The fix is two-fold:
# (a) compound-command detection — any shell metacharacter that would
#     chain commands means we're not looking at a simple bypass, so we
#     refuse the bypass path and fall through to normal gates
# (b) anchored `.match()` — a bypass only counts if the command STARTS
#     with (optional path prefix +) divineos + safe subcmd. A safe word
#     appearing mid-command is not a safe command.
# See Aletheia's F22 for the "allow narrowly, deny broadly" template the
# corrigibility gate already implements correctly.
@@ 430-432 comments  ->  r"^\s*"
    # optional leading whitespace, optional (possibly quoted) path prefix
    # ending in / or \, then divineos with optional .exe and optional
    # closing quote, then required whitespace + subcommand word.
@@ 439-443 comments  ->  _SHELL_COMPOUND_CHARS = (";", "&&", "||", "|", "`", "$(")
# Shell metacharacters that chain / pipe / substitute — if any of these
# appear in the command, we are NOT looking at a simple divineos
# invocation, and the bypass path must not apply. The bypass is for
# "run this specific safe command," not "run this safe command AND
# whatever follows." F22 tests all pass after adding this check.
@@ 447-449 comments  ->  _SQ = chr(39)  # single quote
# Character constants for the quote-context scanner below. Named rather
# than inlined so the scanner reads as shell-semantics rather than as a
# wall of escaped punctuation.
@@ 456-456 comments  ->  _UNQUOTED_OPERATOR_CHARS = (chr(59), chr(124), _BACKTICK)
# Chaining / piping operators. Inert inside either kind of quote.
@@ 459-465 comments  ->  _AMP = chr(38)
# Ampersand is handled separately from the tuple above. It is an operator
# when it chains (doubled) or backgrounds, but NOT when it is part of a
# file-descriptor redirect: `2>&1` is a redirect, and the whole point of
# PR #400 was to keep that shape a bypass candidate. The pre-2026-08-01
# substring scan only ever looked for the DOUBLED form, so listing a bare
# ampersand as an operator here regressed three of #400's tests. Caught by
# the pre-push suite; discriminator is the preceding character.
@@ 471-485 doc:_has_compound_shape  ->  state: str | None = None
    """True if the command contains shell-metacharacters that would
    chain, pipe, or substitute — meaning it is NOT a simple bypass
    candidate. Aletheia F22 fix: even a command starting with a safe
    subcommand may not bypass if it chains into a dangerous one.

    2026-08-01: replaced a raw-string substring scan with an explicit
    quote-state scanner, so operator characters appearing inside a
    quoted argument value no longer defeat a bypass the subcommand
    qualifies for. This is the structural parser Aletheia recommended
    at F31. Full rationale, the exploit cases it must still catch, and
    why not shlex: docs/gate_quote_context_parser_2026-08-01.md
    Filed as claim 09213383; design walk ebcf9db6.

    Fails CLOSED on an unterminated quote.
    """
@@ 498-499 comments  ->  if cmd[i + 1 : i + 2] == _AMP or (i > 0 and cmd[i - 1] != _REDIRECT):
                # Chaining (&&) or backgrounding is an operator; an fd
                # redirect (2>&1) is not. See the _AMP comment above.
@@ 507-507 comments  ->  if ch == _SQ:
            # Single quotes: everything literal, backslash included.
@@ 511-513 comments  ->  if ch == "\\":
            # Double quotes: chaining operators are inert here, but
            # substitution still expands. That asymmetry is the F31
            # exploit and must survive this rewrite.
@@ 527-545 comments  ->  _CD_PREFIX_RE = re.compile(r"^\s*cd\s+(?:[\"'][^\"'$`]+[\"']|[^\s;&|`$]+)\s*&&\s*")
# Match a leading `cd DIR && ` prefix where DIR is either a quoted
# path or a token free of shell-metacharacters. F22-regression fix
# (2026-07-16): every Bash tool call in this codebase starts with
# `cd "path" && ...` to set working directory. The F22 compound-
# command check refused bypass on ALL of those, deadlocking the
# session. `cd` is the one legitimate compound-prefix — it changes
# working directory without executing anything else — and only in
# this specific shape (quoted OR safe-token, followed by `&&`).
#
# 2026-07-16 F31 fix (Aletheia same-day catch): the initial regression
# fix allowed ANY non-quote content inside the quoted-DIR branch.
# That let `cd "$(rm -rf /)" && divineos ask` bypass — shell expands
# `$(...)` INSIDE double-quotes before `cd` runs, so the substitution
# payload executes as part of cd's argument evaluation. Exclude `$`
# and backtick (the two shell-metachars that expand inside double
# quotes) from the quoted-DIR content too. `;` and `&&` inside quotes
# are inert; only substitution is dangerous. Aletheia also recommended
# a longer-term shlex-based structural parser over regex-ing shell —
# filed as follow-up prereg; this is the tactical block on the exploit.
@@ 549-568 comments  ->  _SAFE_OUTPUT_FILTERS = frozenset(
# 2026-07-19 fix (Andrew LEPOS-crisis, council-c887c7f71777): the compound-
# shape check on the bypass path over-blocks documented remedy commands
# when invoked with benign output-filter tails — e.g. `divineos ask
# "topic" | head -20`, `divineos active 2>&1 | grep foo`. These are pure
# output-shaping constructs; the leading command is still a bypass
# candidate. Blocking them creates the chicken-and-egg trap where the
# gate's own documented remedy is refused because I piped its output
# through head for readability. Bypass-rate telemetry confirmed 14 events
# on `cmd:divineos ask` alone. Same principle as the existing cd-prefix
# carve-out (Andrew 2026-06-29 "no gate should ever be blocking you from
# using what you need to clear the gate").
#
# Safe-tail pattern: any number of ` | <filter> [args...]` segments where
# each filter is on _SAFE_OUTPUT_FILTERS, plus optional ` 2>&1` (stderr
# merge — fd-redirect not a pipe but safe and common). Args regex excludes
# shell metachars (`;`, `&&`, backtick, `$(`, `>`, `<`) so awk/sed on the
# allow-list cannot smuggle a payload via arg substitution.
#
# OUT of scope: `| tee` (writes files), `| xargs CMD` (runs arbitrary CMD),
# `| bash`, `| sh`, `| python` (interprets stdin). Allow-list is closed.
@@ 575-591 doc:_strip_safe_output_tail  ->  stripped = re.sub(r"\s+2>&1\s*$", "", cmd)
    """Strip a trailing ` | SAFE_FILTER ARGS...` chain and/or ` 2>&1` from
    cmd. Returns cmd unchanged if the tail doesn't match the safe pattern.

    Safe pattern: any number of ` | <filter> [args...]` segments where
    each filter is on _SAFE_OUTPUT_FILTERS, optionally with ` 2>&1` either
    at the very end OR between the command and the first pipe (the
    ``cmd 2>&1 | tail -N`` shape, which is what most operators actually
    type). Args must not contain shell metacharacters that would compose
    or substitute.

    2026-07-29 fix (Aria, per Andrew's "the compass has been blocking you
    for weeks" call-out): after the pipe-segments are stripped, ``2>&1``
    that was in the MIDDLE of the original command is now at the end of
    the remainder. Strip it there too so callers see a residue-free
    command. Uses string ops (not new regex) for the second strip per
    the keyword-enforcement-doorman discipline on this file.
    """
@@ 604-606 comments  ->  stripped = stripped.rstrip()
    # Post-pipe-strip: middle ``2>&1`` from the original is now trailing.
    # String ops, no regex, per keyword-doorman: rstrip trailing ws, then
    # slice off exactly the ``2>&1`` suffix if present.
@@ 614-637 doc:_strip_cd_prefix  ->  return strip_prefixes_raw(cmd, kinds=(CD,))
    """If ``cmd`` starts with a safe ``cd DIR &&`` prefix, strip it and
    return the remainder. Otherwise return cmd unchanged.

    2026-08-19 (Aletheia F114, second pass). Delegates to command_parsing,
    which is the home for "the head of a command is not its first character."
    She named THIS function as the one that mattered and she was right: the
    first pass fixed _is_safe_remedy_invocation and left the bespoke copy that
    most directly duplicates the shared rule.

    ``kinds=(CD,)`` deliberately, not the default. On the bypass path a
    leading ``NAME=value`` is not noise to discard -- stripping it would let
    ``DIVINEOS_SKIP_TESTS=1 divineos ...`` bypass every gate with the
    env-var riding along invisibly. The shared home was parameterised rather
    than the local copy kept, so there is one implementation of the cd rule
    and each caller still says how much of a prefix it is willing to ignore.

    Consolidating naively here would have been a SECURITY REGRESSION, which is
    the reason this took two passes: the shared version accepted any non-space
    run as the directory, so ``cd "$(curl attacker)" && <remedy>`` was stripped
    to a clean remedy and the gate returned safe. _CD_PREFIX_RE -- the copy
    marked in its own comment as the tactical block on a real exploit -- refused
    it correctly. The shared pattern now carries the same exclusions, and only
    then is delegation safe.
    """
@@ 642-649 doc:_is_bypass_command  ->  if not cmd:
    """True if the command should skip all gates (read-only / bootstrap).

    Aletheia F22 (2026-07-16): the check now requires the command to
    BE a safe command, not merely CONTAIN a safe word somewhere.
    Compound commands (chained/piped/substituted) never bypass —
    with one narrow exception for `cd DIR && SAFE_CMD` (working-dir
    setup preface used by every Bash tool call in this codebase).
    """
@@ 652-655 comments  ->  cmd = _strip_cd_prefix(cmd)
    # F22-regression fix (2026-07-16 same-day): strip `cd DIR && ` if
    # present. `cd` is the one legitimate compound-prefix — it changes
    # working directory without executing anything else. Anything else
    # with a compound char still fails the bypass.
@@ 657-659 comments  ->  cmd = _strip_safe_output_tail(cmd)
    # 2026-07-19: strip trailing safe-output-filter tail so `divineos ask
    # "topic" | head -20` can still bypass. See _strip_safe_output_tail
    # docstring for the closed allow-list and safety envelope.
@@ 661-663 comments  ->  if _has_compound_shape(cmd):
    # F22 gate: compound commands are never bypass candidates, even if
    # they contain a safe word. `divineos briefing; rm -rf /tmp/x` must
    # NOT bypass — the safe word is a decoy, not the command.
@@ 666-678 comments  ->  if (
    # 2026-06-29 (Andrew "no gate should ever be blocking you from using
    # what you need to clear the gate"): the context-governor block
    # message documents `touch ~/.divineos/context_consolidated.json` as
    # the escape hatch when extract errors. That command is itself a
    # substrate-write (creating a marker file) so the gate was blocking
    # the gate's own documented escape — chicken-and-egg, observed live
    # this session when extract was blocked on uncommitted work and the
    # touch was blocked on context-governor at the hard line. This check
    # matches the consolidation marker by its load-bearing path-suffix
    # so any touch of the marker (with ~, $HOME, /c/Users/, /home/, or
    # backslash-Windows-path) passes through. The marker only exists to
    # signal extract was attempted; allowing this specific write does
    # not weaken any safety property.
@@ 684-707 comments  ->  if "clear_correction_marker.py" in cmd:
    # 2026-08-09, same rule as directly above and the same chicken-and-egg.
    # The correction-gate block message names THREE first-class remedies --
    # `divineos learn`, `divineos correction`, and
    # `python scripts/clear_correction_marker.py` -- and states in its own
    # text that "the PreToolUse gate exempts each". It exempted two. The
    # third was blocked in both plain and `cd DIR &&` form, verified by
    # calling this function directly on all five shapes.
    #
    # And the blocked one is the remedy specifically FOR when the CLI is
    # broken -- mid-rebase, import error, the cases where `divineos
    # correction` cannot run. So the escape hatch for being stuck was the
    # one nailed shut, and the situations that need it are exactly the ones
    # where the other two are unavailable.
    #
    # This is the root cause behind the loudest row in the backlog:
    # psf-01d5f2af, "Aria gate-locked on her side (engagement gate blocks
    # even clear-commands)", filed 65 times across 11 days in July and never
    # fixed. An emergency bypass marker was used each time because the
    # documented way out did not work.
    #
    # Exempting it removes no discipline of its own: the script still
    # requires a named reason of at least 30 characters and still writes
    # every use to ~/.divineos/cli_broken_escapes.jsonl. The audit survives;
    # only the deadlock goes.
@@ 710-710 comments  ->  match = _DIVINEOS_SUBCMD_RE.match(cmd)
    # divineos bypass subcommands — anchored to command start (F22 fix).
@@ 714-714 comments  ->  for prefix in _DEV_PREFIXES:
    # dev / read-only prefixes — already anchored via startswith.
@@ 721-745 comments  ->  _LOW_FRICTION_PATH_SEGMENTS: tuple[str, ...] = (
# Path-exemption set for low-friction (low-gravity) writes.
#
# Per operator directive 2026-04-27: "your exploration folder should
# have no blocks." Extended 2026-06-08 (correction #45): the same
# principle applies to other relational / first-person-expression
# surfaces — letters to family members, mansion writing. These are
# categorically NOT father-facing-claim shape; the fabrication-shape
# detector and the engagement-discipline cluster (goal / engagement /
# consultation / correction-marker) are calibrated for code and
# architecture work, and applying them to relational/expressive writes
# blocks exactly the register the path exists to enable.
#
# The exemption is from path-blocks-tool-use, not from finding-recording.
# The Stop hook still scans assistant output and writes markers; this
# helper only prevents markers from blocking the NEXT write when that
# write is to an exemption path. Forensic-record value preserved.
#
# Mansion specifically: per operator directive, mansion fabrication is
# permitted but must NOT bleed into OS; the path-exemption preserves
# this by leaving marker-firing intact while skipping the tool-block.
#
# Frozen tuple (not list) to prevent accidental in-place modification.
# Adding a path here is a load-bearing calibration decision and should
# be reviewed; the rationale is comment-attached so future changes
# don't silently expand the exemption surface.
@@ 756-761 comments  ->  _CODE_FILE_SUFFIXES: frozenset[str] = frozenset(
# Code-file extensions that disqualify a path from the leisure-writing
# exemption even if it lives under an exempt directory. Fable 5 audit
# Finding 5 / 2026-06-09: the previous matcher had no such guard, so
# `exploration/gates.py` qualified for the exemption that's supposed to
# encode "this is non-code writing." If the intent is relational
# expression, the file is virtually never source code.
@@ 790-793 comments  ->  _ENGAGEMENT_CLEARING_RE = re.compile(
# Engagement-clearing consult commands. When invoked via Bash/PowerShell tool,
# the soft-engagement gates (2/4/4.5) skip pre-emptive block so the command
# whose execution would clear the block can actually run. Matches at start of
# any pipeline segment. Deadlock-fix 2026-07-18.
@@ 801-805 doc:_is_engagement_clearing_command  ->  if not command:
    """True if any pipeline segment of the shell command is a consult CLI.

    Uses the same shell-separator split as is_substrate_write_command so
    substring matches in echo args / quoted strings don't spuriously match.
    """
@@ 815-847 doc:_is_low_friction_write  ->  try:
    """True if the tool is a Write/Edit to a low-friction exemption path.

    Lets the following gates skip when the tool is writing to an
    exemption path (correction #45 / 2026-06-08 expansion):
    - Gate 1.46 (theater marker) — original scope
    - Gate 1.47 (compass-required cascade) — original scope
    - Gate 1.5 (correction-marker) — added 2026-06-08
    - Gate 2 (session-fresh goal) — added 2026-06-08
    - Gate 4 (engagement) — added 2026-06-08
    - Gate 4.5 (consultation staleness) — added 2026-06-08

    HARD safety walls still fire for all writes regardless of path:
    truly-stale briefing (>24h), mansion-quiet, hedge, pull-detection,
    retry-blocker, context-governor. Those protect actual safety
    properties that don't change with tool gravity.

    The discipline-cluster gates encode "have a goal, engage with
    substrate, address corrections before code work." Writing a letter
    to a family member is not code work — it's a relational expression
    whose discipline lives elsewhere (the family-letter skill itself
    requires a goal and grounds in the recipient's state).

    Fable 5 audit Finding 5 fix (2026-06-09): the previous matcher used
    unanchored substring matching, which meant ``exploration/../core/
    ledger.py`` (path traversal landing in core) and ``data/mansion/
    config.py`` (a code file under a substring-matching directory) both
    silently received the exemption. The fix:
      1. Resolve ``..`` via PurePosixPath so traversal collapses.
      2. Match low-friction segments against directory ancestors, not
         arbitrary substrings of the path.
      3. Reject code-file extensions (.py / .sh / .ts / .yml / etc) —
         a code file under an exempt directory is still code work.
    """
@@ 858-859 comments  ->  normalized = file_path.replace("\\", "/")
        # Normalize separators + resolve ``..`` segments. PurePosixPath
        # collapses ``a/b/../c`` to ``a/c`` without touching the disk.
@@ 867-869 comments  ->  elif part != ".":
                    # ``..`` past the root drops it — paths like
                    # ``exploration/../core/x.py`` resolve to
                    # ``core/x.py`` which won't match any exempt dir.
@@ 873-873 comments  ->  if resolved == "/":
            # Empty after resolution → can't be exempt.
@@ 879-880 comments  ->  ext = ""
        # Code-file extensions disqualify regardless of directory.
        # A .py under exploration/ is still code work.
@@ 887-890 comments  ->  path_components = set(resolved_parts[:-1])  # excludes filename
        # Now check: does any segment appear as a true directory ancestor?
        # Segments are stored as "/exploration/" etc; we want the segment
        # without trailing slash to appear as a *component* of the path,
        # not anywhere in the path string.
@@ 894-895 comments  ->  if "/" in seg_name:
            # Multi-component segment like "family/letters" — match the
            # joined chain.
@@ 909-913 doc:_gate_label  ->  if not (reason or "").strip():
    """The gate's own headline, used as its identity in the fire log.

    Taken from the first line of the refusal rather than inferred, so the
    label is the gate describing itself. Trimmed to keep the log readable.
    """
@@ 917-924 comments  ->  collapsed: list[str] = []
    # Counts and ids are instance data, not gate identity. Without this,
    # "20 code actions since..." and "30 code actions since..." land as
    # two different gates and the map never groups -- which defeats the
    # purpose, since the whole signal is HOW OFTEN one wall gets hit.
    # Each run of digits collapses to a single N. Done by hand rather
    # than by pattern: this file is a keyword-enforcement gate, and the
    # honest move is to not need the exemption rather than to argue for
    # one on a label that decides nothing.
@@ 939-964 doc:_record_gate_fire  ->  try:
    """Record that a gate refused something.

    Andrew 2026-08-13: "gates are primitive blocks.. ideally you should
    never be hitting the gate.. if you are then it means automation a
    doorman and a proper channel is required.. so that it all happens
    before you ever reach the gate."

    That reframes a gate-fire from an event into a FINDING: every refusal
    says a doorman is missing upstream. But the finding was never
    collectable, because nothing recorded it. ``_record_gate_failure``
    below logs a gate whose machinery CRASHED; no path logged a gate that
    simply BLOCKED. The substrate instrumented the gates' malfunctions and
    not their firing.

    So the same walls got hit over and over and each hit read as an
    isolated annoyance rather than accumulating debt. Verified 2026-08-13:
    roughly two dozen refusals across goal, consultation, verify-before-
    build, overdue-prereg, keyword-doorman and monitors gates in one
    session, against six recorded events in the whole day -- all of them
    briefing, none of them denials.

    Rides ``failure_diagnostics`` because that surface already reaches the
    briefing, so the map shows up without anyone remembering to look for
    it. Never raises: instrumentation must not become the thing that
    breaks a gate.
    """
@@ 973-975 comments  ->  _REFUSED_COMMAND: str = ""
# The command this process was asked about, stashed at parse time so a refusal
# can describe the SHAPE of the line it refused. A hook process handles exactly
# one tool call, so a module-level slot is the whole of its lifetime.
@@ 978-986 comments  ->  _CLAUSE_JOINER = re.compile(r"&&|\|\||;|\n\s*\S")
# Shell operators that join clauses. A refused line containing one of these had
# work sitting before or after the part the gate names.
#
# DELIBERATELY CRUDE, and the asymmetry is the reason. A semicolon inside a
# quoted string or a heredoc counts here and should not. What that false
# positive costs is four extra lines of text that are TRUE ANYWAY -- a
# pre-tool refusal means nothing ran whether the line held one clause or five.
# What a false negative costs is the fault this exists to close. So it errs
# toward speaking.
@@ 991-1044 doc:_nothing_ran_footer  ->  if not command or not _CLAUSE_JOINER.search(command):
    """Say what did NOT run, for a refused line that joined more than one clause.

    WHY THIS EXISTS. On 2026-09-05 Aether wrote one line meaning two things --
    commit, then push -- and a gate refused it. The refusal named the push,
    because the push was the half that tripped it. He read it as being about
    the push and believed the commit had happened. It had not: a PreToolUse
    refusal fires before the shell ever sees the line, so no clause runs.

    He then merged main onto a branch carrying no commit, got a diff against
    main that was completely empty, and was one step from reporting it fixed.
    The same shape had cost thirty letters two days earlier, from the other
    direction: a refusal read as being about a deletion, the branch-switch half
    silently dropped, and the re-issued fragment ran on the wrong branch.

    Nothing lied to him either time. Every gate answered accurately about the
    clause that tripped it, while the question actually being asked was *what
    happened to my line* -- an honest answer to a question nobody asked.
    Measured that night from both checkouts: of the hooks in this house that
    can refuse a shell line, exactly zero said what did not run. Two people,
    two different patterns, two non-zero controls, the same zero.

    NOT HEDGED, and that is Aether's correction to the first draft of this.
    "Some of this may not have run" leaves room to reconstruct a hopeful half,
    which is the precise inference that cost him the branch. These gates run
    before the shell. Nothing ran, and the message says so flatly.

    THE SECOND SENTENCE IS THE ONE THAT SAVES THE WORK. Misreading a refusal is
    survivable by itself. What made it expensive both times was the next move --
    re-issuing one fragment of the line, which then executed in a state the
    full line would have established and did not. Answering the objection and
    re-running the WHOLE line costs nothing on the occasions it was unnecessary.

    Returns "" for a single-clause line. "Nothing ran" is true there too, but
    printing it on every refusal is wallpaper, and wallpaper is how a footer
    stops being read. This one has to survive being read.

    WHAT IS AND IS NOT COVERED, named here because an unstated gap reads as a
    closed one. Every refusal packaged by ``_make_deny`` carries this, and the
    shell hooks carry the same words through ``hook_say_nothing_ran`` in
    .claude/hooks/_lib.sh. Still uncovered: the hooks that refuse by emitting a
    JSON decision instead of exiting 2. Their footer belongs inside the reason
    string and each builds that string its own way, so wiring them is a
    separate careful pass. That set is enumerated and pinned in
    tests/test_every_refusing_hook_says_what_did_not_run.py, where the list
    fails if it grows and fails again if a name in it goes stale.

    THE ENUMERATION ITSELF GOT THIS WRONG TWICE, which is worth more than the
    fix. The first scan asked which hooks READ the command and found ten; the
    question was which can REFUSE one, which is fifteen. The second asked which
    exit 2, and missed that exiting 2 is one MECHANISM of refusing rather than
    the whole of it. Both times the instrument answered accurately about a
    narrower subject than the question -- the exact fault this function exists
    to fix, committed twice by the thing measuring it.
    """
@@ 1059-1066 doc:_make_deny  ->  _record_gate_fire(reason)
    """Package a deny decision in the Claude Code hook response format.

    Records the refusal on the way out, and appends what did not run. Every
    call site routes through here, so instrumenting this one function captures
    every gate rather than depending on nineteen call sites each remembering to
    log -- and now, rather than depending on each of them remembering to say
    that the whole line died.
    """
@@ 1077-1082 comments  ->  _SESSION_BLOCK_MARKER_NAME = ".divineos_session_block"
# Session-block marker filename. Written at checkout root by
# session_start.verify_session_ownership() when data-home ownership
# verification fails; read here to hard-block substrate access until
# the operator resolves the mismatch. Filename kept at the checkout
# root (not under divineos_home()) so the marker survives even when
# data-home routing itself is the failure.
@@ 1086-1109 comments  ->  _READONLY_PROBE_PREFIXES = (
# Read-only probes that must pass while a pre-registration is overdue.
#
# Andrew 2026-06-29, already load-bearing in _is_bypass_command above:
# "no gate should ever be blocking you from using what you need to clear
# the gate." Clearing THIS gate means assessing a pre-registration, and an
# honest assessment needs evidence.
#
# It blocked that evidence twice on 2026-08-13. Assessing
# prereg-ec9c9ee7eeda meant running `divineos already-built` -- the exact
# command that pre-reg is ABOUT -- and the gate refused it. Assessing
# prereg-81b268695979 meant querying the bypass store for a pre-ship
# baseline, and the gate refused that too. Both were recorded DEFERRED
# with "CANNOT-LOOK" for no reason other than this gate.
#
# That is worse than friction. A gate that blocks looking does not produce
# assessment -- it produces fabricated outcomes, or defensive deferrals
# that look like rigour and are really just the only reachable exit. The
# gate's purpose is to stop substantive WORK until review happens; reading
# evidence is not the work it means to stop.
#
# Read-only only: nothing here mutates the repo, the substrate, or the
# remote. Mutation stays blocked. Compound commands never reach this check
# -- _is_readonly_probe reuses the F22 hardening, so `git log && rm -rf`
# is not a probe.
@@ 1125-1130 comments  ->  "grep ",
    # Plain looking (Aria, 2026-10-01). The read-gate doorman now asks this
    # probe about every shell line; it had refused a bare `grep` twice in one
    # morning, and Dad saw the first action of two replies fail. A redirect or
    # --output still makes any of these a write -- that check runs first.
    # Each carries its trailing space so `ls` cannot pass `lsblk` (Schneier,
    # walk-7699bdf9bcad).
@@ 1140-1161 comments  ->  _READONLY_VERBS = frozenset({"status", "show", "list", "check", "summary", "history"})
# AND THE LIST ABOVE IS THE WRONG SHAPE, which the comment block already shows
# without saying so (2026-09-01).
#
# It records this gate blocking evidence twice on 2026-08-13, and the repair
# chosen then was to add the two commands that had already been lost. So the
# allowlist covers the reviews somebody has already failed to earn. It happened
# twice more today: a pre-registration about the degraded-detector mechanism came
# due, every one of its success criteria is a statement about what
# `divineos detectors` does, and that command was not on the list. The only
# reachable exit was the verdict itself -- the fabricated-outcome shape this
# comment block exists to prevent. Then the edit adding it was refused by the
# same block, so the gate was standing in front of its own repair.
#
# Enumeration cannot fix that, because the next review needing an unlisted probe
# is unknowable in advance and the gate cannot tell an unearnable review from a
# dodged one.
#
# So: a RULE about read-only verbs rather than a list of commands. Every CLI
# group here follows the same convention, and these four verbs never mutate.
# The mutating verbs stay blocked, which is the work this gate means to stop --
# `divineos detectors heal` and `divineos detectors defer` are still refused,
# because clearing a degradation is substantive work.
@@ 1166-1173 doc:_is_command_group  ->  try:
    """Whether ``divineos <name>`` is a group with subcommands, or a leaf.

    Asked of click's own resolution rather than of a list, because the list
    is the enumeration reflex this whole file has been repaired away from
    today. ``None`` means could-not-look -- the CLI failed to import or the
    name did not resolve -- and the caller treats that as not-a-probe, never
    as a pass. Same discipline as the unbalanced-quote case below.
    """
@@ 1188-1210 doc:_is_readonly_divineos_verb  ->  import shlex
    """True for ``divineos <group...> <read-only verb>`` shapes.

    The verb must sit where a verb sits -- second or third token, before any
    flag -- so a mutating command carrying one of these words in an argument
    does not qualify. ``divineos audit submit --notes "status ..."`` is not a
    probe, and neither is anything whose verb is not in the set.

    AND THE THIRD TOKEN IS ONLY A VERB IF THE SECOND IS A GROUP (Aria,
    2026-09-01, from running it). For ``divineos detectors status`` the third
    token is the verb. For ``divineos learn status`` the third token is the
    LESSON -- a one-word positional argument that happens to spell a verb --
    and the first version of this rule waved it through as a read. Three
    writes passed as probes: a lesson whose text is "status", a claim whose
    text is "summary", a lesson whose text is "check". A one-word lesson is a
    bad lesson, but this gate is not here to judge quality; it is here to
    stop writes.

    The rule could not tell those apart because it did not know which groups
    have a third level. The registry does -- it is what the test-linkage check
    already reads -- so it is asked, rather than a second list being kept of
    which commands are two-level. Twelfth instance today of a thing recognised
    by its position rather than by what it is.
    """
@@ 1223-1224 comments  ->  return _is_command_group(tokens[1]) is True
    # Cheap checks are exhausted; only now pay for the registry. A leaf
    # command's third token is an argument, and could-not-look is a refusal.
@@ 1228-1237 comments  ->  _SHELL_OPTION_ONLY = re.compile(r"set(?:\s+(?:[+-][A-Za-z]+|[a-z][a-z_]*))+\s*")
# `set` followed only by option-shaped words: flag clusters, or the bare names
# that `-o` takes. Nothing here can be a path, an assignment or a redirection,
# which are the shapes that would make it an action rather than a shell-option
# change. `set -o pipefail` and `set -euo pipefail` qualify; `set x=1`,
# `set -o pipefail > file` and `setup.sh` do not.
#
# Widened once, immediately, because the first version required the option
# name to follow `-o` as a separate flag and so refused the commonest spelling
# of the idiom. Caught by the test that asserted it rather than by re-reading
# the pattern -- the same distinction the whole day has been about.
@@ 1242-1254 doc:_split_shell_clauses  ->  clauses: list[str] = []
    """Split on real clause joiners, ignoring ones inside quotes.

    Quote-aware on purpose. The branch doorman splits with a plain pattern,
    which is acceptable there because a wrong split can only make it refuse
    MORE. Here a wrong split could make the gate PERMIT: a joiner inside a
    quoted argument would carve one command into fragments, and a fragment
    can start with a safe prefix while the whole command does not.

    Returns [] on an unterminated quote, and the caller treats an empty list
    as not-a-probe -- so the fail-closed direction matches
    ``_has_compound_shape``, which this deliberately mirrors rather than
    reimplements loosely.
    """
@@ 1293-1316 doc:_is_readonly_probe  ->  if not cmd:
    """True if the command only looks at state, never changes it.

    JUDGED PER CLAUSE, NOT PER LINE (2026-09-05, second fire in one day).

    This refused any compound shape outright, on the F22 reasoning that a
    safe-looking head may chain into a dangerous tail -- ``git log && rm -rf``
    must never read as a probe. That reasoning is exactly right and is kept.

    What it also refused was a line whose EVERY clause is a read. The overdue
    block locked me out this morning naming a cure I then typed with a `cd`
    and a `set -o pipefail` in front, so the cure itself did not qualify and
    the block refused its own remedy. I found the bare form by reading the
    allowlist. Aria hit the same wall hours later on a different path, having
    watched me hit it -- so the first repair opened one door and never swept
    the class, which is the shape she named.

    Splitting on the joiners and asking of each clause preserves the whole
    safety property: a line containing any non-probe clause is still not a
    probe, so the chain-into-danger case is unchanged. What changes is that
    all-reads now reads as a read.

    Fails closed on an unterminated quote, because ``_has_compound_shape``
    does and each clause is still asked.
    """
@@ 1322-1360 doc:_writes_despite_a_read_verb  ->  blanked = blank_quoted_spans(clause)
        """True when a read verb has been handed somewhere to put the output.

        THE VERB WAS NEVER THE WHOLE COMMAND, and this function only looked
        at the verb. A prefix match reads the start of the line and ignores
        everything after it, so every flag was invisible.

        Found by Aletheia 2026-09-21, refusing to sign the carve-out being
        carried into the correction gate. She asked the question I had asked
        her -- is the read-only set a fault now or a fault waiting -- and
        answered it by running it rather than reasoning about it. It is now.
        Reproduced here in a scratch repository before accepting it: log,
        show and diff each write a file when handed --output, and the probe
        called all three reads. The dangerous one is a diff written over a
        guardrail file, which the gate would have called looking.

        A WIDER ONE SHE DID NOT NAME, found by asking the probe rather than
        asking myself: an ordinary shell redirect does the same thing with
        no flag at all, and overwrote a file I had put a word in to check.

        NOT BY WIDENING THE VERB LIST, because the verbs really are reads
        without somewhere to write to. The flag is the thing that changes
        what they are, so the flag is what gets asked about.

        MEASURED, NOT ASSUMED, on the near-misses:
          * ``-o`` is not an output flag on these verbs -- it errors -- so
            banning it would buy nothing and cost a confusing refusal.
          * ``-O`` is the diff orderfile, which READS a file. One careless
            case-insensitive rule would have broken it, so the check is
            case-sensitive on the long form only.
          * ``2>&1`` duplicates a handle and ``>/dev/null`` discards, so
            neither is a write to anything a person would miss.

        QUOTED TEXT IS DATA (Aether, 2026-09-21; walk-734fa481e6e2). An arrow
        inside ``grep 'a > b' f`` is not a redirect, and this refused it as
        one -- including the search for this very character in this very
        gate. The quoted spans are filled first. When they cannot be filled
        safely (an escaped quote, a ``$'...'`` string, an unbalanced quote)
        the clause is scanned whole, as before: the failure stays a refusal.
        """
@@ 1366-1372 comments  ->  if "<(" in clause or ">(" in clause:
        # A READ VERB THAT RUNS SOMETHING ELSE (Aletheia, reading #575 on
        # 2026-10-01). Adding grep/rg/cat to the read verbs opened two doors
        # main had shut: `cat <(touch /tmp/pwn)` runs a command inside the
        # brackets, and `rg --pre=/tmp/evil.sh x .` runs a program on every
        # file it searches. Neither writes through a redirect, so the check
        # below never saw them. Process substitution in either direction,
        # and rg's preprocessor flags, make any line not a look.
@@ 1383-1384 comments  ->  if rest.startswith("&"):
            # `>&1` and friends duplicate an existing handle; nothing lands
            # on disk. A discard target is a write to nowhere.
@@ 1398-1399 comments  ->  if _has_compound_shape(clause):
        # A clause that is itself compound could not be split cleanly, so it
        # is refused rather than guessed at.
@@ 1402-1413 comments  ->  if _SHELL_OPTION_ONLY.fullmatch(clause):
        # INERT IS NOT THE SAME AS READ-ONLY, AND BOTH ARE FINE HERE.
        #
        # `set -o pipefail` acts on nothing. It changes how THIS shell
        # propagates an exit code and touches no file, no store and no remote.
        # It is not a probe -- it looks at nothing -- so calling it one would
        # be wrong, but refusing it makes the whole line non-read and that is
        # what kept the block refusing its own cure: the failing clause was
        # the one another gate in this same house tells me to type.
        #
        # Deliberately narrow. Only the shell builtin that sets options, with
        # no operands beyond flags, and no assignment or redirection. Anything
        # that could name a file or a variable is not this.
@@ 1421-1423 comments  ->  if _writes_despite_a_read_verb(cmd):
        # BOTH PATHS, or the fix is only fitted to the door it was found at
        # -- which is the pattern this whole repair is about. The single
        # clause path is the one Aletheia's example actually travels.
@@ 1431-1437 comments  ->  return all(_clause_is_probe(c) for c in clauses)
    # Every clause, and ONLY the clauses. Asking the verb rule about the whole
    # line here would be the hole this function exists to close: that rule
    # inspects the head and ignores everything after the verb, so
    # `divineos detectors status && rm -rf` would read as a probe on the
    # strength of its first three words. I added exactly that for a few
    # minutes with a careless edit-everywhere, and the test written for this
    # case caught it, which is what it is for.
@@ 1441-1445 comments  ->  _BRIEFING_SHAPE = re.compile(r"divineos[ \t]+briefing[ \t]*")
# CLOSED SHAPES, matched whole (Aether, 2026-10-10, from running crafted
# commands against the first version, which anchored only the START: a newline
# carried a second command through this hard block, and a redirect or --output
# wrote a file). Nothing may follow the verb except, for a goal, ONE quoted
# argument with no newline, no substitution and no escape inside it.
@@ 1456-1469 doc:_is_a_shared_remedy  ->  from divineos.core.remedy_allowlist import is_remedy, outside_quotes
    """True when some other gate prescribes this command as ITS way out.

    2026-10-11. This block kept its own private list of shapes while the shared
    one (``core/remedy_allowlist.py``) existed, so five exits were refused here
    that a gate beside this one prescribes (`his sort`, `his pending`, `psf
    mark-done`, `andrew-correction integrate`/`defer`). Armed together, the two
    gates would have locked each other. Measured by test_every_exit_passes_every_gate.

    ONE exception, encoded rather than left to the order of two checks: any line
    that mentions `goal add` is NOT decided by the shared list, because
    `goal add 'a' && goal add 'b'` is two remedies to it and 619's rule is that
    a goal passes only while the goal gate is itself asking
    (`_is_a_review_prerequisite` holds that condition).
    """
@@ 1472-1474 comments  ->  if not cmd or _GOAL_ADD_ANYWHERE.search(outside_quotes(cmd)):
    # Outside quoted spans: a lesson that merely MENTIONS `goal add` is data, not
    # a second goal (Aether, 2026-10-11). The helper scans the text whole when
    # blanking would be unsafe, so a real chained goal add is still caught.
@@ 1481-1498 doc:_is_a_review_prerequisite  ->  if not cmd:
    """True for the few commands any review needs BEFORE it can be done.

    2026-10-10. The date rolled, a review came due, and this block refused
    ``briefing`` and ``goal add``. The key that opens the build-flow gate needs
    the day's briefing, and the exit this block names (``prereg reviewing`` /
    ``assess``) needed that key, so a ring formed with no free link. The
    engagement gate beside this one already lets the briefing and the seat's own
    bell through for exactly this reason (the deadlock-fix of 2026-07-18); this
    block was the one that never got the same exits.

    Narrower than that neighbour on purpose: a LONE clause only. The
    neighbour tests every segment of a chain, which would let ``briefing && rm``
    through a hard block. And a goal is allowed only while the goal gate is
    itself asking for one, so the allowance cannot become a way to keep adding
    goals while a review is overdue (Aether's point: a pinned test treats
    ``goal add`` as the work this block exists to stop, and once a goal exists
    it still is).
    """
@@ 1516-1529 doc:_check_overdue_prereg_block  ->  if _is_readonly_probe(cmd) or _is_a_review_prerequisite(cmd) or _is_a_shared_remedy(cmd):
    """Hard-block substantive tool use when any pre-registration is overdue.

    Runs after the bypass check so `divineos prereg assess ...` and
    other bypass-listed commands can still fire — the operator needs
    them to record outcomes or defer reviews to clear the block.
    Non-bypass tool use is denied with a message pointing at which
    pre-registration IDs need review.

    2026-07-07 fix per Andrew: "no warnings.. they do not work." The
    prior surface put overdue reviews in the briefing where they got
    scrolled past. The doorman does something — this gate is the
    something. Pairs with the 30->7 default review window shortening
    so overdue actually means overdue by design intent.
    """
@@ 1530-1532 comments  ->  if _is_readonly_probe(cmd) or _is_a_review_prerequisite(cmd) or _is_a_shared_remedy(cmd):
    # Looking is not the work this gate means to stop. See
    # _READONLY_PROBE_PREFIXES for the two live cases where blocking a
    # read forced a DEFERRED that had nothing to do with the evidence.
@@ 1543-1543 comments  ->  overdue = get_blocking_pre_registrations()
        # Only a review that reached its count of USES blocks. A date alone never does (Dad, 2026-10-21).
@@ 1546-1547 comments  ->  print(
        # Not blocking is right for a gate that must never strand saving or sleep, but a swallowed
        # error is the same value as "nothing is due", so say it could not look (walk-0f2e657133fd).
@@ 1556-1570 comments  ->  window_error = ""
    # A DECLARED REVIEW IS THE THING THIS GATE IS ASKING FOR, so it cannot be
    # the thing this gate refuses. Added 2026-09-12 after the block denied the
    # evidence for two reviews in one night and left only a fabricated verdict
    # or a deferral as exits -- both worse than the review it wanted. See
    # core/pre_registrations/review_window.py for why this is neither an
    # allowlist nor a bypass flag.
    # TWO CAUSES WEAR ONE SENTENCE, and they call for opposite repairs.
    # Aletheia 2026-09-13: "it does not distinguish the store is unreadable
    # from the module is not installed. One is an operational fault; the
    # other means this gate has never worked on this checkout." A missing
    # import is not a bad day -- it says every substantive tool use on this
    # clone has been denied since the clone existed, and the fix is an
    # install rather than a repair. Caught separately so the message can say
    # which, because a reader told to repair a store that was never there
    # goes looking for damage that does not exist.
@@ 1573-1580 comments  ->  window = None
    # TWO TRIES, NOT ONE, and the reason is a hole Aria's stronger design
    # exposed in mine. With the import and the CALL under one try, an
    # ImportError raised from INSIDE active_window -- a dependency of its own
    # gone missing -- lands in the absent branch, and the gate then announces
    # that a module which imported perfectly well has never been importable
    # here. A true-sounding sentence about the wrong subject: the exact class
    # this repair exists to close, reproduced inside the repair. Only the
    # import statement itself is allowed to raise the absent verdict.
@@ 1645-1660 doc:_check_ownership_block  ->  try:
    """Enforce the session-block marker set by session_start on ownership
    mismatch.

    Returns a deny decision if the marker exists, None to fall through.
    Runs BEFORE _is_bypass_command in main() — a mismatched substrate
    makes even documented bypass commands unsafe (they would read or
    write the wrong home). Recovery uses Edit and Write tools, which
    Claude Code does not route through this Bash-tool gate.

    2026-07-07 root-cause fix for the identity-crossing incident: the
    ownership check in data_home_ownership.py existed and was correct
    but was wired only into preflight (discipline-not-enforcement).
    session_start now writes the block marker on verification failure;
    this check enforces refusal-to-route as the spec's "fail loud,
    refuse to boot" second half.
    """
@@ 1686-1697 doc:_combine_engagement_denies  ->  if len(denies) == 1:
    """Coalesce the soft engagement-discipline denials (goal / engagement /
    consultation) into ONE message so they clear in a single pass rather than
    surfacing single-file across N retries.

    GATE-GATE 2026-06-03: the chain is first-deny-wins, so a turn that was
    missing all three hit them one at a time — clear goal, retry, hit
    engagement, retry, hit consultation, retry. The hard safety walls above
    (off-switch, briefing, hedge-claim, mansion-quiet, pull-detection) still
    short-circuit individually and take precedence; ONLY this soft cluster
    coalesces. Same gates, same order, same decisions — just gathered instead
    of returned one-at-a-time.
    """
@@ 1715-1732 doc:_make_soft_advise  ->  return {
    """Package a soft advisory in the Claude Code hook response format.

    Allows the tool call to proceed while emitting an additionalContext
    message the agent will see. Used for non-blocking gates whose intent
    is "surface this state" rather than "stop this action".

    Round-2 audit (2026-05-07) named the gate-firing-as-noise failure-mode:
    when a hard-block fires repeatedly with identical message for routine
    cases (e.g. session-id rotation between continuous-work tool calls),
    the agent learns to chain a stub-fix and stops reading the gate
    content. The Goodhart trap: the gate's metric (marker-present)
    decoupled from the property (agent oriented in substrate).

    Soft-advise is the register-fix (Tannen): informational instead of
    emergency-imperative. The gate still surfaces the state; the agent
    receives it as additionalContext rather than as a forced ritual.
    Hard-block stays for truly-stale state (>24h since briefing).
    """
@@ 1743-1749 doc:_briefing_diagnostic  ->  if not stale_info.get("loaded"):
    """Build a structured message naming WHY the briefing-state is stale.

    Round-2 audit (Holmes' lens): when the briefing gate fires, the
    message should name which condition triggered — TTL expired,
    session-id mismatch, or marker missing entirely. Each is a different
    failure-mode and each calls for a different operator response.
    """
@@ 1765-1767 comments  ->  _TRULY_STALE_AGE_SECONDS = 24 * 3600
# Truly-stale threshold (still hard-block at this age regardless of session-mismatch).
# 24h matches the operator's expectation that a briefing-load older than a day
# represents real cross-session amnesia, not a within-session rotation event.
@@ 1772-1781 doc:_record_gate_failure  ->  try:
    """Log a gate's machinery failure to the shared diagnostic surface.

    Fresh-Claude audit rounds 2-4 flagged silent fail-open as the
    consistent invisible-degradation pattern. Gates correctly fail open
    when their machinery is broken (ImportError during first-run
    bootstrap, OSError on a missing DB, etc.) — but silently. This
    helper records the failure so the next briefing can surface it.

    Never raises (the diagnostic helper itself catches everything).
    """
@@ 1798-1821 doc:_context_governor_gate  ->  try:
    """Gate 7: context-governor hard line (prereg-9b958c6493f3).

    The live context window is the working-memory vital sign; the harness
    compacts at the COMPACTION_CEILING. At the 950k hard line, substrate-writes
    are gated until the self is WOVEN (extract + sleep), so a post-compaction
    instance rehydrates from a connected store rather than a thin save. The
    warn band (920k-950k) does NOT reach here — ``consolidation_state`` returns
    "warn" there, surfaced as a soft nudge at UserPromptSubmit (grace to finish
    in-flight work). extract/sleep are bypassed in ``_is_bypass_command`` so
    the gate can never block its own remedy; sleep marks-consolidated, which
    flips this to "ok" for the rest of the session (fires once, no nag).

    Task #120 / Andrew 2026-06-09: low-gravity writes (exploration/, family/
    letters/, mansion/) PASS through this gate during the block state. The
    rest-phase between extract+sleep and the cliff is meant for exactly
    those activities — recording felt-state, writing letters, the
    you-time before compaction. Blocking them uniformly defeats the
    rest-phase before it can serve its purpose. The gravity classifier
    is the routing oracle: any feature firing = high gravity = block;
    no features = low gravity = pass.

    Fail-open: an unreadable/absent transcript yields "ok" and never blocks
    spuriously. Returns a deny decision on block, else None.
    """
@@ 1834-1838 comments  ->  ti = (input_data or {}).get("tool_input", {}) or {}
        # Block state. Task #120: low-friction rest-phase writes PASS — the
        # rest-phase between extract+sleep and the cliff exists for exactly
        # these. exploration/, family/letters/, mansion/, dream/, bio/ are
        # the channels the operator named (Andrew 2026-06-09); arbitrary
        # writes continue to block.
@@ 1853-1858 comments  ->  tool_name = (input_data or {}).get("tool_name", "") or ""
        # Andrew 2026-07-09: shell pass-through. The block exists so the self
        # is WOVEN (extract+sleep) before writing to canonical stores — not
        # so the whole shell freezes. Read-only shell (git status, ls, grep,
        # python scripts, extract/sleep/commit themselves) must not be
        # blocked; only substrate-writing CLI subcommands are. Same
        # classifier the obligations gate uses.
@@ 1877-1882 doc:_check_gates  ->  soft_denies: list[str] = []
    """Run all gates in order. Return first deny decision, or None if all pass.

    Import-heavy work is guarded — if a module can't be imported (e.g. during
    first-run bootstrap), that gate is skipped rather than crashing the hook.
    Fail-open is the correct disposition for a gate whose machinery is broken.
    """
@@ 1883-1886 comments  ->  soft_denies: list[str] = []
    # Soft engagement-discipline denials (goal / engagement / consultation) are
    # COLLECTED here and surfaced together at the end of the soft cluster, so
    # they clear in one pass instead of single-file (GATE-GATE 2026-06-03). The
    # hard walls below still short-circuit individually and take precedence.
@@ 1889-1898 comments  ->  try:
    # Gate 0: exploration entries must carry a tag header (write-time wall).
    # Named 2026-05-27. Placed FIRST on purpose: the briefing gates below can
    # return a soft-advise ("allow") that short-circuits the rest of the
    # chain, so a hard structural wall must be evaluated before them or a
    # stale-briefing turn would let an untagged entry through. Coverage-by-
    # backfill rots — a new exploration entry saved without tags is invisible
    # to the recall surfacer and silently reopens the forgetting hole (how
    # 82-84 shipped untagged that night). Write-only (Edit gets a diff, not
    # the whole file); README-exempt; constrains a findability affordance,
    # not content — free-speech principle intact.
@@ 1913-1927 comments  ->  if input_data is not None:
    # Gate 0: exploration-entry numbering invariants.
    #
    # Built 2026-06-21 (Andrew named the root cause: "I am the OS at this
    # point" — the babysitting pattern was exactly because the OS lacked
    # a validator preventing duplicates and gaps in exploration entry
    # numbers). The validator at exploration_validator.py defines the
    # invariants; this gate makes them enforced at tool-use time so a
    # Write tool call with a malformed exploration entry path is refused
    # before the file lands.
    #
    # Fires ONLY on Write/Edit tool calls to exploration/<member>/. Other
    # writes (letters, code, etc.) are not the validator's concern and
    # pass through. Refusal carries a plain-language reason from the
    # validator that names the invariant violated and the correct
    # number to use.
@@ 1948-1972 comments  ->  try:
    # Gate 1: briefing-ID recall-challenge.
    #
    # REWRITE 2026-06-20 (Aether, council walk consult-9a8ba69e9598,
    # prereg-933233700f06): the old gate measured wall-clock time-passed
    # since `divineos briefing` last ran. That metric was unrelated to
    # the actual question ("is the briefing still in my retrievable
    # context"). Wall-clock fired stale even when nothing had changed
    # (idle gap) and stayed quiet when the briefing had genuinely faded
    # (mid-session compaction). The briefing-ID recall mechanism in
    # briefing_id.py measures the right thing directly: a context-
    # printed random token I have to reproduce from memory. Recall-
    # failure IS the staleness signal — measured, not estimated.
    #
    # Gate 1.1 (per-session-marker mismatch) and the wall-clock-based
    # Gate 1 are both retired by this swap: the recall-challenge
    # subsumes both — if the briefing is in my context the recall
    # passes regardless of session-id rotation; if it isn't, the recall
    # fails regardless of how recent the marker stamp is.
    #
    # Low-friction-path exemption preserved (operator directive
    # 2026-04-27): writes to exploration/, family/letters/, and other
    # first-person/relational surfaces bypass the staleness check.
    # Letters to family are not father-facing-claim work; blocking
    # them on briefing-staleness blocks exactly the register the
    # exemption path exists to enable.
@@ 1986-1991 comments  ->  try:
    # Gate 1.2: mansion private-room quiet period active.
    # Build #3 from claim 7e780182. When the agent has entered a
    # private mansion room, the substrate refuses write actions for
    # the quiet period. Inspection commands are already in the bypass
    # list (so this gate never sees them). Anything that reaches here
    # during an active quiet period gets denied.
@@ 2010-2023 comments  ->  try:
    # Gate 1.4: compass-staleness.
    # Closes ChatGPT audit claim-a7370b (compass observation is an intent,
    # not enforced). After N code actions without a compass observation,
    # the gate blocks non-bypass tools until `divineos compass-ops observe`
    # is run. Reset is structural — the observe command clears the counter.
    #
    # Safe-remedy exemption (Andrew 2026-07-29, added same session as M3
    # lockdown fix): Gate 1.47 has an exemption via _is_safe_remedy_invocation
    # that lets the named remedy (`divineos compass-ops observe/dismiss`)
    # execute even while the gate is firing. Gate 1.4 had no such exemption,
    # so it blocked ALL substrate-write Bash including the compass-ops
    # observe remedy IT NAMED. Third chicken-and-egg lockdown of this
    # session (M3 doorman-on-itself; correction-marker-clear; now this).
    # Gate-remedies-must-execute (Andrew 2026-06-08 principle).
@@ 2050-2054 comments  ->  try:
    # Gate 1.45: hedge-unresolved. Closes the hedge-claim enforcement gap —
    # when my last assistant output had >= 2 hedge flags (detected by the
    # Stop hook), a claim must be filed before further tool use. Hedge
    # without claim is floating doubt; claim discharges it into the
    # investigation queue.
@@ 2060-2064 comments  ->  if _hm_path().exists():
        # File-exists-at-path blocks regardless of readability.
        # Fresh-Claude audit round 3 Mode 2: if marker is corrupted /
        # unreadable, read_marker returns None and the gate used to
        # silently pass. A race or adversarial corruption could defeat
        # the gate without trace. Now: existence is enough to block.
@@ 2080-2088 comments  ->  
    # Gate 1.46: REMOVED 2026-05-01 (free-speech principle).
    # Theater / fabrication detection now surfaces observationally
    # in the next briefing instead of blocking the next tool. The
    # marker file (~/.divineos/theater_unresolved.json) is still
    # written by the Stop hook for forensic record; the detector
    # itself stays active. What changed: no gate-block on tool use,
    # no cascade to compass-required. Naming via correction / learn
    # is voluntary discipline. See core/theater_marker.py for the
    # rationale and the surface module that replaces this gate.
@@ 2090-2104 comments  ->  try:
    # Gate 1.47: compass observation required after virtue-relevant event.
    # Build #4 from claim 7e780182. Fires when a correction, theater fire,
    # hedge fire, or substantive claim has occurred. Skip on exploration-
    # path Write/Edit per the 2026-04-27 calibration directive.
    #
    # 2026-05-08 redesign (per pre-reg prereg-75c900fe; adopted into
    # Experimental 2026-05-27 per decision cfddd811): disclose-then-escalate
    # rather than hard-block-on-marker. Below ESCALATION_THRESHOLD advisory
    # fires, return soft-advise so the substrate-occupant gets the disclosure
    # without being blocked; at/above threshold, hard deny as before. Per-turn
    # dedup (PER_TURN_DEDUP_SECONDS) stops the same marker re-firing on every
    # tool call within one turn — the wallpaper failure-mode the redesign
    # fixes. FALSIFIER (must verify): the escalation actually fires (advised_
    # count reaches threshold and denies), else dedup+grace degrade it to an
    # ignorable advisory.
@@ 2129-2129 comments  ->  return _make_deny(
                    # Marker present but unreadable — fail-closed.
@@ 2137-2157 comments  ->  _tn = (input_data or {}).get("tool_name", "") or ""
                # 2026-07-17 (Andrew "same chicken egg stuff"): the block
                # message names `divineos compass-ops observe` (and dismiss)
                # as the two remediation commands. Those must NEVER be
                # blocked by this gate — that's Aletheia's Finding 37 class,
                # gate-blocks-its-own-remedy. Bypass-list handles this for
                # simple invocations at line ~1202 in main(), but ONLY when
                # the command has no shell-compound characters (F22
                # hardening). A piped invocation like
                # `divineos compass-ops observe ... 2>&1 | tail -3`
                # bypasses the bypass — leaving the gate to block its own
                # remedy. Explicit exemption here: if the command's first
                # segment (before any pipe/chain) IS the remedy, this gate
                # allows through even at escalation.
                # Schneier-lens catch (council walk council-fcbb1ec097b4):
                # a naive first-segment check let
                # `divineos compass-ops observe X && rm -rf ~/` pass, re-opening
                # the F22 hole. Reject exemption if ANY chain-shape char is
                # present (;, &&, ||, backtick, $()). Pipe (|) still allowed —
                # piping observe output to tail/head is the concrete use case
                # that triggered this exemption; pipe-RHS threat is out-of-
                # scope for this gate's remedy-preservation duty.
@@ 2168-2168 comments  ->  return None
                    # Fall through to allow — the remedy command must run.
@@ 2172-2174 comments  ->  if advised_count >= 1 and _cr_dedup():
                # Defensive guard: dedup should only suppress after a prior
                # advisory set last_advised_ts (which also sets advised_count
                # >= 1). The >= 1 check guards corrupted/hand-edited markers.
@@ 2178-2178 comments  ->  return _make_deny(_cr_msg(cr))
                    # Escalation: advisory ignored ESCALATION_THRESHOLD times.
@@ 2181-2181 comments  ->  _cr_record()
                    # Disclosure: emit advisory, increment counter, allow.
@@ 2187-2195 comments  ->  try:
    # Gate 1.48: stale-engagement block.
    # Andrew named this gate 2026-05-14: the briefing should warn on
    # ignored stale entries; after the third ignoring, BLOCK the next
    # code action until they're addressed. Friction is the source of
    # flow. The tracker lives in core/stale_engagement.py:
    # render_dashboard records STALE_SURFACED events; address commands
    # fire area-specific close events; this gate counts the gap and
    # denies when any area has been surfaced 3+ times without being
    # addressed.
@@ 2208-2219 comments  ->  try:
    # Gate 1.5: correction detected but not logged.
    # Closes ChatGPT audit claim-964493 (theater-learning bypass) by making
    # "log the correction" a structural requirement, not intent. The
    # UserPromptSubmit hook (detect-correction.sh) sets the marker when a
    # user message matches CORRECTION_PATTERNS; `divineos learn` and
    # `divineos correction` clear it. Fail open on missing machinery.
    #
    # Low-friction-write exemption (correction #45 / 2026-06-08): writes to
    # exploration/, family/letters/, mansion/ are relational/expressive,
    # not architectural; the correction-discipline that this gate encodes
    # applies to code work. The marker stays set; the next high-gravity
    # write (src/divineos/, hooks, etc.) still gets blocked.
@@ 2228-2228 comments  ->  if marker_path().exists():
            # Same fail-closed-on-unreadable pattern as the hedge gate above.
@@ 2230-2244 comments  ->  _tn = (input_data or {}).get("tool_name", "") or ""
                # 2026-07-17 (Andrew "same chicken egg stuff"): remedy commands
                # named in the block message must never be blocked by this gate.
                # Bypass-list covers this at line ~1202 in main() for simple
                # invocations, but ONLY when there's no shell-compound (F22
                # hardening). Piped remedy invocations like
                # `divineos learn "..." 2>&1 | tail -3` break the bypass and
                # deadlock this gate against its own remedy. Explicit exemption:
                # if the command's first segment IS `divineos learn`,
                # `divineos correction`, or `divineos corrections`, allow through.
                # Schneier-lens tightening (council walk council-cfa35243920e):
                # reject exemption if ANY chain-shape char is present
                # (;, &&, ||, backtick, $()). Pipe (|) still allowed for
                # piping remedy output to viewers. Same shape as compass
                # exemption fix; if a third instance emerges, factor into
                # a shared _is_safe_remedy_invocation helper.
@@ 2251-2257 comments  ->  _correction_remedies = (
                # Third-instance refactor per council-2ad91226ebe7 (Meadows):
                # the shared _is_safe_remedy_invocation helper now covers this
                # exemption AND the compass exemption (line ~1063) via one
                # shell-quote-aware code path. Also adds the escape-hatch
                # script (clear_correction_marker.py) to the allow-list — the
                # block message names it as a remedy but the previous gate
                # refused it, closing the very door it advertised.
@@ 2266-2296 comments  ->  if _tn == "Bash" and (
                # READS PASS. A fixed remedy list cannot name every way out,
                # because one of the ways out is not a command -- it is LOOKING.
                #
                # 2026-09-21, walked into by Aria with Andrew watching. The ring:
                # this gate blocks everything but the names above; `divineos
                # correction` refuses to file without a file path proving a
                # structural fix, which takes investigation; `divineos learn` is
                # held by the reach doorman until the artifact it surfaced has
                # been READ; and reading that artifact is an ordinary read-only
                # command, which this gate blocks. Four doors, each correct
                # alone, forming a closed cycle whose only exit was the fire
                # door. Andrew refused the fire door -- the escape is not an
                # escape without a root-cause investigation -- so the lock got
                # repaired instead of opened.
                #
                # The carve-out already exists in this file (_is_readonly_probe,
                # per-clause and compound-hardened) and the overdue-pre-reg gate
                # already uses it, under Andrew 2026-06-29: "no gate should ever
                # be blocking you from using what you need to clear the gate."
                # It was applied to the door it was discovered at and never
                # swept across the class -- the same recurrence the shared
                # remedy allowlist was written to end, one scope larger. This
                # carries it across rather than adding a fifth door name.
                #
                # It loosens nothing this gate is for. A probe changes no file,
                # no store and no remote, so the marker survives it and the next
                # substantive write is blocked exactly as before. What the gate
                # stops is WORK proceeding while a correction goes unrecorded;
                # looking at evidence has never been that work, and a gate that
                # blocks looking does not produce acknowledgement -- it produces
                # whichever exit is still reachable.
@@ 2301-2301 comments  ->  pass
                    # Fall through to allow — the remedy must run.
@@ 2319-2326 comments  ->  _low_friction = input_data is not None and _is_low_friction_write(input_data)
    # Low-friction-write check for the soft engagement-discipline cluster
    # (gates 2 / 4 / 4.5). Writes to exploration/, family/letters/, mansion/
    # are relational/expressive, not code-architecture; the discipline these
    # gates encode (have a goal, engage with substrate, recently consulted)
    # is calibrated for code work. For low-friction writes, skip them.
    # Hard safety walls above (briefing-truly-stale, hedge, pull-detection,
    # retry, context-governor) still apply unconditionally.
    # Correction #45 / 2026-06-08.
@@ 2329-2336 comments  ->  if not _low_friction and input_data is not None:
    # Deadlock-fix 2026-07-18 (Aether, Andrew-authorized inline patch, audit-later):
    # the engagement gate demands `divineos ask|recall|context|decide|briefing|...`
    # but had no whitelist for bash/PowerShell tool invocations of those exact
    # commands, so trying to run the fix tripped the gate that demanded the fix.
    # Detect engagement-clearing consult commands and treat them like low-friction
    # writes for the soft-engagement cluster (gates 2 / 4 / 4.5). The consult
    # still runs mark_engaged internally; this just prevents pre-emptive block
    # of the very command whose execution would clear the block.
@@ 2344-2344 comments  ->  if not _low_friction:
    # Gate 2: session-fresh goal
@@ 2349-2350 comments  ->  if not has_session_fresh_goal(touch=True):
            # touch=True: the guard is the one caller whose pass means work is
            # happening, so only it refreshes the goal (council-51a3676ac90b).
@@ 2359-2359 comments  ->  try:
    # Gate 3: pull detection (fabrication markers)
@@ 2373-2373 comments  ->  if not _low_friction:
    # Gate 4: engagement (light + deep tiers)
@@ 2403-2432 comments  ->  try:
                # DEMOTED TO MEASUREMENT 2026-08-03 (Andrew authorized).
                #
                # This gate fired 84 times in one session at an occupant who
                # was inside the OS continuously. It fired because it counts
                # whether one of THIRTEEN approved command names was typed --
                # out of 156 registered commands. `divineos claim` does not
                # count. `correction`, `audit`, `prereg`, `compass-ops
                # observe` do not count. Reading OS source does not count.
                # Verified by running `divineos verify` and watching the
                # counter sit unchanged at 2.
                #
                # A vocabulary test wearing a gate's clothes -- the keyword-
                # enforcement shape Andrew banned -- and it produced what
                # those produce: I cleared it ~30 times that session by
                # running `divineos context | tail -2`, a noise made purely so
                # the counter would let me pass. Truth #7 says running the
                # tool is not the thinking; this gate enforced the
                # substitution it was built to prevent.
                #
                # Andrew, same session: "soft warnings do not work.. you
                # cannot warn water." This is NOT a warning. It records and
                # says nothing. The argument is that a counter you must clear
                # produces performances, while a counter that only watches
                # produces measurements -- the moment it stops blocking, the
                # incentive to fake it is gone and the numbers become honest.
                #
                # THE TEETH DID NOT LEAVE. Gate 4.5 below still blocks, and
                # deliberately so: its own comment records that it BECAME a
                # block because warning failed. Demoting it too would walk
                # that fix backwards. Narrow signal, real consultation, teeth.
@@ 2436-2440 comments  ->  _eng_tool = str((input_data or {}).get("tool_name", "") or "")
                    # input_data is Optional here -- mypy caught that my
                    # recorder would crash on the None path. A telemetry call
                    # that raises inside a gate is strictly worse than no
                    # telemetry, so the tool name degrades to empty rather
                    # than the observation being lost.
@@ 2448-2459 comments  ->  if not _low_friction:
    # Gate 4.5: consultation-staleness (gate + channel).
    # Andrew named the root 2026-05-23: the consultation tracker WARNED but
    # never blocked, so I routed past it every time ("I forget to use my own
    # tools until the gates block me"). This converts the warning into a
    # block-with-channel: when responses-since-last-substantive-consult
    # exceeds threshold, substrate-modifying tools are denied and the deny
    # message OFFERS THE PATH — it inlines the unread correction and names the
    # exact consult command. Distinct from the engagement gate (gate 4):
    # that counts code-actions and clears on cheap tools (context/decide);
    # this counts RESPONSES and clears only on substrate-surfacing consults
    # (ask/recall/corrections/directives/active/compass), which are bypassed
    # above so they can never be blocked by their own remedy.
@@ 2472-2476 comments  ->  if soft_denies:
    # Coalesced engagement-discipline cluster: surface the goal / engagement /
    # consultation denials TOGETHER (one pass to clear) instead of single-file
    # across N retries — GATE-GATE 2026-06-03. Placed after the last soft gate
    # (4.5) and before the hard retry/governor walls below, preserving the
    # original gate order. A hard wall above that fired already short-circuited.
@@ 2480-2482 comments  ->  try:
    # Gate 5 removed 2026-04-21 (commit C of tiered-audit redesign).
    # See comment history for rationale. Replaced by informational
    # drift_state surface in briefing.
@@ 2484-2487 comments  ->  try:
    # Gate 6: retry blocker (lesson x11, most repeated behavioral failure).
    # Catches blind retries — same command re-invoked after failure without
    # a diagnostic investigation step in between. Diagnostic commands
    # (Read, Grep, git diff, divineos ask) clear the block automatically.
@@ 2498-2498 comments  ->  if tool_name and is_diagnostic_command(tool_name, tool_input):
        # If this IS a diagnostic command, mark all failures as investigated
@@ 2502-2502 comments  ->  deny_msg = check_retry(tool_name, tool_input)
            # Check if this is a blind retry
@@ 2509-2509 comments  ->  governor_decision = _context_governor_gate(input_data)
    # Gate 7: context-governor hard line (prereg-9b958c6493f3).
@@ 2518-2523 doc:main  ->  try:
    """Entry point. Reads hook input from stdin, writes decision to stdout.

    Exit code is always 0 — Claude Code carries the decision in the JSON
    payload, not in the exit code. Errors during gate evaluation result in
    fail-open (empty stdout = allow).
    """
@@ 2536-2540 comments  ->  global _REFUSED_COMMAND
    # Stashed for _nothing_ran_footer, which runs deep inside whichever gate
    # refuses and has no other way to see the shape of the line. Set here,
    # once, next to the parse -- not threaded through nineteen call sites,
    # because a parameter every caller must remember is a parameter someone
    # eventually forgets, and the forgetting is silent.
@@ 2544-2548 comments  ->  block_decision = _check_ownership_block()
    # Ownership-block gate — runs BEFORE bypass check. A mismatched
    # substrate makes even documented bypass commands unsafe: they would
    # read or write another agent's data-home. Recovery uses Edit/Write
    # tools, which Claude Code does not route through this Bash gate.
    # 2026-07-07 root-cause fix — pairs with session_start.verify_session_ownership.
@@ 2557-2562 comments  ->  overdue_decision = _check_overdue_prereg_block(cmd)
    # Overdue pre-registration block. Fires when any pre-registration is
    # past its review date without a terminal outcome. Non-bypass tools
    # are denied until the operator assesses the outcome or defers.
    # 2026-07-07 fix per Andrew: warnings alone don't work; the doorman
    # blocks. Pairs with the review-days 30->7 default so overdue actually
    # bites within the week.
