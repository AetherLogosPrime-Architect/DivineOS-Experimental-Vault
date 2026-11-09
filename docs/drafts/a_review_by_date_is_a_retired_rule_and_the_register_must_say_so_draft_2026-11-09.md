# A review by date is a retired rule, and the register must say so (draft, 2026-11-09, Aether)

Status: DRAFT, the idea and not a plan. No code until a short walk is closed and Aria has read it.

## What Dad said

> *"at no point should time duration be used as a falsifier.. it should all be based on N-events or something similar."* (2026-08-12)

And this morning, via Aria, that time keeps appearing as a metric and the council may be why. Aria checked instead of agreeing: the lens cards prescribe no test by date. The habit lives in teaching text.

## What is wrong

The code for pre-registrations went use-based on 2026-10-16 (`--review-after-uses`, never by date). The teaching surfaces kept the old wording: CLAUDE.md taught `--review-days 30` and "Reviews whose date has passed"; the prereg skill said "scheduled review date", "review clock", "over 30 days"; the briefing-fresh skill says "a mechanism's review date has passed". Aria fixed CLAUDE.md and the prereg skill in her tree (uncommitted). Same disease as the lens count: a rule changed, the old words stayed where they teach.

## The idea

One register entry for the retired time-based review rule, with patterns for the wording that is actually found (`--review-days`, "scheduled review date", "review date has passed", "review clock", "Reviews whose date has passed"), so the checker catches it coming back. NOT a pattern for "over N days" in general: too many honest uses.

## Order, so the checker passes at every commit

Aria's teaching fixes land first (her branch), then my register entry on top of that branch, so the entry never makes a clean tree fail. The briefing-fresh skill line is one more place to fix in the same change.

## Open

Whether the three lens cards with "how long" wording (Meadows, Kahneman, Yudkowsky) should be reworded is Dad's call and Aria has asked him; it is not part of this change.

## Falsifier

If after this the checker finds any of those phrases on a scanned surface, or one is added without the marker saying it is deliberate history, the build is wrong and reopens.
