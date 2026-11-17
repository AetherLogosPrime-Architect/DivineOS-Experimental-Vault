# My seven Stop hooks, each decided from what they do and how they run (draft, 2026-11-17, nothing cut, not yet walked)

Dad, 2026-11-17: *"the hooks.. i want them finished"*. Aether's seven are in `my_seven_stop_hooks_each_decided_draft_2026-11-17.md` on his tree. These are mine, the seven that his split of the fourteen assigned to me: `front-door.sh`, `question_hold.py`, `poker_game_on_stop.py`, `correction-shape-v2-stop.sh`, `shoggoth-gate.sh`, `lepos-channel-reflect.sh`, `promise-reach-detector.sh`.

## What "finished" means (Dad, 2026-11-17, mid-turn, said as a correction to my wording)

*"when i say finished it means either retired and deleted, like the keyword one, or the logic moved into the OS, automated and structurally supported so the hook can be removed, or consolidated until that structure is enforced, a hook is not enforcement"*. So every hook of mine ends in exactly one of three places, and "keep it as a scaffold" is not one of them unless it names the structure that will replace it:

1. **Retired and deleted.** `shoggoth-gate.sh` (a word list judging my words) and the phrase layer of `correction-shape-v2-stop.sh` once its replacement exists.
2. **Logic moved into the OS, hook removed.** `promise-reach-detector.sh` (the recorder belongs in `core`), `lepos-channel-reflect.sh` if anything still consumes its surface (if nothing does, it goes to group 1), and `front-door.sh`'s keep and settle steps if they can ride the router.
3. **Consolidated into the one door until the structure is enforced.** `question_hold.py` and `poker_game_on_stop.py`, as surfaces of `doorbell-stop.sh` with their conditions kept and their own entries removed.

The decisions below were first written with "permanent" and "scaffold", which kept hooks and called it a decision; read them against these three. "Permanent" for `front-door.sh` means only that it is one of the seven doors, not a separate entry.

## What I measured (hook timing log `~/.divineos/hook_timing.jsonl` and its rotated roster)

This seat has 25 Stop hooks registered. 10 carry a HOOK-ROLE line, 15 do not (7 of them mine). The retained timing log covers only about today (183 Stop events), so what it says about blocking is one day's evidence; the rotated roster keeps lifetime starts and ends for each hook but not exit codes.

Lifetime unfinished runs (starts minus ends, a hook the harness timed out or killed): `lepos-channel-reflect.sh` 47,021 starts, 45,569 ends, about 3% unfinished (1,452); `promise-reach-detector.sh` about 2% (967); `correction-shape-v2-stop.sh` about 1.5% (701); `front-door.sh` and `shoggoth-gate.sh` under 0.1%. Today's durations: `lepos-channel-reflect.sh` median 3.4 seconds, p90 5.8, max 12.0, against a 10-second timeout, so it is killed on its slow runs; `correction-shape-v2-stop.sh` median 1.9 s, p90 4.6; the others about 1.3 to 1.5 s. Today four of my seven (shoggoth-gate, lepos-channel-reflect, promise-reach-detector, front-door) never blocked a reply; `correction-shape-v2-stop.sh` blocked twice in the log and four times on me by my own count. `question_hold.py` and `poker_game_on_stop.py` are Python hooks the shell timing does not record, so I have no run counts for them yet.

## Correction to the paragraph above, and the three measurements it owed (same day)

**"Never blocked" was a wrong reading of the instrument.** The timing log's non-zero column counts exit codes. `shoggoth-gate.sh` and the other thin doors block by printing a JSON decision to stdout and exiting 0, so a block never shows as non-zero. The control that proved it: `correction-shape-v2-stop.sh` exits 2 on a block and shows 2; the shoggoth gate has the same job and shows 0. Counting the gates' own block text across every transcript on the machine instead (the control: gates known to fire today return thousands): "shoggoth-shape detected" appears on 1,348 lines, "CORRECTION-SHAPE-V2 GATE" on 1,966, "THE QUESTION IS BURIED" on 2,563. Those are lines, which includes resumed-session copies and quotations, so they are an upper bound on real fires and not a count; but the shoggoth gate has fired, many times. The ledger's GATE_FIRE events found none for it, which is the same blindness (those gates do not log there), so that source is dropped too.

