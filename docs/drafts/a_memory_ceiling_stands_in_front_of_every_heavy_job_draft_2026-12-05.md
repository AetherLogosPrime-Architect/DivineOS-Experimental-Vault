# A memory ceiling stands in front of every heavy job (draft, 2026-12-05)

**The idea, not a plan.** Dad, 2026-12-05 2:03 PM: *"whatever tests you are running need some capping.. you are maxing
out the RAM and causing my computer to freeze.. nothing should EVER be using more than 95% memory and even that is
pushing it."*

**What exists.** `core/system_load_check.py` (Andrew 2026-07-30, recalibrated 08-01) already refuses a heavy job when
free memory is low or when the projected use after the job would pass a ceiling (default 92 percent, from his own
98-99 percent observation minus six points of margin). It is wired to ONE door, `scripts/check_push_readiness.sh`. A
reach search for prior art came back "not found on the code axis", which is itself a finding: the instrument did not
surface the module I then read by hand. A search of the drafts folder found nothing on local memory (the CI draft of
2026-10-28 is about parallel runs, not RAM).

**The gap.** Every other way I start a heavy job goes past it: a hand-run pytest, mypy, `scripts/precommit.sh`, and the
per-edit test hook (`run-tests.sh`, which starts a pytest run after each edit with no memory check at all). This is
Dad's pattern from today: wired to a destination, not to where the habit is.

**The shape.** One module that finds the job by the PROGRAM that runs, never by words in the line, and asks the
existing check. One PreToolUse surface in the router (so no new hook). The per-edit test hook calls the same check and
says out loud when it skipped a run. Nothing new to remember: the cheap path (just run it) and the right path (it asks
first) become the same path.

**What I do not know.** Which of my runs actually spiked his memory. At rest the machine read 37 percent used; the spike
was not caught. The guard is built against the shape of the failure, and the pre-registration (prereg-96aa568feadf)
names the reading that would show it did not help: a freeze, or a reading above 95 percent, during a job the guard
passed.

**Not covered, said plainly.** A job started by a script or `python -c` that spawns pytest itself; processes started
outside the shell tools (the memory link's own Python, the editor); and a second job begun a moment after the first,
since the check reads memory at the start and the first job's cost only shows once it has grown.
