# The escaped-quote gap wants the tokeniser, not a patch (draft, 2026-12-05, Aether with Aria)

## What happened, counted

While recording a council walk on 2026-12-05, a command that held a quoted `--finding` text with escaped quotes and the words of a push was refused by the push check ("nothing on this line ran"): the check read prose as a push. Reproduced live, once. Aria read `blank_quoted_spans` (`src/divineos/core/command_parsing.py`) before answering and named why.

## Why a one-line patch is wrong (Aria's three reasons, kept whole)

1. The helper's two callers want opposite things from the same None: the read-only probe fails safe by scanning the whole text (a real write must not be hidden); the push check scanning the whole text pays the other way (prose is read as a push). One patch to the shared helper would move the probe's safety margin.
2. The helper's docstring calls itself a stand-in for a tokeniser. A backslash before a quote is a literal OUTSIDE quotes (Schneier's case, the redirect stays real) but inside a double-quoted span `\"` is a literal and does not end the span. A tokeniser treats the two places differently; a regex that gives up on any escaped quote cannot.
3. The variable fix (`35c9627bd`, draft `the_push_check_resolves_a_folder_variable_or_says_it_could_not_look_draft_2026-12-05.md`) is small and shippable and must not wait on this.

## What exists, to check before any build

`command_parsing.shell_write_targets` on the shell-reader branch is a tokeniser (named in the helper's docstring); not on main. First step: read it and say whether it is the one to carry. Nothing is built. The only other drafts that touch the helper are my variable draft (point 5, now pointing here) and Aria's archived 10-26 draft, which fixed a neighbouring quoted-text defect.

## What I found when I read it (2026-12-05, 3:30 AM, before any code)

The helper's docstring ("until that lands on main") is stale: `shell_write_targets` and its shlex tokeniser ARE on main (#572, `command_parsing.py`). And a correct quote-span scanner already lives there, inside `_neutralise_literal_operators` (around lines 927 to 954): outside quotes a backslash consumes the pair; inside a double-quoted span `j += 2` steps over a backslash plus the next character; a single-quoted span has no escapes; an unterminated quote runs off the end. That is Aria's distinction, already coded, in a function that does something else with its spans.

**Design, not built:** pull that scan out as one `quoted_spans(cmd)` (returning the spans, or None for an unterminated quote or a `$'...'`), use it from `_neutralise_literal_operators` unchanged in behaviour, and let `blank_quoted_spans` use it too instead of refusing on any backslash before a quote. The helper keeps every other refusal: unbalanced quote None; `$'` None; a double-quoted span holding `$(` or a backtick stays shell. What changes is only the one case Aria's strict xfail pins: an escaped quote INSIDE a double-quoted span no longer ends the span or forces a None. Both callers get the same scanner, which is the "lands once for both" she asked for.

**Risks I can name now:** the scan has to give the same spans for every input `_neutralise_literal_operators` already sees (its own tests must stay green); a backslash OUTSIDE quotes before a quote character must still leave that quote unpaired, which is where the old blanket refusal lived (Schneier's case, Aria's control a); and the helper's callers other than these two, which I have not yet counted.

## Aria's read of the design (2026-12-05, 4:40 AM), three holes the five tests would not have caught

1. **A shared scanner does not give the refusal for free.** `\"` outside quotes is consumed as a literal pair, so the scan sees no span and `blank_quoted_spans` would return the text unchanged, not None. That breaks the existing `test_cannot_fill_safely_says_so` case (`git log --grep=\" > out.txt \"` expects None) and silently turns "refuse" into "scan whole and say nothing". The scanner has to REPORT a backslash outside quotes and an unterminated quote so the caller keeps both refusals.
2. **A shell comment is not quote-aware, and this is live today.** An apostrophe in a comment is not a quote, but the helper pairs it with the next apostrophe on a later line and blanks the text between, hiding a redirect (`echo a # it's here` newline `cat > out.txt # that's it`). Aria added it as a sixth strict xfail. The scan has no `#` handling either, so a shared scanner would carry the hole to both callers unless it learns that a `#` at the start of a word, outside quotes, runs to the end of the line and quotes inside it do not pair. Heredoc bodies are the same species, and the order with `strip_quoted_heredocs` matters.
3. **Three callers, not one:** `push_detection.py` (`_structure`), `remedy_allowlist.py`, `pre_tool_use_gate.py`. Each gets one of the tests pointed at it before the change lands.

Who writes it: me (I hold the design and the shell reader); Aria holds the tests and runs them against my branch and reads the diff.

## Acceptance list (Aria's controls, written in before design)

(a) Schneier's case stays unblanked: a redirect after an escaped quote OUTSIDE quotes is still read as real. (b) A double-quoted span that holds escaped quotes and push words is blanked whole, so the words are data: this is the one red today. (c) An unbalanced quote still gives None. (d) `$'...'` still gives None. (e) A double-quoted span holding `$(` or a backtick stays shell. (a), (c), (d), (e) must be green on the old code AND the new, or the change moved the safety line.

## What this must not do

It must not change what the read-only probe does with any command it refuses today, and it must not hide a real write behind a quote. Both callers get the same tokeniser or the change does not ship.

## Falsifier

If, after it ships, a quoted argument holding escaped quotes and the words of a push is still read as a push, or if any of (a), (c), (d), (e) turns red, it failed.

## Order

Aria writes the five tests first on her seat and sends a patch; I read the shell-reader tokeniser and report before any code; then a walk naming every changed file (the shared helper is a guardrail-class file); both seats live; Aletheia.