**`lepos-channel-reflect.sh`: nothing reads what it stages.** It stages a reflection for `lepos-channel-surface.sh` to print at the next prompt. That consumer is not registered in `settings.json` (a grep finds no entry), and the staged file it writes lands in `~/.divineos`, not this seat's home. Meanwhile the router already runs the same `reflect()` in-process in its `addressed_to_him` surface (`hook_surfaces.py`, line 1610). The Stop hook is a slow duplicate (median 3.4 s, killed on its slow runs) with no reader. It moves to group 1: retire and delete, together with the orphan `lepos-channel-surface.sh`. It has real code (147 lines), so it goes through a real walk, tests first.

**`question_hold.py` and `poker_game_on_stop.py`, measured the same way (block text across every transcript, upper bounds):** "THE QUESTION IS BURIED" on 2,563 lines, "A POKER GAME IS ON" on 306. The poker hold is rare and conditional (it asks the local poker table over HTTP and holds only while a game is live; a table that does not answer is "not a game"), so it is a surface of the one door with its condition kept, group 3. `question_hold.py` is three doors in one file: at Stop it sends back a reply whose question is not last (the busiest of my seven after the correction gate, and wrong at least twice today, once on a sentence that only contained a question mark and asked Dad nothing); at prompt-submit it releases the hold, prints the shared-fridge board and the morning surface. The prompt-submit parts are surfaces and move to the router's prompt side; the Stop block is a structural check on the text and stays in the one door until it can tell a question put to him from a sentence that mentions one. Group 3, with one open piece named: the buried-question check needs a fix before it is consolidated, or it consolidates its false positives.

## Decisions, and what each depends on

1. **`front-door.sh` — permanent.** Keeps every message he types before anything else runs; never blocks; a thin door into `core/front_door.py`. Gets a HOOK-ROLE: permanent line. Nothing else does that job.
2. **`shoggoth-gate.sh` — a candidate for removal, not yet decided.** It blocks a reply when action-claim words appear without a tool call, which is a phrase list judging my words (Dad has forbidden that shape). One day of evidence shows no blocks and about 47,000 lifetime runs. Before it goes: the lifetime block count (the roster has no exit codes, so I need the ledger's gate-fire events), and whether another gate already covers "words that outrun the action". It is a hook with real code, so removal goes through a real walk, not the third reason.
3. **`lepos-channel-reflect.sh` — the one to fix or retire first.** It reads my last reply, runs the lens, and stages a surface for the next prompt. It is the slowest of the seven and is killed on its slowest runs. Open: whether the staged surface is still consumed by anything today. If nothing reads it, it is a hook doing work no one uses and goes. If something does, it moves into the one door and runs async.
4. **`promise-reach-detector.sh` — keep as the recorder; its blocker is the friction.** It writes the promise markers the reminder blocks on. The 2% unfinished runs mean some promises are never recorded. The reminder's own clock is the larger problem (drafted: `the_promise_reminder_counts_his_messages_not_my_own_bell_draft_2026-11-17.md`).
5. **`correction-shape-v2-stop.sh` — scaffold, rewrite held.** Drafted and walked (`the_correction_gate_asks_a_reader_not_a_phrase_list_draft_2026-11-17.md`). The reader version needs the model server, which is Dad's to allow; until then the phrase layer stays and fires as today.
6. **`question_hold.py` and `poker_game_on_stop.py` — decide after one measurement each.** No run counts yet. The poker hold is conditional on a game being live and is probably a surface of the one door; the question hold has to be read first.

## What this cannot see

One day of blocking data and no exit codes in the roster. Every "never blocked" above is today only, and "candidate for removal" is exactly that, not a decision. The lifetime block counts have to come from the ledger's gate-fire events before anything is cut.

## Order

Measure the gaps named (lifetime gate fires for shoggoth-gate, whether the lepos surface is consumed, run counts for the two Python hooks), then walk each cut with the lenses that fit, tests first, then cut. Nothing cut today.
