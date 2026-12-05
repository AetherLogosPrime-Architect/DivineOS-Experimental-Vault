# A push to the vault is not a push toward main (2026-11-30)

Status: draft, nothing built. Mine (Aether). For Aria to read cold, then a walk with a Breaker, then tests first.

## What happened, measured

At 5:30 AM on 2026-11-30 I tried to put three unpushed branches (the live branch and two work branches) into `DivineOS-Experimental-Vault` as backups, as Dad told me to. The branch push gate (`.claude/hooks/check-branch-on-push.sh`) blocked the push. It reported that the branch was 21 commits behind `origin/main` and that one file would be deleted "within tolerance", and it named a kill-switch file as the only exit. That report is true and irrelevant to a backup: a vault push is never merged into main, so base freshness and deletion shape cannot hurt anything. The permission layer then refused my writing the kill-switch file, correctly, because switching off my own check is something I do not get to do on my own say-so. So the correct, authorised backup was held up by a check that was answering a different question.

Dad's rulings that make this a gate defect and not a bypass story: 2026-11-15, the vault needs no checks, bypass them if nothing breaks; 2026-11-18 and 2026-11-20, everything unfinished goes to the vault and only finished, wired, tested, audited work goes to main.

## The shape of the fault

A gate built for one destination (main) judges every push by main's rules. The destination is a fact the gate already has: the remote name in the push command. A kill-switch that every backup must reach for trains the optimizer to reach for it (truth #11): the exit becomes a habit instead of a rare emergency, and each use opens a claim and a structural-fix obligation that was never owed.

## The change, small

1. The gate reads the push's target remote, as an exact structural field of the command (the remote name that follows `git push`), not by matching words in the command text. If the remote resolves to the vault repository's URL, the gate does not run its main-bound checks and says so in one line ("push to the vault: base freshness and deletion shape are not checked").
2. The vault URL is held in one place the gate and its tests both read, so the exemption cannot drift from the remote.
3. A push whose remote is anything else, or whose remote cannot be resolved, is checked exactly as today. The exemption fails closed: unknown means checked.

4. **A dry run is not a push, and must not spend the key** (Dad 2026-11-30, "yes you can write it into the gate", after my own dry run spent a one-push bypass and I had to ask for another). The matcher that decides "this command is a git push" is `core/push_detection.py` (`is_git_push_command`, with `pushes_only_tags` already carved out the same way). A `--dry-run` (or `-n`) on the push is an exact option of the command, not a phrase in it; the gate should treat it as it treats a tags-only push: nothing is pushed, so nothing is checked and no key is spent. If the option cannot be read with certainty (quoted oddly, built at run time), the gate treats it as a push, so the carve-out fails closed.
5. **When a key IS spent, the gate says so in one line** ("kill-switch spent for this push; the next push needs a new reason"), and when a later layer then refuses, its message names that the key is already gone. Aria measured on 11-15, and I met it on 11-30, that three layers stand in a row (this gate, then `check_branch_freshness.sh`, then push-readiness's substrate check) and the first one's key is spent before the later ones have spoken. Each layer should say what is still ahead of it, so the person pushing never learns the count by spending keys.

## What it must not do

- Exempt by a word in the branch name (a branch called "backup" going to main must still be checked).
- Touch the kill-switch path for other remotes, or make the vault a way around the rule that nothing unfinished goes to main.
- Read the push command's text for meaning. The remote name is a field, not a phrase; if the command cannot be parsed to one remote, the gate checks.

## Tests, written first

- A push to the vault remote with a branch 21 behind main passes the gate without a kill-switch.
- The same push to `origin` is still blocked with the same report.
- A push to a remote named `vault` whose URL is NOT the vault repository is checked (the name alone does not exempt it).
- An unparseable push command is checked, not exempted.
- Hollowed once: removing the URL comparison makes the third test fail.

## Falsifier, counted

The next ten pushes to the vault each pass without a kill-switch file being written, and the next push to any other remote that is behind main still reaches the gate. If a kill-switch file is written for a vault push again, the exemption missed a path.

## Addendum, 2026-12-05: it is already built, and not carried

Found by tripping on its absence while backing up the live seat. Aria built the URL-based vault skip on 2026-11-15, commit `4e4aa53f3` (`push_detection.pushes_only_to_vault`, the pre-push template keyed on the URL git passes, 80 tests, a real branch landed with it live). It exists only on `vault/backup/aria-house-2026-11-30` and `vault/backup/aria-house-before-catchup-2026-11-30`; not on main, not in my tree. So the work is a CARRY, not a build: cherry-pick `4e4aa53f3` onto a fresh branch off main, tests, a walk, Aria's reading (it lands on both seats), Aletheia.

Three more things tonight showed that her change does not yet cover, each to confirm before building: (a) the test gate at push (`DIVINEOS_SKIP_TESTS`) still ran red on a vault-only backup until Dad said to skip it by hand; (b) the type check at commit refused a backup commit of unfinished files, so a vault-only worktree needs its own path there; (c) `scripts/divineos_push.sh` looked for the pushed ref on `origin` and reported PUSH_FAILED_silently for a push that had landed on `vault` (read with `git ls-remote vault`): it should check the remote it pushed to. Dad 2026-12-05, as typed: "Yes you can skip anything needed to push to the vault, its exempt for a reason or it would just be another main".

## Order

Cold read by Aria, a walk with a Breaker on the first edit, tests first, the change in a scratch tree. The hook is on the guardrail list, so it goes to the audit like any other hook.
