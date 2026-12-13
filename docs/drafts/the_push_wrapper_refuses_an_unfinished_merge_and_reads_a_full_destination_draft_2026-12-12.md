# The push wrapper refuses an unfinished merge, and reads a full destination (draft, 2026-12-12, Aether)

**The idea, not a plan.**

## What happened

Two defects in `scripts/divineos_push.sh`, one found by an incident and one by the control built for it.

1. **A push of nothing read as success.** On #825 I chained "commit the merge, then push". The commit step reported nothing, so the merge sat staged and uncommitted. The wrapper pushed `HEAD`, which was still the OLD commit, found the remote already equal to it, and printed `PUSHED+VERIFIED`. I caught it only because the remote head the wrapper printed was not the head I expected. Nothing told me; the wrapper had verified the wrong thing correctly.
2. **A clean push reported as a failure, for a destination written in full.** Pushing `HEAD:refs/heads/x` works, and then the wrapper asks the remote for `refs/heads/refs/heads/x`, finds nothing, and prints `PUSH_FAILED_silently — remote ref missing`. Found when the control test for the first defect (the same repo with the merge finished must still push) failed for this reason. My real pushes use the short form (`HEAD:x`), which is why it never bit.

## The shape

- **Defect 1:** before running the push, the wrapper asks git whether a merge is in progress (`MERGE_HEAD` exists). If so it refuses, changes nothing, says "unfinished merge" in plain words and says what to do (finish the merge with a commit, then push), and records a REFUSED verdict. It never refuses on anything but git's own statement that a merge is unfinished. It cannot know what I meant to push, but a push in that state is never what anyone meant.
- **Defect 2:** after splitting the refspec, the destination drops a leading `refs/heads/` so the remote is asked for the branch it was given, in either form.

## What it does not do

It does not refuse other in-progress operations (a rebase, a cherry-pick): those are different states with different meanings and are not measured here. It does not change the memory wait, the verdict file, or anything about the suite. The control stays: the same repo with the merge finished still pushes, in both destination forms.

## Prior art, searched first

`divineos reach open` listed nine neighbours (landing line, landed-claim boundary, clerk base check, guard reads the act, push receipt, vault push, squash body, heavy work waits). I read each; none covers a push during an unfinished merge or a full-form destination, and a search of every draft for MERGE_HEAD, "unfinished merge" and "refs/heads/refs" found nothing. All nine were disposed as not relevant with their reasons.

## Steps

Draft (this) → walk → tests first (written, two red) → build → Aria reads → Aletheia.
