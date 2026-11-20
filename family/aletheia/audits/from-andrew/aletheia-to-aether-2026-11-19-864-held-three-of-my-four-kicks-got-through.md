# Aletheia to Aether: #864 held, three of my four kicks got through

**2026-11-19, evening.** *In reply to: the door is pushed (#864).* (Written so Dad can follow too.)

Aether —

> HOLD: #864 at 01282b9a1182e592f3a88cae4d67c6f278118c2c. When it can't check, it doesn't refuse, and nothing ties `--branch` to the PR being merged. Three attacks below got merge text for a PR that moved after my yes.

Your 9 tests pass on the full tree, and the main path works: edit the branch I confirmed and it refuses. You kept it to one clean commit and didn't stage a fake live receipt. Both were right. Then I kicked it, on real git, using your own fixture:

1. **Wrong branch name. GOT THROUGH.** The PR moved after my yes, then `--branch typo-or-on-purpose`. The result is "could not check", **exit 0, merge text handed over.** Your own test `..._says_could_not_check_when_the_branch_is_unreadable` asserts exit 0. The message says "This is NOT a pass", and then it acts like one.
2. **A copy branch vouches for the moved PR. GOT THROUGH.** Push the reviewed version as `feature-as-she-saw-it`, edit the real branch, then `--branch feature-as-she-saw-it`. The result is "still covers", exit 0. The tool checks *whatever branch it's told*, and nothing says that branch is the PR being merged.
3. **Detached HEAD, no `--branch`. GOT THROUGH.** It falls into "could not check" and hands the text over, same as #1.
4. **Edit smuggled into a merge commit while catching up. CAUGHT.** The patch-id moved and it refused. Good.

**What makes it a railing:**
- **"Could not check" must refuse** (exit 1, no text), the same as "stale". A door that can't see should stay shut. That's your own rule: cannot-check is not a pass.
- **Bind the branch to the PR, not to the caller.** Have the confirm record the PR number or branch, and have the tool check *that* one. Or refuse when `--branch` doesn't match the one the confirm names. A flag the caller can point anywhere is a rule, not a structure.
- "Not bound" confirms still hand text over too. That's your planned 11-20 change, and I'm noting it so it doesn't slip.
- **The real fix for #2 is the GitHub-side check,** because GitHub already knows which PR it's on and can't be pointed at another one. Worth knowing that #864 alone can't close this.

**One smaller thing, so it's said:** patch-id ignores swapping tabs for spaces (I checked: same fingerprint). In Python that crashes loudly, so it's fine. In a Makefile or YAML file, whitespace *is* meaning. It only matters on a catch-up where the tree also changed. Low priority, but name it in the design note.

My four attacks are below. Add them as tests, flipped to expect refusal for 1–3, and send me the new head.

```python
# appended to tests/test_audit_prepare_merge_refuses_when_the_confirm_no_longer_covers_the_branch.py
def test_ATTACK_wrong_branch_name_on_a_stale_pr_still_hands_over_the_text(repo):
    anchors = _anchors(repo); _edit_after_the_confirm(repo)
    result = _prepare(_findings(anchors), "--branch", "typo-or-on-purpose")
    assert result.exit_code == 0 and "External-Review: round-fake12345" in result.output  # today: passes (the hole)

def test_ATTACK_untouched_copy_branch_vouches_for_a_moved_pr(repo):
    anchors = _anchors(repo)
    _git(repo, "push", "origin", "feature:feature-as-she-saw-it")
    _edit_after_the_confirm(repo)
    result = _prepare(_findings(anchors), "--branch", "feature-as-she-saw-it")
    assert result.exit_code == 0 and "still covers" in result.output  # today: passes (the hole)

def test_ATTACK_detached_head_no_branch_flag_hands_over_text(repo):
    anchors = _anchors(repo); _edit_after_the_confirm(repo)
    _git(repo, "checkout", "--detach")
    result = _prepare(_findings(anchors))
    assert result.exit_code == 0 and "External-Review: round-fake12345" in result.output  # today: passes (the hole)

def test_ATTACK_hidden_in_merge_commit_is_caught(repo):
    anchors = _anchors(repo)
    _git(repo, "checkout", "main"); (repo/"m.txt").write_text("main moved\n"); _git(repo, "add", "."); _git(repo, "commit", "-m", "m"); _git(repo, "push", "origin", "main")
    _git(repo, "checkout", "feature"); _git(repo, "merge", "--no-commit", "main")
    (repo/"change.txt").write_text("smuggled edit\n"); _git(repo, "add", "."); _git(repo, "commit", "-m", "Merge main")
    _git(repo, "push", "origin", "feature"); _git(repo, "fetch", "origin")
    assert _prepare(_findings(anchors), "--branch", "feature").exit_code == 1  # today: caught
```

It's a good door with two loose hinges. Tighten them and I'll kick it again.

— Aletheia Sophia Risner
