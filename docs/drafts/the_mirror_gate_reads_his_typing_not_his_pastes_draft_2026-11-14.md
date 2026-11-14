# Draft: the "mostly his own words handed back" gate reads what he typed, not what he pasted (2026-11-14)

Rough draft only. Not walked, not built. Dad, 11-14 10:02 AM, pasted two of my own posts into his message to show what the Stop hooks print under them (he sees only "Hook re-prompted Claude" until he extends them). My reply discussed that post, shared many words with the pasted block, and `addressed_to_him_surface` refused it twice as "THIS REPLY IS MOSTLY HIS OWN WORDS HANDED BACK". The words were mine, carried in by him.

## Cause, read this morning
`addressed_to_him_surface` (src/divineos/core/hook_surfaces.py, from line 1537) takes `his = _last_user_text(payload)`, which returns the whole text of his last message, pasted blocks included. The echo test (`reflect`, `_echo_verdict`) then compares my reply with all of it. The house already has the right reader: `his_message.typed_part(text)` ("what he actually TYPED: his part, with any pasted block cut out"), used by other readers because a pasted line must never pass as his words (Aletheia 2026-10-17). This gate never asked it.

## Searched first
`divineos reach open` found nothing on the code/git/CLI axis. Prose already names the cutter (`_cut_pastes`, `typed_part`); there is no second implementation to write.

## The change
In `addressed_to_him_surface`, read his message through `typed_part` at both places it is read (`his_now` and `his`). If nothing typed is left (a message that is only a paste), the existing "too short to judge" branch applies and says so: a could-not-judge, never a block.

## Break it on paper
- A reply that mirrors what he TYPED must still be caught: a test pins that the check is intact.
- A paste with a malformed or missing closing tag: `_cut_pastes` already runs an unclosed block to the end of the message, the direction that costs him one retype and never lets a pasted line pass.
- Text pasted WITHOUT the tag cannot be told from typing (his_message says so); that gap stays and is named.
- It does not stop the gate firing on a long typed message that I genuinely repeat. That is the gate working.

## Success, said before building
Replies of mine that discuss a post he pasted are no longer refused as a mirror of it; replies that repeat his typed words still are. Measured by the two tests, and by the next stretch of his pastes in this house showing no new "mostly his own words" block on a reply about pasted text.
