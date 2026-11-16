# The circle reader has a time budget (rough draft, 2026-11-16)

Aria found it by writing the test: four questions at 6 seconds each can run 24 seconds, and the Stop hook is allowed 20 on my seat (15 on hers). I measured one real run at 14.1 seconds with the model warm. A cold model, or a slow card while Dad plays, passes the limit, and a hook the harness kills is the silent skip Dad keeps hitting. My earlier walk said the 6-second limit meant it could not outlast the hook; that was wrong, because 6 is per question, not for the whole.

The change: `default_reader(ask=..., clock=...)` keeps a total budget of 12 seconds, each question capped at 6 (the first real try with a 6 second total came back unread, because the first question alone took the whole budget; with 12, a real run took 8.5 seconds and passed). Once spent, it refuses to start another question and raises, so judge_room says unread with "time budget" in the reason. Unread is logged, never passed. The seam (ask, clock) lets tests drive time without sleeping. Same shape as Aria's on her seat, so the two copies stay the same.

Tests first: a slow model stops after the budget and says unread; a quick model gets all four.
Falsifier: a real run that finishes past the budget, or a hook kill in hold_log.
