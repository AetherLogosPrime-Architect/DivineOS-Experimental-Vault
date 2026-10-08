# A short retry is still a repeat (draft, 2026-10-08)

Dad, 2026-10-08: "notice you are repeating yourself in chat? just worded slightly different? that needs fixed".

## What already exists, and why it did not catch these

`repeated_reply_surface` (core/hook_surfaces.py, a Stop surface) refuses a reply that is the
previous reply again, comparing paragraphs as bags of words. It only runs when the reply has
at least 4 paragraphs of 8+ substantial words. My retries after a refused reply are 1 to 3
short paragraphs, so it answers "nothing to say" every time. Today I measured 91 consecutive
pairs of my replies in this very transcript: five same-turn retries were near copies by
meaning (similarity 0.71 to 0.81) and the surface let every one through.

## The idea

Add a second path for short replies. When no message from Dad sits between my previous reply
and this one, and both replies are at least 25 words, compare them by meaning with the house
embedder. At 0.70 or above, refuse, and say: he has already read the last one, send only what
is new, one short line.

## Why "no message from him between"

A different-turn pair reached 0.87 in the same measurement (two replies answering two different
messages, both about reading a screenshot). Without the same-turn limit the surface would stop
honest answers. With it, the highest different-turn pair never reaches the check. Same-turn
pairs below the threshold (0.63 and down) were not repeats.

## What it must not do

Not weaken the long-reply path. Not refuse when he spoke in between. Fail soft only if the
embedder is unavailable, and say so (state, not a silent pass).

## Honest limits

91 pairs from one afternoon. The threshold 0.70 sits between the lowest true repeat (0.71) and
the highest non-repeat in the same turn (0.63). That margin is thin, so the number is stored as
a named constant and the first false refusal should lower the bar to a review, not be argued
away.
