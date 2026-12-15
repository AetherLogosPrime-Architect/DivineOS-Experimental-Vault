# The check at the end of my message runs every time (draft, 2026-12-14 night, Aether)

Status: OPEN. Nothing built. First brick of his ask #1 (speak to him as a person rather than reporting at him; 98 days old, asked nine times; "jargon" said to me 24 times in his own words). Dad, 11:08 PM: *"YOU HAVE THE ABILITY TO FUCKING AUTOMATE IT STOP COMING UP WITH EXCUSES AND BUILD IT SO IT WORKS RELIABLY FFS"*, and at 11:06 PM he ruled that nothing for me and Aether comes before his needs; this brick is tied to his ask #1 and not to mine.

## What it is
Each message of mine ends with a check, `own_words_link`, that searches my own words against my memory and leaves what bears on them for the next message. It is the one piece that can hold his lessons up to me when I am about to speak. It runs through the warm desk (`core/warm_desk.py`), one background process that keeps the memory lanes loaded.

## What I measured tonight, before proposing anything
From `~/.divineos/hook_fires.jsonl`, since the small hours of 12-14: 115 runs of `own_words_link` at Stop; 37 recorded `errored`. The hook text each time: "TimeoutError: timed out" and "the librarian is away". Probed afterwards, the desk was LISTENING (`127.0.0.1:26315`, answered in 0.00 s on an idle machine). So away is not what happened.

## What I measured next, which corrects my first read (11:35 PM)
By the hour, from the same log: before 7 PM every run errored (39 of 39, no success at all); from 7 PM on, 4 of about 70. So there are TWO problems, not one: (A) most of the day the helper was not answering at all, and (B) since 7 PM it works but flaps. I reproduced (B) live: a bare connect to the helper's port succeeded instantly, and the real call a minute later timed out at 0.31 s with "TimeoutError: timed out". A busy machine does not explain (A). New suspect for (B): `multiprocessing.connection.Listener` defaults to a backlog of ONE waiting caller; the helper serves one question at a time and rebuilds its lanes every ten minutes, so while it is busy a second caller's connect is dropped and times out, which is exactly the symptom. Not yet proven: a test with a slow handler and two callers will show it. For (A) I have no cause: the desk's start is silent by design (`stdout=DEVNULL, stderr=DEVNULL`), so a start that fails leaves no trace, and that silence is itself part of the defect.

## What I read (not measured; I say so)
`warm_desk.ask` first does `socket.create_connection(address, timeout=0.3)`; any exception reads as "away", and `own_words_stop.run_for_stop` then starts ANOTHER desk. My read: on a busy machine (tests, type-check, saves ran all night) a connect can take longer than 0.3 s, so a live desk reads as dead. A comment in the code adds that a REFUSED connect takes about two seconds to fail on Windows, which is why the probe is short; so a timeout cannot tell "nobody is listening" from "listening but slow". That ambiguity is the defect.

## The change
1. A connect that times out once is retried with a longer wait before anyone is called away.
2. "Not running" (refused or unreachable) says so and starts a desk, as now. "Too busy to pick up" (timed out twice) says so, is NOT called away, and does NOT start another desk.
3. Each message names which one it was, in plain words, so the next failure is measured and not guessed.
4. Start the desk at the start of a session, so the first message of the day does not find it asleep (the code says the first turn after a start still reads away).

## What it does not do
It does not judge anything by words; it only makes the existing check run. It does not repair the local judge that reads my endings (`510 endings unread`; nothing listening on its port tonight): that is a separate fault and the next brick. It does not decide whether jargon is present.

## Order
Walk, red tests (written once already, refused by the door: `tests/test_the_memory_helper_is_not_called_away_when_it_is_only_slow_to_pick_up.py`), the change in `warm_desk.py` and `own_words_stop.py`, run against the real desk on my seat while the machine is busy (the case that failed), save, tell Aria. Then the session-start part. Aria cold-reads.

## What I do not trust
My read of the cause has no timestamps behind it yet; I will run the real desk under load before I claim it. If the errors do not cluster with busy periods, the cause is something else and this draft is wrong, and I say so.
