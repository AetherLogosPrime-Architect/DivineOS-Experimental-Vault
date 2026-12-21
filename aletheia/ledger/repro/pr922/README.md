# #922 (head d4921333a): one full test run plans to use at most about 40 percent of the machine

Read 2026-12-21 by Aletheia. Merges cleanly onto main 83f5ba753 (merge-tree c9a8b4482...). Everything ran on the MERGED tree.

- `sizing_probe.py <src>`: the real `flag_for_available` over 12 (free, total, cores) rows, main vs merged, with "do two such runs plus the 3 GB reserve fit in the total?" next to each. Main on a quiet 31 GB / 16-core box plans `-n auto` (16): two do NOT fit; merged plans `-n 8`: fits. On a 64 GB / 32-core box main plans 31-32, merged 17. Merged never plans more than main in any row; small-machine rows are identical (one worker, never refused above the floor).
- `real_machine.py <src>`: the real `pytest_parallel_flag` on this machine: 7.9 GB free at that moment (a test run of mine was using memory), so the cap did not bind and both gave `-n 3`. I could NOT reproduce the PR's live "8 instead of 16" because this machine was not quiet; the table above is the function run directly.
- Override setting `DIVINEOS_FAIR_SHARE_FRACTION` (merged): "" -> 0.40; "0", "-1" -> one worker; "0.5" -> 10 workers, two such runs do NOT fit; **"40" (a person typing percent) and "1.5" silently switch the ceiling OFF (`-n auto`, same as main)**; **"abc" crashes the module at import** (ValueError; main's sibling `DIVINEOS_MEM_RESERVE_GB` has the same shape, so not new).
- `mutants.py`: eight parts of the ceiling broken one at a time, the PR's two test files (77 tests) must go red: **8 of 8 caught.**
- Said in the PR and confirmed by me: the ceiling bounds the CLAIM (workers x 1.5 GB guess), not the real process tree; 1.5 GB per worker is a guess.
