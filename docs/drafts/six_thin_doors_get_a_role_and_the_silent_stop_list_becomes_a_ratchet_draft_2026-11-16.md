# Six thin Stop doors get a role line, and the silent list becomes a ratchet (rough draft, 2026-11-16, step 1 of the stop-hook line)

This is the build of `six_thin_doors_say_what_they_are_and_the_list_cannot_grow_back_draft_2026-11-16.md` (read it for the measurements); its walk was the line-of-stop-hooks walk. This file opens the piece of work for the build itself.

**What exists already, read and reused:** `core/hook_layer.py` (`inventory`, `role_of`, the `HOOK-ROLE: scaffold|permanent -- <reason>` reader) and `scripts/check_new_hooks_say_what_they_are.py`, which only refuses a hook ADDED since main. Nothing pins the hooks already registered, which is why 21 of 25 Stop hooks say nothing about what they are.

**The build:** a test that reads the real registered Stop set through `hook_layer.inventory`, fails on any silent hook not on a fixed list of fifteen, fails when a listed hook has gained a role (so the list only shrinks), and pins that the six hooks that call themselves a thin door each carry a scaffold line naming their OS module and the router that replaces them. Then six one-line edits.

**Corrections found while building (walk-7843bc898755 and the first test run):** my count of 21 silent hooks was one too high, because the generated `doorbell-stop.sh` already reads as a classified role (kind "doorbell") in `hook_layer.role_of`, so 20 were silent and 14 remain after the six; the ratchet's ceiling is 14. The walk added: a length ceiling on the list (the Hofstadter loop: an editable guard list), a check that no Stop hook is registered as an unnamed inline command (Popper), and role wording that says the fold into the router is "not yet built" (Tannen: no promise of work not under way).

**Not done here:** classifying the other fifteen (a judgment), folding any door behind the router, the generated `doorbell-stop.sh` (its text comes from the template in `core/doorbell_generator.py`).

**Falsifier:** a Stop hook registered with no role and the test passes; or a role line naming a module its file does not call (the test reads the file for that).
