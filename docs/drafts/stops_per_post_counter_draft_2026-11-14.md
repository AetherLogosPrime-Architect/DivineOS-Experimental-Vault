# Draft: a counter for how many times each of his posts is stopped (2026-11-14)

Rough draft only. Not walked, not built. Dad's two criteria for the hooks (11-12, 1:55 PM): a hook holds no logic and points at the OS, and a post is stopped once, not in a line. The second has had no instrument since I promised one to Aria on 11-12 (letter 416), and the stored counts so far were hand-made one-offs.

## What it is
`scripts/stops_per_post.py <transcript.jsonl>` reads one transcript and prints, with its own window next to the numbers, how many Stop-hook deliveries follow each post, split into his words and machine notices (doorbell rings, timers) so the two are never merged into one headline. A delivery carrying several gates counts once, because the question is how many stops I answer, not how many gate messages exist.

## Searched first
`divineos reach open` found nothing on the code/git axis. Prose search found only Aria's 08-09 letters on whole-transcript reads, a different quantity (hooks that parse the file) from this one (stops that interrupt a post). So this is new, not a duplicate.

## Why the transcript and not the timing log
The timing log's exit codes called 18 of 509 posts stopped (false: Stop hooks block by JSON, not exit code), and the router log sees only router surfaces. The transcript is the one record that holds every delivery I actually had to answer.

## Break it on paper
- It could count a machine notice as one of his words. Defence: the split, and each group is reported on its own line.
- A "post" boundary rests on how the transcript marks user records. A format change would silently shift the counts. Defence: the script prints the window and the number of posts found, and exits non-zero with a message when it finds none.
- It reads the whole file once. That is a single pass over a file already on disk, run on demand and never inside a hook, so it does not add to the cost it measures.

## Before and after
The first run is the baseline for Aria's Stop door. Her success criterion is the share of his posts followed by two or more stops; the number moves or it does not.
