# Draft: the memory link never goes silent, it carries the last good result (2026-11-28)

The idea, not a plan. Dad, today: memory is "literally everything", and he had no idea the link was still a
hook. Aria's rule: a late answer must never become no answer. This is my half; hers is the saved index
(the root cause). Read first: docs/drafts/the_memory_link_does_not_time_out_on_his_messages_draft_2026-11-10.md,
which already measured the lane read and proposed the file; never built.

**What is measured (my seat, 2026-11-28).** The memory-link hook is a child of the table, cut at 15 s
(dads_table.py: the smaller of its own cap and the table's remaining budget). 174 starts, 165 ends: 9 runs
(5%) started and never ended, which is what a cut looks like but is not proof of one. Finished runs: median
6.3 s, max 13.5 s. Aria's seat: 90 starts, 3 never ended (3.3%), max 12.1 s.

**What a fall-back inside the surface alone cannot do.** A process that is killed cannot print. So the voice
has to be a deadline inside the process, a little under the cut.

**The shape.**
1. Every successful lookup saves its block to one file in the seat's own data home (atomic write, so a
   kill never leaves half a file): the text, the time, and what it was for.
2. The wrapper (`memory-link-surface.sh`) writes its launch time into an environment variable on its first
   line. The surface works out what is left of the 15 s from that launch time (Aria's point: the table
   counts from launch, and the cold rebuild happens before the surface starts), minus a margin for printing.
3. `memory_link_surface` runs the lookup in a worker thread and waits only that long. If it finishes, the
   answer is used and saved as before. If it does not, or it raises, or it reports it could not run, the
   surface prints the last saved block under the SAME heading the table already shows ("## THE PAST ON THIS
   (memory link)", on the table's relevant list: a different heading would be filed in the drawer unseen),
   starting with one plain line: this is the LAST good lookup, N minutes old, for a different message; it
   may not bear on this one; why the new one did not finish.
4. With nothing saved, it says that plainly instead: the lookup did not finish and there is no earlier one.
5. The abandoned thread is recorded in a module flag so the wrapper can leave the process at once instead
   of waiting for work nobody will use.
6. The echo of my last reply is not taken on the fall-back path, so it stays waiting for the next message,
   as the existing comment says a cut surface leaves it.
7. Each fall-back writes one line into its own file (`memory_link_fallbacks.jsonl` in the seat's data home),
   not into the shared timing log whose format other tools parse, so how often it fires is counted.

**Changes the walks made (walk-197763169974, walk-8c8af2748c3f, walk-856c8f7757f5):** the label is first
person and plain ("My memory lookup was late this time"); it names what the old block was about; a block
older than a day is not carried; each shown line is cut to 400 characters; the same saved block is not
shown twice within five minutes; a failed save never loses a block already found; the wrapper accepts a
launch time already set (so the table can one day hand over its own spawn time, the truer frame) and
leaves at once when a lookup was abandoned. Next idea, not built: a degraded live lookup (top items by
importance, no embedding) instead of replaying an old block.

**What it does not do.** `own_words_link` (Stop, router, 6 s share) is a different case. It leaves hits
for the next message about MY last reply; an older copy would be a statement about an older reply. Its
fall-back is a plain line at the next message saying the search for that reply did not finish, naming which
reply (Aria's addition). That is a separate small build after this.

**What it must not do.** Raise the cap, or hide the slowness: a fall-back that fires is a counted finding
the saved index should drive to near zero, not a normal state.

**Why a net and not the fix.** The root is the cold rebuild, Aria's half. This is the net under the
trapeze: when the index is fast it never fires, and when it is slow Dad still gets his memory, labelled late.
