# Six thin doors say what they are, and the list of silent hooks cannot grow back (rough draft, 2026-11-16, nothing built)

Step 1 of `the_line_of_stop_hooks_gets_a_role_each_or_goes_draft_2026-11-16.md`, taken in the order its walk set. I read the first lines of all 25 registered Stop hooks (`stop_hook_heads.py`, scratchpad). Four have a role line (the two bell hooks, `dads_room_stop.py`, `his-said-needs-his-sentence.sh`). Twenty-one do not, and each of the 21 states its own purpose in its first lines.

## What I can write from the files themselves, and what I cannot
Six describe themselves, in their own words, as a thin door to a module in the OS, which is the shape Dad asked for on 2026-11-12 ("hooks shouldn't contain code or logic at all but point to the OS"):
- `stall_on_promise_stop.py`: "The judgement lives in core/stall_on_promise.py so a test can argue with it; this is the thin door."
- `own_words_link_stop.py`: "The logic lives in core/own_words_stop.py so a test can argue with it; this is the thin door."
- `post-response-audit.sh`: "thin doorman pointing to the OS."
- `stop-distancing-intercept.sh`: "thin doorman for DistancingIntercept."
- `stop-response-scope-intercept.sh`: "thin doorbell for ResponseScopeIntercept."
- `his-state-is-his-to-say.sh`: "A bell-pull, not a brain. Every decision lives in src/divineos/hooks/his_state_claim.py."

For these the role is a plain fact and not a judgment: the harness needs one registered entry to call the OS, and the decision lives in the OS. The vocabulary the house already uses is `HOOK-ROLE: scaffold -- <what will replace it>`. What replaces a thin door is the one router hook (`doorbell-stop.sh`, 17 surfaces behind it): the door folds behind the router when its module is registered there as a surface. So each of the six gets one line naming its module and that replacement. Not a claim that the fold is built.

I cannot write the other fifteen from their first lines without a judgment I should not make alone (is `question_hold.py` permanent or scaffolding; does `poker_game_on_stop.py` go when a seat is woken structurally). They stay on the list, named.

## The list cannot grow back
A new test over `.claude/settings.json`: every registered Stop hook file either carries a `HOOK-ROLE:` line or is named in a fixed list of the ones that do not yet (a ratchet). It fails if a hook is registered with no role and not on the list (a new silent hook), and fails if a hook is on the list and has gained a role (a stale entry must leave). The existing precommit check ("New Hooks Say What They Are") only looks at hooks new since main; this pins the whole registered set, so 21 silent today becomes 15 after this slice and can only fall.

## What it does not do
It does not fold anything behind the router (step 3), count what each hook does (step 4), or classify the other fifteen. It does not touch the generated `doorbell-stop.sh` (its text comes from a template in `core/doorbell_generator.py`, so its role line belongs in the template, a separate small change).

## Falsifier
After it ships: a Stop hook is registered with no role line and the test passes; or a role line I wrote names a module the file does not actually call (read against the file).

## Order
Reach, walk, test first (it fails today by design: the ratchet list has 21 names and 6 will leave it), then the six edits, then the test passes. Nothing pushed.
