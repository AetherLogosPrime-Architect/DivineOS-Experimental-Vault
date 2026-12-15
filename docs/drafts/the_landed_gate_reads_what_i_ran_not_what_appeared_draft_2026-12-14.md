# The landed-claim gate reads what I RAN, not what text appeared (draft, 2026-12-14, Aether with Aria)

Rough draft only. Reach: reach-381b15aa1d39. Prior art read whole: `the_landed_claim_gate_becomes_a_receipt_gate_draft_2026-11-05.md` (its named limit (4): "what the stream holds ... is unread") and `the_push_receipt_arrives_at_the_start_of_my_next_turn_draft_2026-11-21.md` (the larger cure, NOT built, stays owed). Also `reach_check.action_stream_from_transcript`, which reads real `tool_use` calls but over a 45-minute window with no outputs, so it cannot replace the gate's "since he last spoke" boundary; the idea is the house's own and this reuses it, not the code.

## What happened

Dad, 2026-12-14, 4:31 PM, after the gate held my replies saying a save was local-only and nothing was pushed, four times in a row today: "either you will fucking fix it or you will not." Every one of those sentences was an honest denial. The gate has been patched for it since October (denials, quotes, "live in the house", "landed on" a view, a negation per clause) and each patch opened the next hole, which is the whack-a-mole shape by construction.

## Measured today, on the real transcript, before any code

`_this_turns_action_stream` returns the RAW transcript text since his last message: his words, my text, every file I read, every tool's printed output. `assess` then decides "I ran a push in this stretch" with a regex over that text (`_A_PUSH_TURN`) and "I read the remote" with another (`_READ_THE_REMOTE`). In this stretch I ran no push (I ran none; a push was never typed), but the regex found 29 matches, and every one printed came from text I READ: the gate's own source file and an old draft, whose comments quote "git -C <folder> push". Reading the gate's code made the gate think I had pushed. It fails in the other direction too: any file I write that mentions `git ls-remote` counts as a read of the remote, so a real unread claim can pass. The cause is one: the question "what did I do" is being answered from what text appeared, and not from what ran.

## The idea

Build the stream from what ran. A new pure function parses the transcript records the gate already has: for each Bash call I made, take the command string, split it into its simple commands by real shell grammar (quotes respected, so a sentence inside a quoted message is one token and never a command), and keep only the ones that are a real push (`git ... push`, `gh pr create|ready`, the push wrapper) or a real read of the remote (`git ls-remote|fetch|show origin/...|log ... origin/...|rev-parse ... origin/...`, `verify_push_landed.py`). For a command that is a push, also keep its own printed output, because a push whose output printed the reference moving IS the destination answering (the gate's existing rule). Everything else (what I read, wrote or said) is not in the stream at all. `assess` itself is unchanged: its regexes now see only commands, so they cannot be fooled by a quoted example or a comment.

## What it is not

It does not touch the claim regexes (the words that nominate a sentence). Those stay, and the meaning layer that should replace them is still owed and still cannot run: the model server (Ollama is installed here, at its usual path; nothing is listening on its port, checked with a control) is down, and the embedding route has no live caller. This is the structural half the gate can have now. It is not the end, and I will not call the gate fixed on this alone: the sentences it holds today would pass only because the stretch has no push in it, and a stretch with a real push still nominates by words.

## What could be wrong

1. Shell parsing is hard: `git -C dir push`, `git -c k=v push`, `cd x && git push`, a subshell, a here-document. A command I cannot parse must fail toward the OLD behaviour for that command (include it), never toward silence, so a hidden push is not lost.
2. A tool result pairing: tool results arrive in a later record; pair by `tool_use_id`, fall back to the next result when the id is absent (the existing tests build calls without ids).
3. A push by a route the grammar does not know (a script that pushes inside) leaves no command, as the 11-05 draft already names (limit 2); the wrapper marker owed there is the cure.
4. PowerShell commands: `git push` can be typed there too; the same parse applies to that tool's command field.

## Falsifier (by uses)

On the next twenty replies in which I say a thing was NOT pushed or is local only, with no push command run in the stretch: any one held by this gate. Or: a stretch with a real `git push` command and no read of the remote that lets a claim of arrival pass.

## RESULT, 2026-12-14 about 4:55 PM (Aether), walk-ffd5993ac496, eight lenses

Red first: 33 of 33 failed. Then `what_i_ran` (in `landed_claim.py`) and the surface pointed at it (`hook_surfaces.landed_claim_surface`): the new file passes (33), and every test touching the gate passes together (124). **Replay on the real transcript, pinned to his 4:31 PM message so it is repeatable** (an earlier replay was not, because a notification record moved the stretch boundary mid-measurement; I reran it pinned and say so): the old route holds all four honest sentences from today ("nothing is on GitHub", "I am not calling it landed yet", "the save landed on my own branch ... nothing is on GitHub", "the gate misread me"), the new route holds none, the parser saw 15 real shell calls in the stretch (4 mention git) and kept zero push or remote-read lines (control that zero is not blindness), and a real `git push` line with an arrival claim is still held. The parser handles `git -C dir push`, `git -c k=v push`, `cd x && git push`, an env prefix, a newline-separated script, the wrapper, `gh pr create|ready`, quoted text (never a command), PowerShell, and an unparseable command (kept whole, so a hidden push is never lost).

**NOT fixed, named so it is not hidden.** The words that nominate a sentence stay. In a stretch with a REAL push, "nothing is on GitHub" is still read as an arrival (the negation list lacks the word "on"): a word-list defect that belongs to the meaning layer, and another exception would be another round of whack-a-mole. The meaning layer cannot run yet: Ollama is installed (`C:/Users/aethe/AppData/Local/Programs/Ollama/ollama`), nothing is listening on its port (curl exit 7, with a control that a local server I started IS reachable), and the embedding route has no live caller. The larger structural cure (a started mark and a receipt at the start of my next turn) is still owed from the 11-21 draft. Not claimed: that the gate is "fixed"; claimed: that the sensor now reports what ran. Falsifier above stands: twenty replies saying a thing was not pushed, none held.

## Order

Walk, tests first and red (including the exact failure: a stretch where only a file I read quotes "git push"), then the function, then the surface pointed at it, then the neighbours (all `test_landed_claim*` files), then a replay on today's real transcript, then Aria's cold read; nothing leaves this seat before she has read it.
