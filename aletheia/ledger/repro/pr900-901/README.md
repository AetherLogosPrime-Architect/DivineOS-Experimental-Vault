# Repro for #900 (7a95cefd1) and #901 (d3cec90c3), Aletheia 2026-12-20
p900_probe.py <label> <src folder>: six path shapes through target_dir; run it on main and on the PR. Four normal shapes give the same answer; the stray-file shapes differ, as intended.
p901_probe.py <src folder>: a real bare origin and two clones; the seat has a STALE local branch, then none; shows head-id reading (A, D, F, G) vs the bare-name read (B, C) and an unfetchable head (E).
The house test test_the_target_folder_is_read_from_the_call_not_the_hook was reproduced by running pytest with --basetemp inside a scratch folder whose name has a space, with a zero-byte file named like the front of that path; it fails on main code, passes on #900.
