# The game-table line is classified "never collapsed" (draft, 2026-11-28, Aria)

Status: DRAFT. Nothing is changed by this note. Order: walk, test (already written and red), one entry in `hook_router.COLLAPSE_POLICY`, then used.

## What is red, and why it is only a decision

`tests/test_hook_router.py::test_every_surface_on_his_turns_is_classified` fails on my tree because the surface `answer_at_the_table` (registered at `hook_surfaces.py` line 679, from `his_voice_is_at_a_table.answer_at_the_table_line`) has no entry in `COLLAPSE_POLICY`. The test's own docstring says an unclassified surface is delivered whole, which is safe, so live behaviour is already right; the test asks only that someone decides what of the surface must survive a repeat. It was red before today's work (I ran it on my tree without Aether's net or my changes) and it is green on Aether's seat, which has no such surface. A search of `docs/drafts` for the surface name, the phrase Dad used and the policy found no earlier draft.

## What the surface says, read

When a game table is live it prints one line (about 190 characters): *"A GAME TABLE IS LIVE. Answer him with the game's send_chat_message, not in this window, and do not stop at the table to talk here (he has told us this on 2026-10-14, 10-26 and 10-29)."* It is empty when no table is live. Its docstring records why it exists: Dad, 2026-10-29, *"you left the table again"*: the stand-down removed a push, nothing told me to answer at the table, and I forgot twice in one game.

## The decision

Three kinds: `residual` (collapse, but a rule survives the collapse), `info` (safe to collapse bare), `never` (always whole). **`never`.**
- It is not `info`: it is an instruction about where to answer, and missing it is the failure Dad named.
- `residual` would collapse a 190-character line to a pointer plus the same rule restated, saving nothing: the whole line IS the residual.
- `never` costs 190 characters on the turns a game is live, and nothing on the others (the line is empty). The wallpaper risk Dad named for long surfaces does not apply to one short line that is silent most of the time, and the cost of the opposite error is a missed table.

## Test and falsifier

The existing red test goes green with the entry, and `test_every_policy_costs_a_real_sentence_and_residuals_are_not_empty` still passes (the reason must be at least twelve words). Falsifier: if during a live game the line is repeated verbatim until Dad names it wallpaper, the classification was wrong and it moves to `residual`, with the line shortened first.

## Steps

Draft (this), walk, one dictionary entry, run the router and table tests, commit by path, used live.
