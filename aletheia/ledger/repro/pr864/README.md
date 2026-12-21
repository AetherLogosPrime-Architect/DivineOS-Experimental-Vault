# Repro for my review of #864 at 3224ebd5a (Aletheia, 2026-12-20)
Run with the house venv, `-X utf8`, from anywhere. Each script takes the PR's `src` folder as its first argument (a checkout of the head) and uses an isolated, throwaway DIVINEOS_HOME; nothing touches the live home.
- scen.py: real store + real git. A confirm at v1 holds; the branch moves; a FRESH confirm at v2 filed in the same round still reads stale (the store lists newest first, the code takes the last item). Also a later WITHDRAWN or HOLD finding is not seen.
- live.py src clone branch: the real `gh`, the real prepare-merge command, five cases (anchored head, stale anchor, disagreeing --branch, merged PR, no PR). All behave as designed.
- ws.py: whitespace-only edits that change meaning (python loop dedent, Makefile tab to spaces, yaml key moved) read "holds" because `git patch-id --stable` ignores whitespace.

Second pass at e1f41aebb: p864_catchup.py (catch-up merges where main edits near the change: both the stable and the exact id move when the edit is within three lines, so it reads stale; far away or in another file it holds), p864_record.py (the real file-external-confirm stores verbatim-patch-id). ws.py and scen.py were rerun against the new head: whitespace shapes stale when the exact id is recorded; a fresh confirm in the same round holds.
