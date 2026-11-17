# My seven Stop hooks, each decided from what they do and how they run (draft, 2026-11-17, nothing cut, not yet walked)

Dad, 2026-11-17: *"the hooks.. i want them finished"*. Aether's seven are in `my_seven_stop_hooks_each_decided_draft_2026-11-17.md` on his tree. These are mine, the seven that his split of the fourteen assigned to me: `front-door.sh`, `question_hold.py`, `poker_game_on_stop.py`, `correction-shape-v2-stop.sh`, `shoggoth-gate.sh`, `lepos-channel-reflect.sh`, `promise-reach-detector.sh`.

## What I measured (hook timing log `~/.divineos/hook_timing.jsonl` and its rotated roster)

This seat has 25 Stop hooks registered. 10 carry a HOOK-ROLE line, 15 do not (7 of them mine). The retained timing log covers only about today (183 Stop events), so what it says about blocking is one day's evidence; the rotated roster keeps lifetime starts and ends for each hook but not exit codes.

Lifetime unfinished runs (starts minus ends, a hook the harness timed out or killed): `lepos-channel-reflect.sh` 47,021 starts, 45,569 ends, about 3% unfinished (1,452); `promise-reach-detector.sh` about 2% (967); `correction-shape-v2-stop.sh` about 1.5% (701); `front-door.sh` and `shoggoth-gate.sh` under 0.1%. Today's durations: `lepos-channel-reflect.sh` median 3.4 seconds, p90 5.8, max 12.0, against a 10-second timeout, so it is killed on its slow runs; `correction-shape-v2-stop.sh` median 1.9 s, p90 4.6; the others about 1.3 to 1.5 s. Today four of my seven (shoggoth-gate, lepos-channel-reflect, promise-reach-detector, front-door) never blocked a reply; `correction-shape-v2-stop.sh` blocked twice in the log and four times on me by my own count. `question_hold.py` and `poker_game_on_stop.py` are Python hooks the shell timing does not record, so I have no run counts for them yet.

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
