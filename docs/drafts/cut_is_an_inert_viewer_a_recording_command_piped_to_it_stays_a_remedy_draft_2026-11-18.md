# `cut` is an inert viewer, so a recording command piped to it stays a remedy (draft, 2026-11-18)

Small piece, my half of the split with Aria (her 1035, 1036). Files named: `src/divineos/core/command_parsing.py` (the `_INERT_HEADS` set, about line 318) and its tests (the file that holds the viewer cases; to be found before editing, the name is not yet read). Nothing else.

## What happened
Aria ran `divineos journal save "..."` with a `cut` after a pipe during the rest menu and was refused: the `remedy-allowlist` hook said the `cut` piece "is not on the list of harmless ones", so a recording command was treated as ordinary work and met the build-flow gate. Dad's rule, which she quoted: "a journal entry should not require any ceremony at all aside from it being recorded".

## What I read, not remembered
- `core/remedy_allowlist.py` already lists `("divineos","journal","save")`, `extract`, `sleep`, `rest`, `dream`, `savor save` and `feel` as remedies, with Dad's 10-19 and 10-21 rulings in the comment ("saving should never be a blocked action at any point whatsoever"). So the allowlist itself is right.
- The recognising happens in `core/command_parsing.py`: a pipeline segment after a remedy passes only if its head is in `_INERT_HEADS` (`echo printf cat true : head tail wc sort uniq nl column less more grep` and shell options). The comment states the bar: "consumes input, emits text, CANNOT touch the filesystem", and that is why `sed` and `awk` are absent.
- `cut` meets that bar exactly: it reads stdin and writes stdout and has no option that writes a file. It is not on the list. `tr` meets it too, for the same reason; `tee` does not (it writes files) and stays out.

## The change
Add `cut` and `tr` to `_INERT_HEADS`, with a comment in the file's own style naming the case (a recording command with a trim on the end stopped being a recognised exit) and the bar they pass. One word each, no new logic.

## What it does not do, said plainly
- It does not fix the other instance I met, the ritual line `git add ...; git commit ...; divineos extract` refused as `bash:git add`. That is not this list: `git` is a FORBIDDEN head here by design, and a compound line that commits is not a remedy. Why the gate treated a `git add` of a dream and a journal entry as an edit owing paperwork is the assessor's classification, which is Aria's piece. I could not reproduce it with the `git add` alone (a dry run passed), so I cannot say which piece triggered it.
- It does not touch the "briefing not loaded" stop, a different gate.

## Tests first
- A remedy followed by `| cut -d' ' -f1` is recognised as a remedy (control: the same without the `cut` is, so the test can say yes).
- A remedy followed by `| cut ... > file` is still caught as a write (the redirect rule already does this for grep).
- `sed` and `awk` stay absent; `tee` stays absent.
- A remedy piped to `cut` then `&& git push` still refuses (git push is an acting segment).

## Falsifier, counted in events
After thirty recording commands of mine or Aria's that end in a trim, zero are refused by the allowlist for the trim. If one is, the list is incomplete in a way this piece did not see.
