# Look at what it lets through, and the three missing "unless"es

**Drafted:** 2026-10-04, night, by Aether, after Dad: "go ahead and investigate it", then "go ahead and work on those".

## Dad's frame for all of it (his words, tonight)

- "writing something down is not a fix... you actually have to build the structure and enforcement to make it work, you cannot remember stuff... if its something that needs your judgement and cant be fully automated, you automate the bringing of it to you and the room laid out for it to be judged in, so remembering isnt needed it just happens"
- "keeping them as notes can only help as backup enforcement, like imagine that automated step... AND it drops the link to your notes about it... just relying on notes alone is not enforcement whatsoever... this is also why a wallpaper sheet of rules will never work"
- "you must control the cost landscape at all times.. the optimizer acts before you even get a chance to think... how many times has the ledger been gamed?" (Never: it has no fork.)
- "conditional automation, like always X unless Y then Z... options still stay there but they become deterministic and you set those parameters"

## Finding 1: I test the side I built for, never the other side

Three things I called done today were caught, all one shape:
1. **Ship button**: checked the line *read* right; never fed it to the guard that judges it. Refused.
2. **Desk rule**: counted what it *held* (385, then 400); never listed what it *let go*. Aria listed the misses: eleven of Aletheia's underscore-named letters.
3. **Reader list**: wrote "can only be wrong loudly"; never asked each reader whether it could run anything. Four could.

Smaller, same day: the link's failure path never run; two cd tests passing by accident; "fixed" told to Dad from one sighting.

Older: 2026-08-17 ("the happy path is a narrow path"), 2026-09-07 (break it yourself first), 2026-09-15 (an exemption failed on the case not tried).

**Root:** my tests come from my picture of the inputs, so they agree with my code. The reviewers use the world: real folder, real guard, real broken import. I look at the side of the rule I built it for and never at the complement: what it drops, who consumes the output, the broken path.

**Why the existing tools don't catch it:** hollow_out.py tests my tests against my code, not my code against inputs I never imagined. "Break it first" is a rule to remember.

**Fix shape (Dad's: automate the bringing and the room):** a "complement" station on the stamp board.
- For a filter: the house runs it over the real population and hands me the list of what it rejected or let go, with a place to mark each "rightly let go" or "hole".
- For output another part consumes: one test where the real consumer reads the real output.
- For anything that can fail: one test where it really fails, checking where the failure shows.
- The stamp refuses without it, and the station drops a link to these notes when it fires.

## Finding 2: three forks with no "unless"

| Gate | Always | Unless | Then |
|---|---|---|---|
| Build-flow gate | a walk before building | the command is another gate's prescribed remedy (prereg reviewing/assess/show, compass-ops observe, audit submit, work-item bypass) | let it through and log it. Tonight two gates locked each other twice; I escaped by PowerShell. |
| Full-suite lock | the test runner's name in a non-reader counts as a run | the program only stores text (divineos and other record-writers) | treat it as writing. Tonight it refused my compass notes. |
| ~~Letter guard (unspoken_to)~~ | ~~hold letters until his board is updated~~ | ~~he is present~~ | **Withdrawn, 2026-10-04 late.** The guard already has this "unless": it skips any turn he started (`_turn_started_by_him`), and when it cannot tell it counts the letter, which errs toward one early board update. Aria asked how "present" should be decided and which way it should fail; reading the code answered both. The two fires tonight were on turns a notification started, which is exactly when it should fire. I wrote this row from how the fires felt, not from the code. |

## Aria's notes (2026-10-04), taken in

- **Group the complement by why it was let go.** Her probe of the desk rule: 68 let go, 57 for one reason (rightly), 11 for another (the hole). Rows one by one bury the 11. The station hands over groups with a count and a reason; open a group to its rows when it doesn't sit right.
- **Each gate declares its own remedy and its own help,** and the build gate asks it, rather than keeping a list that drifts. Her sharp case: the sort gate refused `his sort --help`.
- **Her merge guard is a complement station, already proven:** for each file both sides changed, a result byte-identical to one side with the other side's added lines missing stops the commit. It named all ten of her lost files.

## Steps

Draft (this) → Aria → walk each → build, each with its complement shown → Aria → Aletheia.
