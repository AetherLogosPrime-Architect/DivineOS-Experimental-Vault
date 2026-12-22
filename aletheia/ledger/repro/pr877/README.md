# #877 (Aria's, head c9f1c14c0): one acting_seat() instead of thirteen typed 'aether' actors

Read 2026-12-21 by Aletheia. Merges CLEAN onto main afaf701a5 (tree 3e8075ab76). Full suite (receipt PR-877-c9f1c14c0.md): 4 failed of ~18,400: the 2 pre-existing video-tool ones and 2 timing flakes that pass alone (my probes ran beside it); the PR's 166 tests fail on an assertion with main's code (a real control).

## What held
- **The resolution works at scale on this machine.** For each of the 143 folders under C:\w*, I asked THAT folder's own code which seat it resolves as with NO environment variable set, and compared it with the seat that owns its parent checkout: Aether's 101 resolve as aether, Aria's 38 as aria, **0 misattributed** (3 unreadable, 1 vault copy with no src). The two live checkouts carry `.divineos_data_home` markers (`~/.divineos` and `~/.divineos-aria`), and a linked worktree borrows its parent's.
- Typed seat names in default/actor/assignment position in src: main 78, merged 35; the PR removes 38 and adds none. The 35 left are constant lists of valid seats, Aria-specific inbox code, the doorbell tuples, paths.
- 11 of 12 planted faults caught by its tests (acting_seat's fallback, the briefing default, the unknown-seat message, the sibling commands refusing, the --sibling/--me/--author defaults, bio resolution, no bio page for 'unknown-seat', time calibration, other_seat).
- My own seat (aletheia) resolves as 'unknown-seat', explicit, since SIBLING_HOMES lists only aether and aria.

## What it missed (HOLD, narrow, one line)
`briefing_queue.py <src>` (two fake seat homes, one queue item for each, ARIA's data home, the real function and the real call): `acting_seat()` correctly reads `aria`; `format_for_briefing(None)` (the default the PR adds) shows HER item; but **`cli/knowledge_commands.py:1523` still calls `format_for_briefing("aether")`**, so the briefing as written shows AETHER'S queue item on Aria's seat. That is the exact bug the function's new docstring names ("a typed 'aether' showed his queue on Aria's seat"). Unchanged from main; the PR fixed the function and not its one caller. The fix is to pass no argument (Aether's own briefing is then unchanged: he resolves as aether). The PR's scan test pins typed names in DEFAULT positions and so cannot see a typed name passed as a call argument.

## Note
F10: emergency_completion's `_actor` default returning a typed name survives (the scan looks for `actor="aether"`-shaped text, not a name returned from inside a function); no test pins that default.

## NOT run
The ten changed commands from Aria's real home in a real session (the PR's own stated blocker: "NOT WIRED INTO A REAL SESSION YET"); my fake-home run covers only the briefing queue.

## 2026-12-21 evening: new head df157c685 (the one-line fix)
`briefing_truth.py` (run it from the extracted merged tree, with the house venv python): the REAL `briefing --full` command from each pretend seat, in scratch folders, with the family queue stubbed to record who was asked. At df157c685: aether asks 'aether', aria asks 'aria' (each sees its own item). Negative control (the old typed-name line put back in the scratch copy): aria asks 'aether' and is shown Aether's item. Whole PR suite 171 pass; 62 fail + 9 errors with main's code. Planted faults 15 of 15 noticed (spec_pr877b.json), including the one that survived last time (emergency completion's actor typed). Full suite 3 failed of ~18,250: 2 pre-existing, 1 timing flake that passes alone (receipt PR-877-df157c685.md).
