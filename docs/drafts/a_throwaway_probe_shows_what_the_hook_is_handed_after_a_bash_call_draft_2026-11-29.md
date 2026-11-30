# A throwaway probe shows what the post-tool hook is handed after a Bash call (2026-11-29)

Status: SUPERSEDED the same evening (2026-11-29), nothing was built. Aria's older throwaway probe (`_probe_read_response_throwaway.sh`, written 2026-11-20 and running unseen for nine days) was changed to match `Read|Bash`, ran against a real `divineos briefing`, and answered: the key is `tool_response` (not `tool_result`), the text is in `stdout`, the banner is in it, and the command carries the `set -o pipefail;` prefix. Evidence: `~/.divineos-shared/workbench/posttooluse_payload_probe_result_2026-11-29.md`. This draft stays as the record of the question and of the prior-art search; the answer lives in the marker design draft. Original status: draft, nothing built, nothing registered. Step (a) of the marker plan (`the_briefing_must_print_to_the_reader_after_every_compaction_before_anything_changes_draft_2026-11-29.md`, Aria's). Polya's finding in her walk `walk-aa27125b8fda`: the clearing rule rests on one thing nobody verified, that the PostToolUse hook is handed the Bash tool's result text.

## What the question really is

The marker clears when, after a real call of exactly `divineos briefing`, the result the reader saw contains the id banner. So the hook must be handed (1) the tool's name, (2) the command, (3) the result text, and the result must be the same text the reader receives (not a truncated or file-redirected one, which happens past the harness's size limit and past its 120-second foreground limit).

## Prior art, found by searching before building

- Four hooks under `.claude/hooks/` mention a `tool_response` field (`pipeline-exit-ambiguity.sh`, `post-commit-auto-verify-findings.sh`, `post-push-verify-landing.sh`, `post-push-audit-visibility.sh`), and `src/divineos/hooks/post_tool_use_checkpoint.py` (line 579) reads `tool_result` with `is_error`, `exit_code` and `output` keys. **Two different key names for the same thing in one codebase**; at least one is wrong or both are for different tools. This is the exact doubt the probe settles, and it is a sign nobody measured it: the same species as the dead tool counter.
- `pipeline-exit-ambiguity.sh` records, from 2026-08-08, that it started as PostToolUse and that "after-the-fact hook stdout does not surface in this harness". Today the router's PostToolUse additional context DID reach me on every call, so that finding is out of date or specific to that hook; the clearing rule does not depend on stdout surfacing (it deletes a file), only on the payload content. Noted so nobody inherits either belief unchecked.

## The probe

A throwaway PostToolUse hook, registered only on my seat's tree for one session, that appends one line per Bash call to a scratch file under the session scratchpad (never the repo): the tool name, the sorted keys of the payload and of any nested result object, the type and length of the result field, and the first 300 characters of it. It also runs for one non-Bash tool (a Read) as a control, to see the shape differ. After one real `divineos briefing` call, I read the scratch file, write down what it holds, and remove the registration.

## What it answers, and what each answer does

| Result | What changes |
|---|---|
| the payload has the result text, same as shown to the reader | the clearing rule stands as drafted |
| it has a field but truncated or summarised | the rule must say how much and what to match, and Taleb's slow-call path gets a real number |
| it has no result text | the clearing rule changes first: clear on the exit code plus a re-run of a read-only check, not on the text |
| the key is `tool_response` for some tools and `tool_result` for others | one reader function for both, tested against both shapes |

## What it must not do

- Write anywhere in the repo or any seat's hud directory; it records and nothing else.
- Run on both seats at once without the other seat knowing: it is registered on mine; Aria reads the file before it is registered, and the payload is one fact about the harness, so one probe serves both.
- Stay registered. Removal is a step of the same work, not a note.

## Falsifier

If after one real `divineos briefing` call the scratch file is empty, the hook did not run (registration failed or the key I matched on is wrong), and I read the registration before concluding anything about the payload; an empty file is not an answer.

## Order

This draft; Aria reads it (the probe's text before I register it); a council walk; a failing test that asserts the registered probe writes a line for a fake call (so a probe that never runs cannot pass for a probe that found nothing); then the one live call; then removal and a receipt in `docs/retired_rules/` only if the registration touched settings.
