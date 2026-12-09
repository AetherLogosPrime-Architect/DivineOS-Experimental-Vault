# The doorman logs every hold so it can be tuned (draft, 2026-12-09)

Status: OPEN. Small, and the measuring half of the proportion draft (`the_build_flow_scales_to_the_act_not_the_location_draft_2026-12-09.md`).

## Searched first
`docs/drafts` for doorman logging or hold counts: the proportion draft names the gap, Aether's cold read names it as a finding ("a gate that cannot say how often it fires cannot be tuned"), and nothing else describes recording holds. `work_item_doorman.py` has two tables, `work_items` and `work_item_bypasses`; a bypass is counted, a hold is not.

## The gap
The build door can say how often it was bypassed and cannot say how often it refused, on which files, or how large the edit was. My only count (283 refusals in one transcript, 4 comment-only) came from scraping a session file, which is one instrument over one session. Dad has asked for proportion "for a long time"; a design that scales ceremony to the act cannot be tuned, or shown to have worked, without the door's own record of what it holds.

## What to build
- A table `work_item_holds`: when, work item, tool, the paths, the decision (HELD or CANNOT_CHECK), which stations were missing, and two sizes of the edit (lines in the old text and the new text, or lines written). Written at the moment of the hold, from the decision the door already computes.
- `divineos work-item holds`: a read-only summary (total, by place, by size bucket, by decision, most recent), with the unreadable case said, not shown as zero.

## What it must not do
Slow or stop the door: writing the row is fail-soft and says so on failure (the door's own rule: the door must never be stopped by its own bookkeeping), and a failure to write is itself counted where it can be seen. It records only what the hook payload already carries; it stores no file contents, only line counts and paths.

## Slots
1. A recorder that silently never writes, so the count reads zero and looks like a quiet door. Closed by the summary printing the date of the newest hold and the count of failed writes beside the total.
2. The door asked twice for one edit (retries) double-counting. The row carries the item and tool and path; the summary says "holds" not "edits" and the draft does not claim otherwise.
3. Logging as a toll: it must cost the edit nothing. One small insert after the decision is made.
