# The shoggoth gate is retired, with its record kept (Aria, 2026-12-05)

Status: DRAFT, nothing built or removed. This is the first of "my seven" (`my_seven_stop_hooks_each_decided_draft_2026-11-17.md`): group 1, retire and delete. Searched first: that draft, `the_keyword_judges_inventory_first_pass_draft_2026-11-19.md`, `docs/retired_rules/` (the archive and its guard, `scripts/check_retired_rules_not_served.py`), and the module itself, `core/operating_loop/shoggoth_gate.py` plus `.claude/hooks/shoggoth-gate.sh`.

## What it does
A Stop hook. It finds action-claim words in my reply (a phrase list: "built the gate", "wiring check", "filed note", "close the loop", and so on) and, when no tool of the matching kind ran in the same turn and the sentence is not framed as an intention, emits a decision to block the reply until I add the action, reframe, or use an emergency bypass. It is a word list deciding about words, the shape Dad has forbidden for enforcement (2026-11-14 and again today: a phrase pattern may help look, never decide).

## What the record can and cannot say
- The hook's own timing log (`~/.divineos/hook_timing.jsonl`) shows it started 191 times today and every one exited 0. That does NOT prove it never blocked: the hook always exits 0 and passes its block as JSON on stdout, which nothing logs, and the hook sends its errors to `/dev/null`. So the timing log is the wrong instrument for the question, and I am not using it as the answer.
- **Replay instead, measured.** I ran the gate's own `decide()` over every turn of this session's real transcript, streaming (module path printed first; 5,376 turns, final assistant text plus every tool name in the turn, which is what the hook is handed). **It would have blocked 15 turns (0.28%).** The matched phrases were: "wiring check", "close the loop", "built the gate" (twice), "filing a note", "build the hook" (twice), "wired a check", "build a gate", "commit log", "built the engine", "filed note" (twice), "build gate", "closed the thread". From each reply's opening lines, every one is a reply talking ABOUT building or closing something (a smoke-alarm story, "I closed one of the two promises", a history of a gate) and not a claim of work done without doing it. I have not read all 15 in full, and the replay uses my reading of the turn boundaries; I say so, and the 15 are listed so anyone can open them.
- No true catch found in the replay. That is one session's evidence, not a law.

## Decision
Retire it. The sensor for "my words outran my actions" is the one the house already has by fact and not by phrase: the verified post-push line, the ledger, the tests that run. Dad's words stand: nothing worth enforcing is enforced by a word list.

## How (tests first, then walk, then build)
1. Archive its rule text and why it died in `docs/retired_rules/2026-12-05_the_shoggoth_gate.md`, so the guard can see that no live surface still teaches it.
2. Remove the Stop registration from `.claude/settings.json`, delete the hook script and the module, and delete or rewrite the four tests that name it (`test_detector_wiring_contract`, `test_every_registered_stop_hook_says_what_it_is`, `test_gate_deny_messages_name_remedy`, `test_operating_loop_detector_wiring`). A test that asserts the hook is NOT registered replaces them.
3. It touches `settings.json` and tests, so it gets the merge review; I do not decide it is exempt.

## Falsifier, counted in uses
In the next 20 turns after it is gone where I wrote a claim of work done, count how many Dad (or Aether) catches as not backed by an action. If it is more than 2 of 20, the gate caught something real that no replacement does, and a meaning-based or fact-based version comes back with its separation measured first.

## Embarrassing reading
I deleted a gate that was quietly catching real over-claims, and the replay was blind to it because the replay's turn boundaries were wrong. The 15 are listed so the check can be done by someone who is not me.
