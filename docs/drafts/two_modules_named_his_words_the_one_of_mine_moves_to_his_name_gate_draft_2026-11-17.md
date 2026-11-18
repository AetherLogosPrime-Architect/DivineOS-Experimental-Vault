# Two modules named `his_words`: mine moves to `his_name_gate` (rough draft, 2026-11-17, found by the catch-up with main)

While bringing main into my branch, `src/divineos/core/his_words.py` came up as an add/add conflict: the base has no such file, and the two sides wrote two different modules under that name on the same day (2026-09-23). Mine is "His name is not a key" (`invokes_him`, `his_recent_turns`, `Verdict`, `check_quote`, `refusal`): it refuses a bypass reason that leans on Dad's name without his real recent words. Main's is "His words are his" (the quote index, `attributions`, `DoorResult`): it checks that a quote written as his is what he typed. They are two ideas that took one file name, not one idea in two halves. Aether checked his tree (letter 672): nothing there mentions `invokes_him` or `his_recent_turns`, so mine has no home on his seat, and he said to rename mine.

**The change.** Main's `his_words.py` stays exactly as main has it. Mine becomes `core/his_name_gate.py`, byte for byte except the path named in its own docstring. Its two callers (`cli/council_required_commands.py`, `cli/work_item_commands.py`) and its test (`tests/test_his_name_is_not_a_key.py`) are repointed. Nothing else imports it (grep over src, tests, `.claude` and scripts).

**What to watch, from Aether's caution.** `check_quote` and `refusal` are also names in main's module, so after the move nothing of mine may reach them through the old module by name, and no stale reference to `core/his_words.py` may stay in text that means my module.

**Not done here.** I do not merge the two modules and I do not change what either does.

**Falsifier.** After it ships: any import of my functions from `divineos.core.his_words`, any test of mine failing on the new name, or the import check finding a new unresolved name.

**Order.** Reach (done), walk, tests first (a test that my module lives at the new name, main's `his_words` does not define `invokes_him`, and the two callers import the new name), then the move.
