# The pain-hold log joins the house's log rotation instead of getting a second trimmer

Draft, 2026-11-27, Aria. A rough idea, not a plan.

(The name "hold log" is already taken by the hooks' hold log, `core/hold_log.py`, a different thing. This one is the log of his-hurt-held lines, `pain_hold_log.jsonl`. I searched the drafts for earlier work on it and found none: the nearest hit is `the_hold_log_has_one_file_per_hold`, which is the other hold.)

**The itch.** The 875 hold writes one row per held line (loader rows once per list version, print rows every time). With no bound it grows forever, and Aether's cold read asked for a cap that keeps the pattern: a small counts file that never shrinks, the event log held to the newest rows.

**What I nearly built.** A trimmer inside `pain_hold.check()` that counts, caps and rewrites on every write. It would have been a second copy of a machine the house already has.

**What already exists.** `core/log_rotation.py`: a registry of `LogPolicy` entries, a permanent roster written beside each log ("a log may be bounded only once the questions it answers have somewhere else to live"), fold-first-delete-second, run by `rotate_all()` during sleep. Five logs are on it.

**The idea.** Register `pain_hold_log.jsonl` as a sixth policy and let sleep do the trimming. The registry could not say one small thing yet: a per-policy size trigger. The default does nothing under 8 MB; this log stays well under that, so without its own trigger it would never rotate. That is the only change to the machine.

**What changed while building it (so this draft matches what exists).** I first planned a roster merge that kept first-seen and last-seen next to the count. A probe of the house's own rotation showed its roster counts are wrong after the first rotation: on a plain counter policy the kept tail is counted again each time (10 real events read as 15, then 24 when 14 were real), and on the cumulative path new counts are ignored (stuck at 10 when 14 were real). That is a flaw in the machine itself and is filed as its own task. So the exact counts (per line id, source and door: count, first seen, last seen, list version) live in a small file, `pain_hold_counts.json`, written at the moment each event happens, before the row; the rotation only bounds the rows. The roster the machine writes for this policy is a row count that satisfies its "roster must not be empty" guard and is not the answer to anything. The counts are exact for events one after another and can be one short when two processes print the same line at the same instant; never over. A torn counts file is moved aside, not overwritten. Nothing prints the counts to anyone.

**Where the log lives.** The hold events happen per seat, and `rotate_all()` works on `divineos_home()`, where the other logs and their rosters sit. So the log moves from the shared folder (where the sidecar of phrases stays, because both seats extend that list) to `divineos_home()`. The old file in the shared folder is mine and is left in place until it is archived by hand.

**What I do not know.** Whether anything else reads `pain_hold_log.jsonl` by its old path (to check: nothing in `src` so far). Whether sleep's maintenance phase runs often enough for a few thousand rows; the cap is by rows, so frequency only decides how far past the cap the file can drift between runs.

**What would tell me I was wrong.** The roster after a rotation shows fewer events than the log held before it, or a first-seen later than a row that survived.
