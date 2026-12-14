# The waiting-claim gate carries its finding to the next compose, and shows its evidence

**Written:** 2026-12-13 (Aria). **Status:** DRAFT. NOT YET RUN LIVE in either workspace. Nothing here is built until it has.

This amends Aether's original design, `a_reply_that_says_a_fix_waits_on_her_has_sent_her_the_letter_draft_2026-10-25.md`. It keeps what that draft decided (what counts as the claim, what counts as told, what the gate cannot see) and changes only how the finding reaches me, and what it shows.

Dad, 2026-12-13, after the gate refused one reply twenty-two times in a row: lets fix that gate that just bugged you out

## Why

The gate (`core/waiting_claim.py`, surface `waiting_claim_surface` in `core/hook_surfaces.py`) refuses a reply that says a fix is waiting on Aletheia (or on "her") when no letter to her carries that number at its real head. The first refusal on 2026-12-13 was fair: I had written that Aether's #899 waited on her, with no letter sent.

Then it looped. Three things made the loop:

1. **It judges the whole stretch since his last message.** The reader joins every assistant text block since he last spoke (on purpose, fixed 2026-09-22 after a last-block-only version misjudged about ten surfaces). So a claim made early stays in the window. Correcting it later does not remove it.
2. **The only way to clear it is a letter I must not send.** Dad's rule: letters to Aletheia are batched, at least ten, and he carries them by hand. So a repair turn could not satisfy the gate by the one route it knew.
3. **It never said which sentence it was accusing.** I could not see what to retract, so I wrote more text, which stayed in the same window.

Result: twenty-two refusals, each one making me compose again while he read both copies.

## What the house already decided

2026-09-12, `hooks/stop_carry.py`: a Stop gate refuses a reply that has already been delivered, so a refusal only makes me compose again. The settled answer is to carry the finding to the start of the next compose and block only if the carry cannot be written (`carry_or_block`). `his_state_claim_hook` already works this way. The waiting-claim gate was never moved over.

## What changes, said plainly

- The gate still finds the same claims by the same rules. **No keyword is added or removed. `_DENIED` is untouched.**
- When it finds one, it **carries the finding** to my next message (it comes back as a note at the top of my next turn) instead of refusing the reply.
- It refuses only if the carry file cannot be written, and then the refusal text carries the delta-only retry scope.
- The finding **quotes the sentence it matched**, beside the PR number and the head it checked, so I can see exactly what it is accusing.
- A repair turn over the same text no longer refuses, so a twenty-two-times loop cannot happen.

The force moves from "write again now" to "tell me first thing next turn". The claim is still named to me every time it is made. It is no longer able to trap one reply.

Three more things the council walk (`walk-dd92255bac7e`, 13 lenses) added, each a hole it found in my first plan:

- **One claim at one head is carried once per stretch of his, not every turn.** The walk (Meadows) saw that a new loop would resist the fix; my first answer was "skip what is still pending", and Aether's cold read (2026-12-13) measured the hole in it: reading the note clears it, the claim stays in the stretch's text, so the finding returned at the top of 6 turns in 6. Now what was carried is remembered by claim and head (`waiting_claim_carried.json`, next to the carry), keyed by his last message in the transcript, and forgotten when he speaks. A moved head is a new finding. If his last message cannot be read, the old pending-note check is the fallback, and that is said here as a weaker case, not hidden.
- **The finding speaks gently but firmly**, in the voice Dad asked for (2026-12-13), not in capitals. It names the sentence and says it is mine to settle (Angelou).
- **It is read back through the real path.** The test carries through the real surface and then reads it with `stop_carry.compose`, so a carry nobody reads cannot pass (Breaker, Taleb).

## What it does not do

- It does not decide whether the claim is true. It reads text and the letters on disk.
- It does not read meaning. A claim worded outside its patterns passes (a semantic reader remains owed).
- It does not clear a claim because I corrected it later in the same stretch; it carries a finding for the next turn, and a corrected claim simply produces a finding I can read and dismiss.

## Tests (red first)

1. The surface carries and does not refuse a waiting claim.
2. The carried finding contains the quoted sentence and the PR at its head.
3. A repair turn (`stop_hook_active` set) over the same text still does not refuse.
4. A told claim (a letter at the real head exists) carries nothing.
5. An unwritable carry falls back to refusing, with the retry-scope text.
6. `render_block` quotes the matched sentence.
7. The same claim over several turns is carried once; read and cleared six times with the text unchanged still arrives once (Aether's measurement); a new message of his carries it afresh; a moved head is a new finding; an unreadable stretch falls back to the pending check; the stretch key is read from a real transcript file and changes when he speaks.
8. A head that cannot be read stays could-not-run: not carried, not a pass (Hoare).
9. Twenty-two replays of the real offending text through the real surface, with the repair flag toggling: zero refusals, carry file stays inside the ceiling (Popper).
10. Carried through the surface, then read back by `stop_carry.compose`: the sentence appears (Breaker).
11. All existing pure tests in the file pass unchanged; the one surface test that expects `out.refused` changes to expect a carry.

## How we would know it failed

A waiting claim goes out and nothing comes back at the top of my next turn. Or the same claim is carried twice with no new claim made. Either would show in the carry file and the next turn's note.

## NOT YET RUN LIVE

Built and tested in a work copy only. Per Dad (2026-12-13): it must run live in both workspaces before a draft PR is opened. No draft PR exists.
