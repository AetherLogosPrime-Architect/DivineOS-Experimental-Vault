# Draft: a stumble whose error is only an exit code can be named in a normal note (2026-11-14)

Rough draft only. Not walked, not built. Dad, 11:02 AM: "the last post had multiple of them fire off repeatedly". Part of the repeat was the stumble-reflection hold listing the same stumbles on every post of a long stretch.

## Measured
In my transcript the hold listed the same eight stumbles on three posts running (18:44, 18:47, 18:58 UTC), after I had filed reflections that named most of them. The one entry that never cleared was `[exit code #]`.

## Cause, read this morning
`reflection_room.py`: `still_open` keeps a stumble until a reflection since his last message names its `token`. `Stumble.token` (line ~63) takes the hook's name if there is one, else the first non-generic word of the error, else `self.key.lower()[:20]`. The key is digit-normalised by `_key`, so a failed command whose output is only "Exit code 2" has the key `Exit code #`, no word long enough, and falls to the last branch: the token is `exit code #`, with the placeholder in it. I ran it: `Stumble("Exit code #").token == "exit code #"`, and a note naming "exit code" leaves it open. No natural note contains `exit code #`, so once one such stumble happens, the hold cannot be cleared except by his next message, and it fires on every post until then.

## Searched first
`divineos reach open` found nothing on the code/git/CLI axis. Earlier drafts (`a_reflection_can_be_filed_in_my_room_draft_2026-10-08.md`, `one_reader_of_him_draft_2026-09-28.md`) built the filing and the one-reader; neither touches the token's placeholder.

## The change
In the fallback branch of `Stumble.token`, drop the `#` placeholder and collapse the whitespace: `Exit code #` becomes `exit code`, which a note naturally contains. Nothing else about the floor changes: a stumble is still cleared only by a note that names it.

## Break it on paper
- A looser token could clear a stumble by accident ("exit code" appears in an unrelated note). The floor is linkage, not grading, by its own docstring; naming the stumble in a note is still required, and the keyword is what the hold itself prints, so a note quoting the hold's list clears it.
- Keys that become empty after stripping (a key that is only `#`) fall back to the first 20 characters as today.
- It does not change which stumbles are listed, only whether a note can clear them.

## Success, said before building
After one reflection naming "exit code", the hold no longer re-lists the exit-code entry on the next post. Measured by the test, and by the stumble list on my next stretch of work not carrying an entry I already named.
