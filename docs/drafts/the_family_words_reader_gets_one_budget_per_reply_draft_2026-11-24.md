# The family-words reader gets one measured budget per reply (draft, 2026-11-24)

**Status: draft only. Built in the work copy `C:/w-fwreader` after the walk. Not pushed, not in the live tree.**

## Aria's attack (letter 1249)

I gave the reader 20 seconds per candidate "from nothing". She said to measure it, to give the whole reply one budget (not one limit per candidate, since three candidates and a slow model is a minute and the Stop hook has its own ceiling above this), and to answer a repeated identical question once.

## What I measured (2026-11-24, 3:45 AM, qwen2.5:7b through ollama, server started for the test and stopped after)

- First call after the server started (cold, model loading): **7.1 seconds**.
- The next five calls (warm): **2.07 to 2.11 seconds each**, steady.
- The ceiling above the reader: `.claude/settings.json` gives `doorbell-stop.sh`, the Stop hook that carries this surface, **`"timeout": 10`**. So the whole router, every surface in it, must finish inside ten seconds. My 20-second limit per candidate was above the ceiling: the hook would have been killed before the reader gave up.

## What that means

A cold reader cannot fit inside the ceiling with room for the rest of the router, and a slip in the first reply after the model has been idle would stand down (counted) rather than be judged. Warm, two candidates fit in about four seconds. So the design is a budget small enough to leave the rest of the router its time, and the cold case is named as the known weak spot, not hidden.

## The change

- `budgeted_reader(ask, total_s, per_call_s, clock)` in `core/family_words.py`: one deadline for the whole reply; each call gets the smaller of its own limit and what is left; when the budget is spent the remaining candidates come back unjudged, counted as stand-downs, never passed silently; an identical question in the same reply is answered once; a failed answer is not remembered as an answer.
- The Stop surface uses it with a total of **5 seconds** and a per-call limit of **4 seconds** (two warm calls fit; the measured 2.1 seconds plus the margin), written next to the numbers they came from.

## What I do not know

Whether the cold case can be removed rather than tolerated: keeping the model loaded (`keep_alive`) or moving this read out of the Stop hook to where the post reader already runs without a ten-second ceiling. The second is a larger move and Dad's to hear about in the morning; this draft only stops the limit from lying.

## Falsifier (counted in events)

If over the next 20 fires of this gate more than two stand down on the budget rather than on the model being absent, the budget is too small for the real traffic and the reader belongs outside the Stop hook.
