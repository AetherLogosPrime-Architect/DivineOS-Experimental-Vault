# The top of the workspace names what belongs there (rough draft, 2026-11-18, nothing built yet)

Dad, 2026-11-18: "take care of the mess we found first, make sure the mess stays clean automatically then we can look for more messes deeper in." And for temp data: "give it a cap and make it delete the oldest entry to make room.. like a conveyor belt."

## What happened
Eight read-only scouts mapped the workspace. At the top level alone: 16 loose files and 30 folders. The first small pile was regenerable and untracked (crash dump, root `__pycache__`, `pip/`, benchmark cache, an empty folder) and is cleared. My own 11-12 draft (`the_fourteen_front_doors_draft_2026-11-12.md`) had already found the front-page overlap and proposed, as its "next draft", a named list of what is allowed at the top that a check reads, so a stray page is flagged the day it appears. It was never built. So the mess came back because nothing noticed it.

## The build (small, three parts)
1. **A list**: `scripts/allowed_root_entries.txt`, one name per line, with a one-line reason each. I write it, from judgment, after reading each entry (the scouts' report is input, not the decision). Code never decides what belongs.
2. **A check**: `scripts/check_root_entries.py` compares the real top level with the list and prints three separate things: names present and not on the list, names on the list and absent, and "could not look" if the folder cannot be listed. Exit code 0 always (it prints, it does not block), run from sleep's maintenance phase and from the push-readiness step, so it is seen without ever refusing me.
3. **The conveyor belt for scratch**: each scratch folder (`tmp/`, `data/checkpoints/`, `benchmark/video_runs/`) gets a cap by file count and bytes, and the belt drops the oldest entry when the cap is exceeded. A separate small piece per folder; `data/checkpoints/` is written by the compaction hook, so its cap lives there.

## The rule for what is found
Junk (caches, dumps, duplicates): deleted, no backup kept. History: moved to the archive with a link. A safe copy is only a test that removal breaks nothing, then dropped. What the system will not let me delete goes to the deletion bin for Dad.

## Why this shape
Truth #11: this takes the choice away, since the check names what grew back and I do not have to remember to look. Truth #7: the list is my judgment written down, and the code only compares two lists. A pattern that judged would be a keyword detector; this one compares names to a list I wrote.

## What I do not know yet
Whether a pre-commit step is the right place or sleep alone is enough; whether untracked-and-ignored folders should count at all (a regenerable `__pycache__` is not clutter, it is a cache), so the list probably needs two kinds of entry: "belongs" and "belongs but is regenerable and ignored".

## Falsifier (counted in uses)
Over the next 10 sleep runs after it lands: every stray top-level entry I create on purpose as a test appears in the very next report (10 of 10), and the list still matches what I actually keep, meaning no run reports an entry I would defend. If a planted stray is missed even once, or the report names an entry I would keep on 3 runs, the check is wrong. This many uses can show whether it notices; it cannot show whether the list is complete, which only the second scout round can.

## Attacked by Aether (his 11-18 letter), and what changes
1. **Two witnesses, not one.** I wrote the list and would plant the strays: one door looked at twice. Aether plants three strays I am not told about, and the check must report all three on the next run. Plus a control the other way: run the check against an EMPTY list and assert it flags every top-level entry, so "never fires" is a test, not a worry.
2. **A fact does the second kind of entry.** `git check-ignore` already says which entries are ignored. Ignored entries count as regenerable and are flagged only over a size; the list holds only my judgment about what belongs.
3. **It must arrive.** A sleep report is a surface I have to open. One briefing line, "top level: N entries not on the list", shown only when N is above zero.
4. **The conveyor belt says what it dropped.** A count and names per run in the maintenance report, skips any file a process has open or written this run, and says "could not delete N" when it cannot, never nothing.
5. **No pre-commit step.** Sleep plus the briefing line; a pre-commit that prints and exits 0 is one more line to scroll past.

## What "done" means for this build (Dad, 11-18) and the metric problem
Dad: done is not "built and tested", it is plugged in and used, because an AI builds for humans by habit and forgets this is for itself. And his warning: "at least once is an optimizers field day.. whatever number you set is the metric, and metrics get gamed so this needs a council walk." So this draft sets NO number yet. Open questions for the walk: what counts as a use (it must be a firing the house records on its own, never my own report of using it), how many uses, who reads whether the uses were real (the closing walk and Aletheia see the list of uses for the branch), and what would show the number being aimed at instead of the thing.

### Walk result (walk-78da53227c8e, closed, 8 lenses: Hawking, Wittgenstein, Watts, Feathers, Dillahunty, Norman, Hofstadter, Lovelace)
Every finding quotes its lens. Honest caveat from the walk's own check: the eight findings are closer to each other (distinctness 0.43) than real walks usually are (0.21 to 0.27), because they converge on one answer, not because eight views were independent. The answer:
- **No number is a gate.** A required count is itself a use I can fake (Watts: the intervention applies to itself). It is a reading, not a target.
- **A use is an event the house records by itself** when the real firing happens, never my report (Dillahunty: the claimant carries the burden, and my word is not evidence). Each use is its own row with what fired and what it stood in front of, so the list is judged, not the sum (Hawking).
- **"Used" is defined in the inhabitant's game, not the builder's** (Wittgenstein): it stood in front of a real moment, not that it ran once and passed.
- **Measure the baseline before picking any number** (Feathers): how many of the mechanisms built so far have any real firing in the ledger. That says what normal is.
- **Make "built but never used" visible** (Norman): a short briefing list of mechanisms with no real firing, so done stops being a feeling.
- **The reader sits outside the loop** (Hofstadter): the ledger and the closing walk, where Aether and Aletheia read the list of uses for the branch.
- **Separate planned from unplanned firings and weigh the unplanned** (Lovelace): a planted test proves only that it notices what I planned for.
- Still open for Aether: which events already exist to count as "a real firing" for each kind of mechanism, and whether a baseline measurement can be made from `hook_timing.jsonl` and the ledger today.

## Embarrassing reading
The list is long enough that nothing is ever flagged. A check that never fires is a check that was written to pass.
