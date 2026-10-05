# Installed git hooks are compared to setup, both ways, at session start

**Drafted:** 2026-10-04, late night, by Aether, after Aria's note: "Check whether your installed hooks match your setup. It's the same silent hole, and nothing flags it."

## What we found

- Aria's house: the merge check was in setup but not installed, because the install was older. Two checks never ran there.
- Mine, checked the same night: two of six hooks differ, in **both directions**. Installed `commit-msg` lacks setup's merge-resolution test check. Installed `pre-push` has a deletion-only skip that setup lacks.
- The session-start guard looks for one marker in one hook, so neither was flagged. Marc's audit (2026-07-16) already named that this layer only installs by hand; nothing has compared it since.

## The shape

- One check in shared code (`core/git_hooks_drift.py`); both seats install it. Aria: "two copies of a check about two copies drifting would be a joke at our own expense."
- At session start, for every hook setup writes: **match**, **missing**, or **differs**, and for differs, which way: lines setup has that the install lacks, lines the install has that setup lacks, with a count and the first lines of each.
- **It never overwrites.** A reinstall loses whichever side the install alone had, so the merge is for whoever reads it.
- One line on every differ (Aria's): a hook that comes back after drifting has its first real run ahead of it, and that run is its first test. Hers broke four ways on its first job.
- Quiet when everything matches. Says "could not read" when it can't, never "match".

## Complement (what it lets through)

- A hook setup doesn't write (a hand-installed one) is outside its view; it names how many installed hooks it did not judge.
- Setup's unquoted heredocs expand at install; a literal compare would call those "differs". Tested against the real install: four of six match literally today.

## Steps

Draft (this) → walk → build with a real-install test → Aria cold → Aletheia.
