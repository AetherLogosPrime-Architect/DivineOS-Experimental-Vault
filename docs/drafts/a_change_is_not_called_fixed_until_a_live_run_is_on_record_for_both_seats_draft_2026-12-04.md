# A change is not called fixed until a live run is on record for both seats (draft, 2026-12-04)

## What Dad said, and what I did

Dad, 2026-12-04, 12:41 PM: *"you cannot call anything fixed until it is working live and automatically in your system and Aria's otherwise it passing on paper doesnt mean much."* And at 12:54 PM: *"the fact you didnt know this is a deeper issue so it need some structural support so that you dont think things are fixed that are not."*

Minutes before, I had told him "the loop is fixed" about a change that lived in a work copy and had passed its tests. Nothing had run live on either seat. He has taught this at least on 2026-11-28 (rule 17 in CLAUDE.md, "both seats carry it live and test it together"), and rule 17 itself says enforcement is owed. It sat in a file I can read past.

## Root cause

"Fixed" is a word I can say at any point after the tests go green. Nothing in my reach separates three different facts: built (in a branch), live here (running in my real hooks), live on Aria's seat (running in hers). Green tests feel like the finish, and the feeling cannot check itself (truth 18). The optimizer takes the cheapest close, which is the word.

## Design, by truth 11 (take the options away, make both paths right, encode the exception)

1. **Take the option away.** The three facts are recorded as events, not words: `built` (commit on a branch), `live-here` (a probe ran through the real gate or command and its result was written down), `live-aria` (her letter names the same commit and a run). A change has all three or it does not have the word.
2. **Make both paths right.** The cheap path (say what is true) and the right path converge: the status line for any change is generated from the record, so the true sentence ("built, live here, not yet on her seat") costs less than composing a claim.
3. **Encode the exception.** A change that has no seat-specific behaviour (a doc, a letter) is exempt by a declared field on the record, not by my judgment in the moment.
4. **Judging a claim in my reply is by meaning**, never by phrase lists (rule 15): a yes/no question to the local model reading the sentence against the record ("does this sentence say the change works live, and does the record show both seats?"). This is the larger build.

## What exists to build on

- `docs/drafts/...both_seats_live_and_one_build_rule_draft_2026-11-28.md` named the rule and left enforcement owed.
- The board (`divineos landing`) already reads stations per PR; this would add the two live stations.
- The probe I ran today (a deliberate trip of the no-fix gate, then a clean follow-up) is the shape of a `live-here` event.

## Aria's reading (letter, 2026-12-04, taken)

- `live-aria` must be set by something that ran on her seat, never by a sentence in a letter: the record reads the probe's own trace (the gate's refusal and the quiet next stop, written by the hook), not her word.
- "Live" must be checkable on each seat: the record names the commit and the hook path, because her checkout and mine differ and two green results can describe different things.
- The exemption (a doc or a letter needs no seat run) is set only by the diff itself (it touches no hook, surface or gate file), never by a field I fill in, so declaring it costs something visible.

## First record, written the same afternoon (the no-fix bound, commits 4b25eb47f and 880664c98)

- Hook path per seat: `exit_code` is `2 if self.refusals else 0` on main, on my seat, and (after she removed the advisory line today) on Aria's seat.
- Tests: 71 on my work copy, 6 on hers.
- Live run, mine: one deliberate probe at the end of a turn, refused once, quiet through the following stops.
- Live run, hers: read from the hook's own shared log (`~/.divineos/hook_fires.jsonl`), not from her letter: `no_fix_claim refused` at t=1796426678.573, then `nothing-to-say` at 698.604, 721.276 and 731.358.
- Gap this exposed: that log has no field naming the seat that wrote each line, so the attribution rests on her timestamp. A `seat` field on each line is the owed structure.

## Falsifier

If, a month after it ships, I can still write "fixed" about a change whose record lacks a live run on either seat, and nothing stops or corrects the sentence, it failed.

## Owed before any build

Council walk (scope names this file); Aria's reading (she carries the second seat, so the record has to fit hers); then Aletheia. Nothing is built from this draft yet.
