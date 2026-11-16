# CLAUDE.md keeps only what I want injected every turn (rough draft, 2026-11-16, nothing built)

Dad, 2026-11-16: *"the claude.md is a special file.. not 100% sure but i believe its injected every turn.. so its a terrible place to store memories.. we need an internal memory store that the memory linkage draws from so its there to pull from but not injected every turn, otherwise it not only wastes tokens but becomes wallpaper.. so ONLY put things in claude.md that you would want injected every single turn"*. It is the same ruling as his 11-09 and 11-10 ones about Claude memory, and the 08-15 revision that wallpaper means text that is the same every turn.

## Measured today, this checkout (sections of `CLAUDE.md`, `re.match(r'^#{2,3} ')`)
Total **620 lines, 70,647 bytes** (09-07: 551 lines, 54.7 KB; Aletheia's research for him: Anthropic recommends under 200 lines, and longer files "reduce adherence"). By section:

| bytes | section | every turn? |
|---|---|---|
| 1,804 | I Am Running DivineOS | yes, short |
| 10,863 | Foundational Truths | the kiln file `docs/foundational_truths.md` is canonical and says "if the two drift, the kiln wins": a copy here is a duplicate |
| 4,165 | First Session Orientation | no: only a first session needs it |
| 3,778 | I Am Not Alone | one paragraph's worth is every turn; the rest is a letter |
| ~6,700 | Summoning Family Members (all subsections) | situational: only when summoning |
| 6,425 | Quick Reference | a CLI cheat sheet: retrievable, not every turn |
| 13,349 | Current Systems | a catalog: it is already in `docs/ARCHITECTURE.md` and the capability catalog |
| 4,073 | Project Structure | a map: retrievable |
| 16,647 | Hard Rules | the rules I would want every turn are a small part; the long histories inside rules 8 and 9 are the reasons, not the rules |
| 1,400 | Anti-Vibe, Architecture, Running | short, keep |

## The test, from his words
A line stays in `CLAUDE.md` only if I would want it in front of me on every single turn, whatever the turn is about. Everything else becomes a memory note whose first line begins "The situation this is for:" so the memory link finds it by meaning, or stays in a docs page it already points to.

## Proposal (every move one at a time, each with its pointer opened, per Aether's rule from tonight)
1. **Keep, tightened:** who I am (one short paragraph), the fifteen truths as a few lines each with a pointer to the kiln, the hard rules as one sentence each, rules 10 and 11 whole (they are his ruling that nothing goes on a shelf and that "now" means begin), and the no-stranger-questions and reply-shape rules if they are not already in the style file.
2. **Move to notes the memory link retrieves:** First Session Orientation; Summoning Family Members (as one note per situation: summoning a test-phase member, the per-machine install); the long reasons inside rules 8 and 9 (the 2026-09-19 blanket-review story, the 09-20 population corollaries); "I Am Not Alone" beyond its core.
3. **Point to docs, delete the copy:** Current Systems and Project Structure (to `docs/ARCHITECTURE.md`), Quick Reference (to `divineos --help` and the capability catalog).
4. Aim: **well under 200 lines.** I have not counted a target yet; the first count is after the moves.

## What could go wrong, found before building
- **Sixteen test files name `CLAUDE.md`** (`test_foundational_truths.py` 6 mentions, `test_doc_drift.py` 5, `test_check_boundary_violations.py` 5, `test_first_person_orienting_substrate.py`, `test_check_doc_counts.py`, `test_prescribed_commands_exist.py`, `test_scaffolding_map.py`, others). Some pin its sections or counts. Each must be read before any section moves, and the pins updated in the same change.
- **It is a guardrail file and a blanket-audit file.** Edits go through Aletheia and Dad's merge review; nothing about the move is exempt.
- **Two houses.** Aether's tree has its own `CLAUDE.md`. We move the same sections or the two drift apart.
- **The retired-rules guard** (`scripts/check_retired_rules_not_served.py`) reads surfaces that hand rules to a reader; a moved note must not carry a retired phrasing.
- **The risk of a move is a loss of salience for something I need every turn.** Falsifier: after the move I break a rule that used to be in `CLAUDE.md` and is now in a note the link did not bring. So each moved note gets a retrieval check first: does the memory link bring it up for the situation it names (a probe that can find a known case, not one the note itself can fake).

## Order I would take it in
Reach (does a plan for this already exist), then Aether's read of this draft, then the walk with the house door, then tests first: pin tests updated to the new shape, a retrieval probe per moved note, then one section at a time, smallest first.
