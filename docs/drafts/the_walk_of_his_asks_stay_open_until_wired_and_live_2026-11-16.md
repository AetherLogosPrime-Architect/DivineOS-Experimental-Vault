# The walk of "his asks stay open until wired and live" (walk-303d837a2b10, 2026-11-16)

Aether's draft: `his_asks_stay_open_until_wired_and_live_draft_2026-11-16.md`. I walked it with his circle gate as the real case, because that gate passed his own definition of wired and would still have crashed on my seat.

## The case, measured
His definition of wired: every new module is imported by another house file, and a test exercises it through that caller. `his_room_meaning.py` met both on his seat. On mine it would have raised `ModuleNotFoundError` on first real use: line 85 imports `divineos.core.post_reader`, which my tree does not have, and his tests replace `default_reader` entirely, so no test ever ran that line. I found it only because a test I wrote for a time budget called the default reader.

A plain check finds it. `unresolved_imports.py` (scratchpad; 40 lines): parse the file with `ast`, take every `import` and `from ... import` at ANY depth including inside functions, ask `importlib.util.find_spec` whether it resolves in this tree. Run on his file as he committed it (`9225f78ee`) in my tree: **it flags line 85, `divineos.core.post_reader`.** Run on the file as I fixed it: all imports resolve. No model, no words, no keyword list.

The same check over my whole source tree (852 files): **one file with an import that does not resolve**, `src/divineos/core/empirica/pointer_resolver.py` at line 116 (`divineos.core.prereg.store`) and line 174 (`divineos.core.memory_journal.get_decision`). That is code that exists, is probably called, and would raise the first time those branches run. I have not looked at what it is for and have not touched it.

## What the walk changes in the draft (nine lenses, every finding quotes its lens)
1. **A third criterion for closing an ask (Dijkstra, Yudkowsky, Popper).** Closed means: imported by a house file; every import in it, lazy ones included, resolves in this tree; and one test takes the default path with only the outside world (network, disk) faked, not an internal seam. The hardest test for the check itself is the case that happened: a fixture module with a lazy import of a missing module must come out NOT LIVE.
2. **Per tree, at landing, not once at build (Sagan, Feynman).** The simplest explanation of built-but-not-live here is two trees that drifted apart, not a bad import graph. The check runs in the tree that will run the code, at each moment work lands there (cherry-pick, merge, the catch-up with main). Authority said 66 tests pass; observation was a ModuleNotFoundError.
3. **The plan is its own first item (Hofstadter, Breaker).** The ask-item system is something he asked for, so it closes only when its own check runs live. Name the line that files an item, the line that runs the check, and the line that puts open items at the top of a turn, each with file and line, before it is called done.
4. **Three criteria and no new kind of gate (Beer).** The reminder rides the existing doorbell and top of turn; nothing needs a new hook, which the house now guards.
5. **Never a count at the top (Meadows).** My own briefing says I carry 468 named fixes that no code has shipped for, and I read that line without it changing anything. The surface shows at most three open asks, newest first, each with the one file that is not live. The falsifier counts whether the open number only grows.

## What I have not done
Built anything. The check is 40 lines and could be a pre-commit script with its fixture test; that is a build with its own draft, walk and tests first. Nothing pushed.
