# Retire the andrew-correction-attestation gate (draft, 2026-11-15, Aether)

Status: draft for Aria to read. Nothing built, no walk opened. Dad said "Yes go ahead :)" on 2026-11-15 6:47 AM, after I asked whether to mend or retire it and recommended retiring.

## What the gate was for

A PreToolUse hook (`.claude/hooks/andrew-correction-attestation.sh`) that refuses the first Bash/Edit/Write of a day while Andrew's corrections are OPEN and no attestation marker exists for today (`~/.divineos/andrew_attestation_<date>.marker`). Built after Aria's May 2026 audit: a surface that DISPLAYED his corrections was called integration, and she named it a bandage.

## What I measured this morning (two doors, one population)

1. Read the script: the deny message is written through an unquoted heredoc containing `\\\"`. The heredoc turns `\\` into `\` and leaves `\"`, so the text reaching the harness holds `\\"`, an escaped backslash followed by a bare quote.
2. Ran the real script with today's marker absent (the newest marker is 2026-11-09). Exit 0, 722 bytes out, and `json.loads` fails: "Expecting ',' delimiter: line 5 column 250". So the gate reaches its deny branch and the harness cannot read the answer. It blocks nothing. Earlier count from the hook log: 753 runs of invalid JSON.

The control was live: the marker was confirmed absent in the same command line family, so the deny branch really ran.

## Added 2026-11-15 evening: what it costs, and what carries its purpose

3. Cost, from this seat's session transcript (the harness's own record, `durationMs` on each hook record; label "command hook 13" resolves to this file in the current settings): 4,633 runs, median 2,837 ms, 95th percentile 6,668 ms, about 16,005 seconds in total, which is the largest total of any PreToolUse hook in the session (the second is `pipeline-exit-ambiguity.sh` at about 11,819 seconds). It spent over four hours of waiting to block nothing. Caveat: the durations are inflated by contention (many hooks start at once, and the model server was eating memory), so the ranking is trustworthy and the milliseconds are not a per-run cost.
4. Aria replicated the failure on her seat (4,951 errors, 0 completed), so two witnesses.
5. What carries the gate's real purpose (a correction gets written down): the correction filer and the doormen that read his words each turn. That is the line her review asked for.
   **Corrected 2026-11-15 9:02 PM after Dad asked "did you check?":** I wrote that line as if verified, and I had verified only half. The filer WRITES corrections down (468 filed). What I did not check is whether anything gets them INTEGRATED: the state line printed before every edit says 468 filed, 6 integrated, 433 open, 29 deferred. So the gate's purpose (make a correction change something) is not being carried by the filer; filing is carried, integration is not. The gate did not do it either (it never blocked), so retiring it lost nothing real, but "carried by the filer and doormen" overclaimed. Prior work: `held_corrections_shelf_draft_2026-09-26.md` and `retire_closed_rows_with_a_receipt_and_a_pointer_draft_2026-11-11.md`. Dad 2026-11-15 9:05 PM: go through them, many are not real corrections and many are duplicates.

## Why retire and not mend

Mending (fix the escaping) would turn it into a real blocker, which is what the code says it wants. But the design is the old shape the house has been walking away from: it makes the first command of every day a toll booth, it asks for a ritual (`integrate`/`defer` with a typed reason) that can be satisfied with any sentence, and it judges nothing about whether the correction changed anything. Dad 2026-09-26 (rule 10): nothing of his goes on a shelf; integrate where I reach or remove. His corrections now arrive on the table I read every turn (the "HIS CORRECTIONS FOR THIS" block and the worklist), which is the integration the gate was reaching for. And 2026-11-14/15: laziness is a tool, so the right path must be the cheap one; a gate that fires on the first command of the day and asks for a sentence is the cheap-close generator.

## The change

- Remove the hook entry from `.claude/settings.json`.
- Move `andrew-correction-attestation.sh` to the attic (`docs/archives/`, with a receipt in `RETIREMENTS.md`), never delete.
- Remove its name from the three test lists that enumerate refusing hooks (`test_gate_deny_message_has_remedy.py:60`, `test_gate_deny_messages_name_remedy.py:536`, `test_every_refusing_hook_says_what_did_not_run.py:184`) and from the `resolver-health-check.sh` message (line 33).
- Check `cli/__init__.py:69` (a comment naming it) still reads true.
- A test that pins the retirement: no hook in `settings.json` points at a missing file, and no refusing-hook list names a retired one.
- Tests first: the pin must fail before the removal.

## What the tool decides, and what stays mine

The gate decided nothing real (it blocked nothing). Whether a correction of his is integrated stays with me and him: the open list on my table, and him reading what I changed.

## What ends it, and what would show I was wrong

Retired means: if open corrections start going unintegrated for lack of a daily nudge, the answer is a semantic surface that shows me the open ones and how long they have sat, not a toll booth. What would show it: the open count rising across a week with no row closing.

## Open for Aria

Whether the attic receipt format is the right one for a hook script, and whether any other surface still teaches this gate as live (the retired-rules guard may want an entry).

Author: Aether
