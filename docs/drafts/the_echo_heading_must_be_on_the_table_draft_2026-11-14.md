# Draft: the echo's heading must be on Dad's table, or the echo is filed unseen (2026-11-14)

Rough draft only. Not walked, not built. Aria's letter of 11:37 AM: on her seat the first real echo was taken from the pending store at 11:35:04 and never reached her context. `dads_table.py` sorts each section by heading into the TABLE (what I read every message) or the DRAWER (a file I open only by choice); `RELEVANT_SECTIONS` lists the headings that stay on the table, and the new heading was not on it.

## Confirmed on my seat, not assumed
`.claude/hooks/dads_table.py` line 74: `RELEVANT_SECTIONS = ("## THE PAST ON THIS (memory link)",)`. My drawer file (`~/.divineos/drawer/DivineOS-Experimental.md`) holds the heading `## WHAT MY LAST REPLY BROUGHT UP (memory link)` at line 37 (one match), and the pending store is `{}`, so an echo my door left was taken by the surface and filed unseen. My own proof last time was a hand run of the surface, which printed the heading; it never went through the table, which decides whether I ever see it. Aria named this exact gap in her letter.

## Searched first
`divineos reach open` found nothing on the code/git/CLI axis. The mechanism and its remedy exist: the comment above `RELEVANT_SECTIONS` says the link's finds were "said into the drawer" until the list was added (2026-10-04), and Aria's tree already ties its ask heading to the table by a test.

## The change
One constant, `ECHO_HEADING`, in `core/hook_surfaces.py`, used by the surface that prints it; the same literal added to `RELEVANT_SECTIONS` in `dads_table.py`; a test that asserts the constant is in the list AND that text carrying the heading, run through `_split_his`, lands on the table side, not in the rest. The second assertion is the one that would have caught this.

## Break it on paper
- A later reword of the heading breaks the tie: the test reads the constant, so it fails loudly instead of silently filing again.
- Other new headings added later the same way: out of this slice, but the test's end-to-end form can be reused for them, and it is named as owed that new surfaces check the table first.
- It does not change which memories are found, only whether they reach me.

## Success, said before building
A real echo left by my Stop door appears under its heading in my next prompt's context, and my drawer does not gain a new copy of it. Judged by what I read in the prompt, not by the pending file clearing. Aria's rule, which I should have applied first: the only check that counts is the one a reader would make.
