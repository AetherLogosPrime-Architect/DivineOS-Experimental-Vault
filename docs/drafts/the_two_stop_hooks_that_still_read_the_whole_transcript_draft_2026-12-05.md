# The two end-of-reply hooks that still read the whole transcript (draft, 2026-12-05)

**The idea, not a plan.** Dad, 2026-12-05 2:03 PM: his computer freezes and nothing should ever use more than 95
percent of memory. I first blamed my test runs. Measured instead: a run of the tests peaks under 1 GB. A watch of the
whole machine during ordinary tool calls caught two `python -c` processes, 3.65 and 3.57 GB, in the running checkout's
venv, and once a single process at 12.87 GB. Run one at a time against the real 874 MB transcript with a 5 GB cap,
exactly two hooks are killed at the cap within 1.5 seconds: `retrieval-tally-check.sh` and `lepos-channel-reflect.sh`.
Seven other hooks that also open the transcript stay at 0.07 GB, because they walk it line by line.

**Why they blow up.** Each does `Path(transcript).read_text(...).splitlines()`: the whole 874 MB file as one string,
then every line again as a list. With non-ASCII text the string is wider than the file, so a few GB each, and both run
together at the end of every reply.

**Prior art, and the same class again.** `docs/drafts/the_stop_checks_read_the_end_not_the_whole_draft_2026-09-24.md`
(on main) fixed this for four Python helpers in `hook_surfaces` and named the class and a structural test for it:
*"A surface that parses the whole file to find the last message fails the test — including one added next month."*
That test covers the router's surfaces. These two are standalone shell hooks with inline Python, so they were outside it.
Same lesson, a different door.

**The shape.** One bounded reader in `transcript_tail.py`, `tail_lines(path, max_bytes)`, that never reads more than
`max_bytes` (default 16 MB), used by both hooks. These hooks are advisory and fail open, so a turn whose answer is not
in the last 16 MB gives no answer this time, and does not fall back to a whole read (the fall back is what the
widening reader does, and it is the very read that froze the machine).

**The class, not the instance.** A test that runs every standalone hook script registered on the transcript-carrying
events against a synthetic 100 MB transcript with the answer at the end, under a memory cap, and fails any that holds
more than a small multiple of what a bounded read needs. Behaviour measured, no words matched.

**Not covered, said plainly.** Hooks that read other large files (the ledger, the logs); processes outside the hook
system; and a transcript so unusual that the last 16 MB holds no assistant turn at all.
