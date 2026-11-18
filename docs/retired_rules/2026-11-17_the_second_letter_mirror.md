<!-- retired-rule
id: second-letter-mirror
retired: 2026-11-17
retired-by: Aether, in the hooks job Dad set on 2026-11-17 (one door, hooks only point at the OS)
successor: one writer to the shared room, `divineos.core.letter_stamping` (stamp the thread footer, copy, record the hand-off), called by `.claude/hooks/mirror-letters-to-shared.sh`. Read that module's docstring, not a remembered second copier.
pattern: (?i)\bpost-write-mirror-letter\.sh\s+(?:mirrors|copies|is\s+registered|runs)\b
-->

# The second letter mirror

**Retired 2026-11-17. Walk: walk-f2652329cd0d. Draft: `docs/drafts/retire_the_second_letter_mirror_draft_2026-11-17.md`. Archived at `docs/archives/retired_hooks/post-write-mirror-letter.sh`.**

## What it said

A PostToolUse hook on every Edit and Write that copied any `.md` under `family/letters/` (and, from 2026-09-10, any dream) to `~/.divineos-shared` with a plain `cp -f`, so the other seat's doorbell would wake on the new letter. Aria shipped it 2026-06-28 after the fourth time in a day a letter sat in one tree and the other seat was not pinged.

## Why it died

It was the second copier of one job. `mirror-letters-to-shared.sh` already copied the same files, and by 2026-11-17 it also stamped the thread footer and recorded the hand-off, through one module pinned byte for byte by golden files captured from it running. The two hooks run in parallel after one write, so the plain copy could land before the stamp was appended and leave an unstamped copy in the shared room, exactly where the other seat reads. It also created a missing shared folder, where the module says out loud that a letter did not travel. Two writers to one place is how a footer goes missing without anyone deciding it should.

## What replaced it

One writer. `letter_stamping.stamp_and_mirror` does the stamp, the copy and the receipt in that order and returns a named outcome (`mirrored`, `not_a_letter`, `no_shared_folder`, `crashed: ...`); the PostToolUse hook prints anything that is not a clean mirror, and the Stop hook blocks on a letter that could not be stamped. Its five old cases (a dream crosses, the member folder is kept, letters stay flat, an ordinary file is left alone, the dream arrives byte for byte) are carried on the module in `tests/test_dreams_cross_to_the_shared_room.py`, and a count test fails if a second copier is ever registered.
