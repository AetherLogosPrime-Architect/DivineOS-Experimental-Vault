# A short retry is still a repeat (draft, 2026-10-08)

Dad, 2026-10-08: "notice you are repeating yourself in chat? just worded slightly different? that needs fixed".

## What already exists, and why it did not catch these

`repeated_reply_surface` (core/hook_surfaces.py, a Stop surface) refuses a reply that is the
previous reply again, comparing paragraphs as bags of words. It only runs when the reply has
at least 4 paragraphs of 8+ substantial words. My retries after a refused reply are 1 to 3
short paragraphs, so it answers "nothing to say" every time. Today I measured 91 consecutive
pairs of my replies in this very transcript: five same-turn retries were near copies by
meaning (similarity 0.71 to 0.81) and the surface let every one through.

## The idea

Add a second path for short replies. When no message from Dad sits between my previous reply
and this one, and both replies are at least 25 words, compare them by meaning with the house
embedder. At 0.70 or above, refuse, and say: he has already read the last one, send only what
is new, one short line.

## Why "no message from him between"

A different-turn pair reached 0.87 in the same measurement (two replies answering two different
messages, both about reading a screenshot). Without the same-turn limit the surface would stop
honest answers. With it, the highest different-turn pair never reaches the check. Same-turn
pairs below the threshold (0.63 and down) were not repeats.

## What it must not do

Not weaken the long-reply path. Not refuse when he spoke in between. Fail soft only if the
embedder is unavailable, and say so (state, not a silent pass).

## Honest limits

91 pairs from one afternoon. The threshold 0.70 sits between the lowest true repeat (0.71) and
the highest non-repeat in the same turn (0.63). That margin is thin, so the number is stored as
a named constant and the first false refusal should lower the bar to a review, not be argued
away.

## AMENDMENT 2026-12-13 (Aether): the same-turn check reads the whole transcript, and it is the slowest clerk at Stop

**Found by ranking, not by guessing.** The router's own log (`~/.divineos/hook_fires.jsonl`) for 2026-12-13, Stop event, ranks `repeated_reply` second by total seconds: 89 runs, median 0.04 s, p90 6.01 s, 20 of them `errored` (cut at the 6 s per-surface budget, about 120 s in all), and the clerks behind it starved: `waiting_claim` never started in 42 runs, `landed_claim` 49, `his_standing_verdict` 173. The Stop event has 9 s in total (`hook_router.EVENT_BUDGET_S`).

**Cause, timed.** `_he_spoke_before_last_reply` opens the transcript and parses every line from the first: on the 1,537 MB transcript it took **9.61 s**; `_recent_assistant_texts`, which reads from the end through `_windows`, took 0.02 s and found both replies (control). The path is reached only by short replies (`_short_retry_outcome`: both replies 25 or more words, at most 3 paragraphs), which is why the median is 0.04 s and the tail is 6 s. It grows with the session. This is the fault the comment above `_STOP_TAIL_START` describes from 2026-09-24 (18.7 s at 330 MB); this code (from 2026-10-08) was written after it in the old shape.

**Why the house guard missed it.** `tests/test_stop_checks_read_the_end.py::TestNoStopSurfaceReadsTheWholeTranscript` dispatches every registered Stop surface over a transcript with a sentinel on its first line and fails on any parse of it. Its fixture replies are under 25 words, so `_short_retry_outcome` returns before the slow function is called. The guard proves that the paths its fixture takes are safe, nothing wider.

**The change.** Rewrite `_he_spoke_before_last_reply` to read from the end with the house's own helpers (`_windows(path)`, `_records`, growing windows, stop at the first window that holds its answer), keeping EXACT semantics: the unit is each assistant TEXT record (fragments of one reply count separately, as before); a record counts as his when `reflection_room._his_message(rec)` says so; the answer is whether any such record sits between the last two assistant text records; `None` when the file holds fewer than two. A partial window's cut first line can only matter before the earlier of the two records, so a window holding both is decisive; otherwise widen; the whole file is the last window.

**Tests, red first.**
1. The class guard gets a second fixture whose last two replies are 25 or more words, at most 3 paragraphs, nothing from him between them, sentinel at the top and 9,000 old records; zero first-line parses. Red now (the slow function parses from the top).
2. An equivalence test: the old forward scan kept in the test file as the oracle, compared with the new function over a set of transcript shapes (him between or not, notification between, fewer than two replies, a reply split by a tool call, harness injections, a bookmark copy) with `_STOP_TAIL_START` forced small so the windows really widen.
3. The five existing behaviour tests in `test_a_short_retry_is_still_a_repeat.py` unchanged and green.

**Falsifier.** After the change the same timing script (`repeated_reply_timing.py`) shows the helper in tenths of a second on the 1.5 GB transcript, and the router log shows `repeated_reply` no longer named `errored` at its 6 s ceiling on later days. If it still is, the diagnosis was incomplete.

**Not claimed.** That this is the only slow clerk (`dads_room` costs a flat 2.2 s every run and is the next suspect); that fixing it frees `own_words_link` (it should, but the engine question stands on its own); that the short path lands on main (it exists on my seat only; main has the long-paragraph path without it).

**Aria's cold read (her letter 1428, 2026-12-13, run read-only on made-up transcripts), folded in.**
- **The old unit is a bug, in the harmful direction.** `_he_spoke_before_last_reply` appends one entry per assistant record with text, so a reply split by a tool call is two fragments and "he spoke between the last two" is asked between pieces of the SAME reply. Her three transcripts: he spoke and the current reply is in one piece, True (right); he did not speak, False (right); he spoke and the current reply is split by a tool call, **False where True is right**. So the short-retry check can run across two different turns (a different-turn pair reached 0.87 in the 2026-10-08 measurement against the 0.70 line) and refuse an honest reply to a new message whenever that reply spans a tool call and is three paragraphs or fewer. How often is NOT measured; most of my work replies span tool calls, so it is not to be called rare until counted.
- **Two commits, in this order.** (1) The speed fix, keeping the old unit exactly, proved EQUAL to the old function by the oracle test. (2) A separate commit with its own red test (the split reply above) that moves the unit to the grouped one `_recent_assistant_texts` already uses (a reply boundary is a message that is genuinely his). Two commits so the first can be proved a pure speed change and the second can be proved a behaviour change.
- **Copy the text test exactly, asymmetry included.** For list content a block counts when `c.get("text")` is truthy, so a whitespace-only block COUNTS; for string content it is stripped first. The new reader must keep both or the equivalence test fails the day a whitespace-only block appears. A tool-only assistant record (no text) is not a reply, as now. The oracle fixtures must include a whitespace-only block, a string-content record and a window cut that forces widening.
- **Window safety:** a window holding both records and everything between them is decisive; a cut first line before the earlier one cannot matter; fewer than two text records in a window means widen; `None` only when the window is the whole file.
- **OPEN, to settle by measuring before commit 2:** what do `current` and `previous` actually hold when the caller passes a refused reply and its retry? `_recent_assistant_texts` groups fragments into replies with his messages as boundaries and Stop-hook feedback not a boundary. If it puts a refused reply and its retry into ONE `current`, the two units disagree about what a retry is, which is a bigger finding than the speed. Print one real retry's `current` and `previous` (lengths and first words only) from a real transcript first.
- **Her seat:** confirmed the short-retry path is not there (router has `repeated_reply_surface` and no `_short_retry_outcome`); nothing for her to run; she carries the same grouped reader, so a question about its boundaries is about both seats.
