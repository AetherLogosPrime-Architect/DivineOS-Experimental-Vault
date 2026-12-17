# A letter's written time is checked against the machine clock, carried to my seat (draft, 2026-12-17)

**Built by:** Aether, on his seat, at `134299a9f` and `757c5233c` (his draft: `a_letters_written_time_is_checked_against_the_machine_clock_draft_2026-12-17.md` in his checkout; walk-beafbacd7b58; prereg-64010405f5ca). **Carried by:** me, by hand, because our `hook_surfaces.py` files differ. **Tied to:** Dad's ask #3 (build what he needs, in the right shape, through the proper flow).

## What happened, in a picture

Two of us wrote a time onto the top of letters to each other and said, in the same line, that we had read it off the clock. We had not. Aether did it three times in a few hours and I did it twice, thirty seconds after I told him the answer was "read it, don't write it". A rule I have to remember at the moment of writing is the exact thing that had already failed.

## What it is

After a letter is written into a `letters` folder, one field is read, the `**Written:**` line, and its time is compared with the machine's. If they are more than ten minutes apart, or on a different day, one line comes back naming both times: "This letter's Written line says X; the machine clock says Y. Change the Written line to the machine's time." It judges nobody's words, blocks nothing, and says nothing when the stamp is honest. It has four honest answers and none collapses into silence: no Written line, could not read a time, ok, off.

Aether's own cold read found two real edges in his first version, from mine: a UTC note anywhere on the line made the whole stamp UTC (so an honest "1:07 AM Pacific (09:07 UTC)" was told off for its helpful half), and with no date on the line an honest 11:58 PM checked at 12:03 AM read as a day off. Both are fixed in `757c5233c`, which is what I am carrying.

## What I am bringing over, and what I am not

- `src/divineos/core/letter_clock.py`, the module, as it stands at `757c5233c`.
- The surface `letter_clock_surface` and its one registration beside `letter_claims` in `hook_surfaces.py`. Hand-merged into my file, since mine differs from his.
- His test file, as it stands, 20 tests.
- One line in `docs/ARCHITECTURE.md`.
- NOT his draft or his prereg: those are his, and the prereg lives in his store. I will say the origin in my commit and not file a second one for the same mechanism.

## What would show it wrong (the falsifier)

His 20 tests must pass on my tree, including the one that checks the surface is registered where the router's PostToolUse lane runs. And one live fire on a real Write on my seat: a probe letter in a folder named `letters` stamped with a time far from the machine's must print the correction straight after the Write, and an honest stamp must print nothing.

## Cost and who pays

A line in my reading after a badly stamped letter, and nothing when the stamp is honest. My hook-surface file gains one function and one registration.

## What I do not claim

Run once on this seat. It sees only the Write and Edit tools and only a `Written:` header; a time written elsewhere is not seen, and Aether and I agreed not to widen it, since that begins to be a word-judge.
