# A game-walk can cover a whole job — draft, 2026-10-10

**The waste.** Saving one small change cost four separate build-flow forms. The council side already has `council log --scope`, so one set of lenses covers every named edit in a job. The game-walk side has nothing like it, so the edit, the `git add`, the `git cherry-pick` and the push each owed a game-walk of their own. Each refusal is another full pass through the whole conversation.

**The idea.** Give `game-walk file` the same `--scope` the council side has: other edit fingerprints this one walk covers, comma separated, exact names only (no prefix, no directory), each named edit cleared once, and a compound command covered only when every part is named. An unscoped walk behaves exactly as before. The refusal message teaches `--scope`.

**What it does not do.** It does not make the thinking happen. A scoped walk can still be thin, and a wide thin one passes like a wide honest one. That limit is the same as the council side's and is already named in `game_walk_required.py`.

**Prior art.** `council_required/store.py` (covered-by-record, spent pairs), `council_required_commands.py` (the option), `a_walk_cannot_be_photocopied_draft_2026-10-03.md` (why copies are refused, so scope is the honest route), `tests/test_a_game_walk_is_owed_and_spent_once.py` (the existing contract this must not break).

**Next after this.** One filing command that takes the lenses, the game-walk, and the scope together (the single till). That is a separate piece and gets its own walk.
