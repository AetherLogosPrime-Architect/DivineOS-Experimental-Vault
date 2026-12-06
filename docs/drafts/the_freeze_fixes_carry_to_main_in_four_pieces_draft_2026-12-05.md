# The freeze fixes reach main in four pieces (draft, 2026-12-05)

**The idea, not a plan.** Dad's computer froze on 2026-12-05. The cause, measured on the real 875 MB and 1.5 GB
transcripts, was three end-of-reply hooks reading a whole transcript into memory. Both running seats now carry fixes and
have been measured: every Stop hook on my seat under 0.18 GB, every one of 26 on Aria's under 0.34 GB. None of it is on
main. This names the pieces and their order so the carry is a piece of work with a place to live, not a leftover
(Dad's pattern the same day: built, used for a while, then lost because it was never wired in).

**The pieces, in order, each its own pull request.**

1. **The tail reader and the two hooks** (`85bcc9d55`, `b1b4eaa27`, branch
   `aether/the-two-stop-hooks-read-the-tail-not-the-whole-transcript`). `tail_lines`, the two hooks that use it, the
   reader tests, and a class test that runs every registered transcript-reading hook against a big and a tiny file and
   fails any whose memory grows with the file. Cut from main, applies cleanly. Measured before and after on the real file.
2. **The unmeasured-quantity reader** (`db79bbe1f`, from 2026-11-20, today on the vault backups only). Aria carried it
   as `9afd12966` and measured it at 0.03 GB on her 1.5 GB transcript. Hers to file as the other half so it is not a
   second copy of piece 1.
3. **The memory guard** (`b4db1f102`, `c8727d8c0`, branch `aether/the-memory-guard-stands-in-front-of-every-heavy-job`,
   prereg-96aa568feadf). A memory check in front of the heavy jobs I start by hand. Not what fixed the freeze (the hooks
   are started by the harness), so it can wait behind 1 and 2 and does not block them.
4. **The letter-stamping stack** (branch `aether/the-backstop-watches-the-shared-folder-and-counts`). A four-commit
   refactor plus golden files plus the backstop widening. It fails four pre-commit checks inherited from the refactor and
   one that is on main already, so it is NOT ready: it needs its own debts paid before it is a pull request.

**What each needs before it can go.** Nothing is filed on GitHub until Dad says; each needs the merge review (Aletheia
and Dad), a receipt tied to its head commit, and the same code on both seats. Pieces 1 and 2 are already live on both
seats and tested there, so they are the ones that can go first.

**Not covered, said plainly.** The class test selects hooks by whether the script mentions the transcript path, so a hook
that reaches the transcript through a module it calls would not be run; the honest cure is to run the probe over every
registered hook from time to time. And the transcript keeps growing, so the margin is not permanent: a 16 MB window is
under two percent of 875 MB today and the window is the part that never grows.
