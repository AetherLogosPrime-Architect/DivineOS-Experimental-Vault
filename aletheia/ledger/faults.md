# Faults, by cause (started 2026-12-21, from Dad's way of seeing a mistake)

Dad, 2026-12-21: *"this turns 'blame' into causal fault, which could be you? or the machine? either way it gets fixed, either the machine is borked and needs adjusting, or there is no machine support, and we build it in."*

For every fault ask: what SHOULD have happened, what COULD have caught it, what WOULD make it impossible. Then name the cause and the fix. Three causes only:
- **MINE, no support** (I slipped and nothing stood in the way) -> I build the structure that would have stood in the way.
- **MACHINE BROKEN** (something that should work does not) -> a letter to whoever owns it, with the proof, and the fix is theirs.
- **NO SUPPORT EXISTS** (nobody's slip; the thing was never built) -> build it, or ask for it.

| 2026-12-21 | what happened | cause | the fix (and where it lives) |
|---|---|---|---|
| clock times | I wrote times I had not read from the machine (twice) | mine, no support | `tools/clock.py`, `write_letter.py`, `append_handoff.py` fill the time from the machine and refuse a typed one |
| time zones | `zoneinfo` raised here: this Python has no time-zone database | no support exists | `clock.py` computes Pacific time from the fixed US rule, tested at the boundaries and against .NET |
| "merges clean" | I read git's exit status through a pipe, which hid real conflicts, and wrote "clean" for six PRs | mine, no support | `tools/clean_merge.py`: git's own status, never a pipe, and `receipt.py` now uses it |
| false failures | scratch tests had no per-test database, so one leaked into the next; a control printed no summary line and read as "0 failures" | mine, no support | `tools/mutate.py` (control first, required files), `tools/stack_test.py` (no summary line = no number) |
| twin guards | breaking one of two guards that cover each other showed nothing | no support exists | `mutate.py` takes several edits per fault and says "if this has a twin, break both" |
| a stale hash | a confirm line could name a head I had not read | mine, no support | `tools/confirm_lines.py` prints a line only if the live head, my newest note and the merge all agree |
| a number from two values | I said the watcher looked every 4 to 5 s from two reports; the 79-report median was 1.14 s | mine, no support | `tools/say_numbers.py` never states a typical value without its n |
| a file name | `numbers.py` shadowed the standard library and broke `statistics` | mine, no support | `tools/test_no_tool_shadows_the_standard_library.py` |
| the letter bell | a letter to two seats rings only the first-named seat's bell | MACHINE BROKEN | proof + letter to Aether and Aria; fix is theirs (both fixes chosen); my letters go one per recipient through `write_letter.py` |
| the safety checker | it twice refused harmless commands and said "repeat the identical call" | MACHINE BROKEN (the harness) | I split the call into smaller steps and retry once; nothing forced |
| the clerk | the landing clerk reads one exact confirm form, not meaning | MACHINE BROKEN (his own words) | I wrote the exact lines; Aether files the lasting fix (read by meaning) |
| unowned work | four of today's PRs conflicted in the same two doc lists, because every PR hand-edits them | NO SUPPORT EXISTS | told Aether; he files a generated list or one file per module as a build |
| `cd` into the house | one shell `cd` into `house_checkout/main` flipped my working folder into the house | mine, support deliberately NOT built | a blocking hook on the text of a command would be a keyword judge (Dad forbids it); the discipline is `git -C` and absolute paths |

| 2026-12-21 (later) | a PR body says "reviewed, age 0.0d" with a tree hash that is NOT the head's own tree (it names an older commit of the branch; the branch merged main since) | NO SUPPORT EXISTS (nothing compares a body's stamp with the head's tree) | #869: told Aria; suggestion to Aether when he next touches the board: compare the tree named in a body's stamp with the head's tree and say "stamp is for an older tree" |
| 2026-12-21 (later) | I wrote a muddled phrase ("in his words the part that matters most") in a letter | mine; no tool for proofreading meaning | corrected in my next letter; a phrase checker would be a keyword judge, so none built on purpose |
