<!-- tags: council walk, lens delivery, council_required_commands, cmd_walk, deliver_lens, COUNCIL_LENS_LOADED, two machines, errand not judgement -->
# The old council walk delivers the lens itself (draft, 2026-11-20, Aria)

Status: draft, nothing built. Dad said "ok go ahead" after I described it in plain words. Letter sent to Aether first (his tree may already hold it).

## What Dad said, today
*"this should be an impossible path.. you were told to load the lens.. why why not have merely interacting with the council walk auto load the lenses for you? lol save you the trouble otherwise you will be stopped like this every single time.. and have been for a while lol"*, and earlier the same day: *"you cannot automate judgement thinking or reasoning, you are simply automating the errands you would otherwise need to make"*.

## What I found when I looked (prior art, Read and Grep, 2026-11-20)
There are two council walk machines and only one delivers the lens on refusal.
- **`core/council_walk.py`** (`divineos walk apply`, the build-flow walk): Aether's draft `a_walk_finding_needs_the_lens_loaded_first_draft_2026-10-24.md` made the first refusal print the lens itself and record the delivery, then the retry is accepted. My `a_walk_finding_must_show_contact_with_the_template_draft_2026-11-12.md` added the four-word contact check. Built.
- **`cli/council_required_commands.py` `cmd_walk`** (`divineos council walk`, feeding `council log`, the older machine the edit gate asks for): check 3, lines 378 to 402, calls `_lens_loaded_within` and, when it returns False, prints "Load it: divineos mansion council --show <lens>" and exits 1. It records nothing and prints no lens. That is the refusal I hit three times tonight, and the one Aether's 10-24 draft retired in the other machine for teaching a one-line loop.

## The change
When `_lens_loaded_within` is False, `cmd_walk` delivers the lens at that point and exits 1:
1. Render the lens with the same function `mansion council --show` uses (one renderer, so delivered text cannot differ from loaded text) and print it.
2. Record `COUNCIL_LENS_LOADED` for that lens, the event `_lens_loaded_within` reads.
3. Say plainly: the lens is in front of you now, run the same command again.
4. Exit 1. The retry passes the existing check.

Two beats on purpose. If one call both loaded and accepted, a reflection typed from memory would be accepted with "loaded" on its record, which is the drift this exists to stop. Exit 1 on the first call makes the order a fact about the calls, not a claim.

`None` (could not look) stays a warning, never a conviction, as today.

## What I am not changing here, and why
- **No contact check on the old machine yet.** After delivery, the same memory-written reflection can pass on retry. The new machine closes that with `has_contact`. Reusing it is cheap but changes how every old-machine reflection must be written and affects Aether's seat, so it is a separate piece asked of him.
- **No folding of the two machines.** Dad's end shape is one door with the errands done. Do the delivery first, then walk what remains.
- **The window stays two hours** (`LENS_LOAD_WINDOW_SECONDS`); a delivery inside it counts, as a hand-load does.

## Questions the walk must answer
1. Which function renders a lens for `--show`, and can `cmd_walk` import it without a cycle? (Read `mansion_commands.py` before choosing.)
2. Does `council log`'s `lens_load_trace` check still demand a COUNCIL_LENS_APPLIED, so a delivery alone never clears the gate? (It must; delivery is not walking.)
3. Whose name does the load event carry? Tonight my `--show` events printed "unregistered actor 'aether'" in my window. A delivery stamped with the other seat's name would be wrong data on the record.
4. How could a tired me get past it? Deliver and retry with the same text (named above), and run `mansion council --show` for a lens I never read, which is true today and unchanged.

## Answered by reading the code (2026-11-20, same day)
- **Question 1:** the renderer already exists as `core/council/lens_text.lens_lines` / `lens_plain`, and `core/council_walk.deliver_lens(lens, walk_id=None)` already renders, records `COUNCIL_LENS_LOADED` and returns the text (with a text hash and the right seat). `cmd_walk` can call `deliver_lens(lens_key)` and print its text: no new renderer, no cycle to check beyond importing `council_walk` from the CLI module. `_lens_loaded_within` matches on `expert_name` alone, so a delivery with no walk id satisfies it.
- **Question 3, a real bug found on the way:** `mansion_commands.py` line 411 writes `COUNCIL_LENS_LOADED` from `--show` with the actor hard-coded as `"aether"` (and `LENS_SHOWN` as `"agent"`). So every lens I load by hand is recorded under his name. `deliver_lens` uses `acting_seat()`, which is right. The fix is the same one line in `--show`: use `acting_seat()`. Own test: a `--show` load in a temporary seat records that seat. Owed with this piece, since it is the same event.

## Tests first
Red before any code: `cmd_walk` on a lens with no recent load, with a valid reflection, exits 1 AND prints the lens text AND the ledger holds a COUNCIL_LENS_LOADED for it; the second identical call exits 0 and emits APPLIED; a lens with a recent load still passes first time; `None` still warns; the delivered text equals `--show`'s text for the same lens; the event actor is the walker's seat. Built from the real ledger in a temporary database, no mocks of the command.

## What would show it failed
A first call that exits 0 with no load on record, a delivered text that differs from `--show`, a load recorded under the wrong seat, or a retry refused after a delivery.

Author: Aria
