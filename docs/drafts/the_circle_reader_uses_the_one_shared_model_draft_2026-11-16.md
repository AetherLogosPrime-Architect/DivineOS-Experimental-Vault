# The circle reader uses the one shared model (rough draft, 2026-11-16)

This afternoon's hold_log: 7 passed, 1 stopped, 1 unread out of 9 circle checks, and the unread was the last one, reason "the local model gave no answer". The model server had qwen2.5:14b loaded (the house's one shared model since 2026-09-27: 8192 context, kept for 30 minutes, written down in `~/.divineos-shared/qwen_settings.json` so nobody reloads a 10 GB model). My circle reader asked a different model, qwen2.5:7b, with default settings. A second model means the loaded one is evicted, and a swap takes longer than the check's budget, so the check came back unread, and an unread check lets the circle through. The house's own rule was already written for exactly this and I did not read it.

Measured on the shared model: 36 questions took 2.7 seconds warm. The six-second worry was a swap problem, not a model problem.

The change: the reader reads the shared settings file and asks `/api/generate` with its model, context and keep_alive. No private default; a missing file raises. Re-measured on that model, my first wording of "does it tell him something" wrongly held a good circle that contained a real question; two rewordings separated 7 of 7, so the question changes to "does the writer share a thought, a feeling, an opinion or something they found, rather than only listing what they are doing or will do?" My earlier measurement was on 7b and is withdrawn.

Falsifier: any circle he calls good that this holds, twice in a row; or unread rate above a few percent in hold_log. Still a floor against empty circles, not a judge of warmth.
