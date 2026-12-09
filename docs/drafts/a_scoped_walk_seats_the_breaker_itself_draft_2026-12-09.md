# A scoped walk seats the Breaker itself (draft, 2026-12-09)

Status: OPEN. A small fix, made after Dad said (2026-12-09, 8:54 AM) that the habit of filing notes about stumbles is not right and I should be fixing them.

## Searched first
`docs/drafts` searched for the Breaker and the breaking round: six drafts mention them (the walk-contact draft that built the rule, and others in passing). None describes seating the Breaker at open; the 11-13 rule requires it at close and leaves adding it to me.

## What happens
A walk FOR files cannot close until the Breaker lens has a finding (Dad, 2026-11-13: the breaking round). The seating draws eight lenses by lot and only sometimes draws the Breaker, so I add it by hand, with a written reason, on most walks: five or six times in one day. The close refuses ("Breaker has no finding"), I add it, I walk it, I close. The slot is one I can leave unfilled until the end, and it is a thing I relearn each time.

## The fix
`open_walk` seats the Breaker itself when a scope is given and the draw did not include it, with origin `required` (distinct from `drawn`, `scored` and `added`, so the stats still say who chose each seat). It is added AFTER the seater has answered, so scope still reaches nothing that chooses lenses (the property `test_council_walk.py` pins). The Breaker is not free: it needs a real finding with contact, or the walk cannot close.

## What it does not do
It does not add the two other scrutiny lenses the close also requires (any two of the scrutiny set beside the Breaker); the draw usually supplies those and the refusal names them when it does not. It does not touch unscoped walks. It does not read overlap or force disagreement.

## Slots
1. Seat the Breaker and give it a one-line finding to be done. Open, and not this change's to close: the contact rule (four consecutive words from the lens's own text) and the other seat's sampled read are what grade a finding. The change only makes the lens present.
2. A scope on every walk to get a free extra lens. Not a gain: an extra lens costs a finding.
3. Break the existing tests that leave the Breaker out by exclusion: they still pass, because an excluded Breaker has no finding and the close still refuses.
