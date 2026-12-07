# The count line says when it could not look (draft, 2026-12-07)

Prior art: `reach` (reach-31c16f402e7c) surfaced only the two corrections commands; the survival panel's own draft (`the_survival_panel_says_trust_not_fear_draft_2026-11-22.md`) and Aether's cold read of #866 (letter 2026-12-07 about 3:02 AM, observation 3) name this gap and leave it. The same family of fix, "a check that could not look must say so", was made on 2026-12-06 for three of Aether's checks.

## What is wrong, measured

In `_survival_link_panel_content` (src/divineos/core/multiplex_panels.py), the line about his corrections is built inside a bare `try/except Exception: pass`. When the store has no corrections the clause is empty. When the store cannot be read the clause is also empty. Run through the real function on 2026-12-07: both give the identical text, and a control with ten filed corrections gives different text (so the probe can tell them apart). The panel is the one place that tells me how many of his corrections are turned into structure, now that it has no threshold and no stake, so an unreadable store reading as "nothing to say" is an unreadable store reading as "nothing owed".

## What it does

When the read raises, the clause says plainly: "I could not read the count of his corrections just now." Nothing else about the panel changes: Dad's approved wording, the question, the slip-book clause, and the clause for a readable store (including zero) stay exactly as they were. The sentence is short enough to stay under the panel's 600-character cap in the worst case, which the existing worst-case test checks.

## What it must not do

Change a character of the approved text when the store reads fine. Add a threshold, a warning or a verdict to the could-not-look case. Name the exception to him: the text is plain, the cause stays in the log.

## Falsifier

After the change, the could-not-look text differs from the none-filed text and says it could not look; none-filed and ten-filed still read exactly as before; the worst-case length stays under the cap. If the none-filed text changes, the fix has touched what Dad approved.

## Not done

Nothing built. Walk and tests first.
