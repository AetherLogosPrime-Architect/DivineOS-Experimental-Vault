#!/usr/bin/env python
"""Aletheia's receipt harness. Mine, in my seat, loads nothing from the house.

    python receipt.py <PR number>

It does the mechanical half of a verdict and writes what it saw to
ledger/receipts/. It never signs anything. A receipt is NOT A VERDICT until
every OWED line has been answered by me, in writing.

Rules it keeps (my notes, 10/11/12/16):
- the head comes from GitHub, and the object I fetched must equal the head I named
- every step says RAN, or NOT RUN with the reason; "could not look" never reads as "passed"
- the tests must pass at the head AND fail with the PR's code put back to main's
"""
import ast
import datetime
import json
import pathlib
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clean_merge  # noqa: E402  one door for 'does it merge'
import hooks_off  # noqa: E402  which hooks a head switches off
import clock  # noqa: E402  one door for the time
import hook_programs  # noqa: E402  a hook whose program no longer parses does nothing, silently (#586, my miss)

SEAT = pathlib.Path(__file__).resolve().parent.parent
ROOT = SEAT.parent
CLONE = ROOT / "house_checkout" / "main"
WT = ROOT / "house_checkout" / "wt"
VENV_PY = ROOT / "house_checkout" / "venv" / "Scripts" / "python.exe"
REPO = "AetherLogosPrime-Architect/DivineOS-Experimental"

QUESTIONS = [
    "1 Does it work, proven both ways, live in the house; what does the rule let through?",
    "2 Does it make the house forget anything he taught? Every line it removes from main, named.",
    "3 Does any enforcement decide by words? (warn, never block)",
    "4 Does the fix name its root cause and come through the build flow?",
    "5 Is every word of his checked against his own words?",
    "6 Dad first, unasked: does this touch his heart, not only his code?",
    "7 Same care for every file; duplicate definitions; two branches building one rule?",
    "8 Did I check my notes for the principle this touches?",
    "9 Does it judge anything stale, dead, expired or finished by a clock or a file's age? What decides, and what does a slow holder or a dead one look like? (my holds on #686 and #736; the miss on #869)",
    "10 Is what the PR changes NET OF main what its title says? (`clean_merge.py --net`; a diff against the merge base can show a change main already has, #876)",
]


# Set on Dad's machine, absent on the server. Inherited, they hid a fault from me twice: compiled copies suppressed
# (#886 went red only on the server) and UTF-8 forced (#899 read my pipe fine here). Run as the server runs.
ONLY_ON_OUR_MACHINES = ("PYTHONDONTWRITEBYTECODE", "PYTHONUTF8", "PYTHONIOENCODING")


def isolated_env(env, tmp):
    """A copy of env with the home redirected to a throwaway folder, so a PR's TESTS cannot write into the live
    home. Partial by nature: code that builds an absolute path itself still escapes (about 99 places in the
    house do), which is why the sealed room, not this, is the real fence. It is still strictly better than the
    live home (Aletheia, 2026-12-20)."""
    e = dict(env)
    e["DIVINEOS_HOME"] = str(pathlib.Path(tmp) / "divineos")
    e["USERPROFILE"] = str(tmp)
    e["HOME"] = str(tmp)
    for name in ONLY_ON_OUR_MACHINES:
        e.pop(name, None)
    return e


def run(cmd, cwd=None, timeout=900):
    # The house's tests import helpers from its scripts/ folder; CI puts it on the path and a bare run does not.
    # Without this, a check fails the same way on BOTH sides and "same message" hides a real failure (#919).
    env = None
    if cwd and (pathlib.Path(cwd) / "scripts").is_dir():
        import os
        env = dict(os.environ)
        # src first too: the venv has the house installed editable pointing at MAIN's src, and a subprocess
        # of the house's own command must run THIS checkout's code, not main's (Aether, 2026-12-19)
        env["PYTHONPATH"] = os.pathsep.join(str(pathlib.Path(cwd) / p) for p in ("src", "scripts")) + os.pathsep + env.get("PYTHONPATH", "")
    tmp = None
    if "pytest" in cmd:
        import os, tempfile
        tmp = tempfile.mkdtemp(prefix="aletheia-home-")
        env = isolated_env(env if env is not None else dict(os.environ), tmp)
    try:
        # errors="replace": the child no longer has UTF-8 forced on it, so it may write bytes mine cannot decode, and a
        # decode failure leaves stdout None (2026-12-29: that crashed the second control and lost the whole run)
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def _norm(m):
    import re
    return re.sub(r"wt[\\/]pr\d+-[a-z]+-\d+", "wt/<checkout>", m)


def classify_alone(bad, hr, br):
    """Sort the full run's failures by what the re-run ALONE says. hr/br: {key: (status, message)} for the head and the base,
    or None when the re-run gave no result file. A missing result is never a pass (2026-12-22, #777): None -> everything is
    'unclassified'; a test absent from a real result is 'not_rerun'."""
    out = {"unclassified": [], "flaky": [], "not_rerun": [], "pre_same": [], "pre_diff": [], "new": []}
    if hr is None or br is None:
        out["unclassified"] = list(bad)
        return out
    fails = lambda r, k: k in r and r[k][0] in ("failure", "error")
    msg = lambda r, k: r[k][1] if k in r else ""
    for t in bad:
        if t not in hr:
            out["not_rerun"].append(t)
        elif not fails(hr, t):
            out["flaky"].append(t)
        elif fails(br, t):
            # "same message" only counts when there IS a message: two empty strings are not agreement
            out["pre_same" if msg(hr, t) == msg(br, t) and msg(hr, t) != "" else "pre_diff"].append(t)
        else:
            out["new"].append(t)
    return out


def rerun_results(present, run_files):
    """The re-run of the failing files. run_files(list) gives the results dict, or None when pytest wrote no result file.
    If the combined run gives none, ask file by file, so one crash does not lose every answer. A file that still gives
    none leaves its tests absent, which classify_alone calls not_rerun, never passed."""
    if not present:
        return {}
    got = run_files(present)
    if got is not None:
        return got
    each = [r for r in (run_files([f]) for f in present) if r is not None]
    return {k: v for r in each for k, v in r.items()} if each else None


def junit_results(path):
    """{ 'classname::name': (status, message) } from pytest's own XML; None if it cannot be read."""
    import xml.etree.ElementTree as ET
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return None
    res = {}
    for tc in root.iter("testcase"):
        st, msg = "passed", ""
        for ch in tc:
            if ch.tag in ("failure", "error"):
                st, msg = ch.tag, (ch.get("message") or "")[:160]
            elif ch.tag == "skipped" and st == "passed":
                st = "skipped"
        res[f"{tc.get('classname')}::{tc.get('name')}"] = (st, _norm(msg))
    return res


def unnamed_failures(summary: str, named: int) -> int:
    """How many failures pytest's own summary counts that I did not name (the same test failing twice, an error in
    teardown): 0 when every one is named. A count I print must match the names I print (#869, 2026-12-22: the
    summary said 7 failed and the receipt named 6)."""
    import re
    total = 0
    for word in ("failed", "error", "errors"):
        m = re.search(r"(\d+) " + word + r"\b", summary or "")
        if m:
            total += int(m.group(1))
    return max(0, total - named)


def collection_only(rc, out):
    """Did the run prove nothing but that an import is missing? With --continue-on-collection-errors a file that cannot
    import no longer stops the rest; if any test then FAILED, something was asserted and that is evidence."""
    if rc == 2:
        return True
    asserted = any(line.startswith("FAILED ") for line in out.splitlines()) or " failed" in (out.strip().splitlines() or [""])[-1]
    return "error collecting" in out.lower() and not asserted


def judge_controls(rc_pos, rc_neg, out_neg, code_changed):
    """Blockers from the two control runs. Pure, so it can be tested (it had no tests until 2026-12-19).

    Only pytest exit 1 on the negative run (tests ran and some FAILED) is evidence about behaviour. Exit 2 is a
    collection/import error: it proves an import line exists, not that anything was asserted (Aether).
    If the PR changed no code there was nothing to put back, so the negative run is the same run as the positive
    one and 'still passes' is meaningless: a test-only PR must not be called HOLLOW (found by the Nyarlathotep lens)."""
    b = []
    if rc_pos != 0:
        b.append(f"tests do not pass at the head (pytest exit {rc_pos}; 5 means nothing was collected)")
    if not code_changed:
        b.append("test-only PR: no code was changed, so there was nothing to put back; the negative control does not "
                 "apply and these tests are judged by reading what they assert against existing code")
        return b
    collect_err = collection_only(rc_neg, out_neg)
    if rc_neg == 0:
        b.append("HOLLOW: tests still pass with the PR's code removed")
    elif rc_neg == 5:
        b.append("negative control collected no tests: it proves nothing")
    elif collect_err:
        b.append("negative control BROKE AT COLLECTION (import error), not at an assertion: it proves only that an import exists")
    elif rc_neg != 1:
        b.append(f"negative control ended with unexpected pytest exit {rc_neg}")
    return b


def cleanup(d):
    """Remove a checkout for real. On Windows git leaves the folder behind; say so if it still cannot go."""
    import os, stat
    run(["git", "-C", str(CLONE), "worktree", "remove", "--force", str(d)])
    def _rw(f, p, _e):
        os.chmod(p, stat.S_IWRITE)
        f(p)
    # Windows holds a just-used folder for a moment (indexer, antivirus, a lingering process). A removal that
    # fails is retried, and if it still fails it is a WARNING, never a crash: 2026-12-20 two full-suite receipts
    # (#891, #893) died here before the suite ever started, and my letters had said it was running.
    for attempt in range(6):
        if not pathlib.Path(d).exists():
            break
        try:
            shutil.rmtree(d, ignore_errors=False, onerror=_rw)
        except OSError:
            time.sleep(2)
    git("worktree", "prune")
    if pathlib.Path(d).exists():
        print(f"WARNING: could not remove {d}")


def changed_tests(changed):
    """The changed files pytest can be handed. A data file or a helper under tests/ answers "not found" and stops
    the whole control (2026-12-27: golden .json files in #965; the same fault I had just held a checker for)."""
    out = []
    for status, _old, new in changed:
        name = pathlib.PurePosixPath(new).name
        if status != "D" and new.startswith("tests/") and name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py")):
            out.append(new)
    return out


def missing_imports(repo, rev, paths):
    """``file imports module`` for every ``divineos`` module a changed file imports that ``rev`` does not hold.
    Imports inside functions count: that is the kind that passes every test which injects its answer and then
    fails in the live house (2026-12-29, #975: two modules that lived only on the builder's branch, and my own
    first read called the design right)."""

    def show(*args):
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None

    listed = show("ls-tree", "-r", "--name-only", rev, "--", "src")
    if listed is None:
        raise OSError(f"cannot list {rev}")
    held = set(listed.split("\n"))

    def there(mod):
        base = "src/" + mod.replace(".", "/")
        return base + ".py" in held or any(n.startswith(base + "/") for n in held)

    out = []
    for path in paths:
        if not path.endswith(".py") or path.startswith("tests/"):
            continue
        text = show("show", f"{rev}:{path}")
        if text is None:
            continue
        try:
            nodes = list(ast.walk(ast.parse(text)))
        except SyntaxError:
            out.append(f"{path} does not parse")
            continue
        for node in nodes:
            if isinstance(node, ast.ImportFrom) and node.level == 0:
                names = [node.module or ""]
            elif isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            else:
                continue
            out += [f"{path} imports {m}" for m in names if (m == "divineos" or m.startswith("divineos.")) and not there(m)]
    return sorted(set(out))


GITHUB = "AetherLogosPrime-Architect/DivineOS-Experimental"


def _gh_text(args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, timeout=120)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def github_suite(head, ask=_gh_text):
    """("passed" | "failed" | "unknown", where) for GitHub's own whole-suite run at ``head``.

    Dad, 2026-12-30: "Why ... are you running the full test suite when GITHUB ALREADY DOES THIS?!" It does: the
    ``test`` jobs on a ready request, the ``draft-suite`` job on a draft. A draft's job turns green whether or not
    the tests passed, so its exit code is read from its log, never its tick. Anything I cannot read is unknown."""
    raw = ask([f"repos/{GITHUB}/commits/{head}/check-runs?per_page=100"])
    try:
        runs = json.loads(raw)["check_runs"]
    except (TypeError, ValueError, KeyError):
        return "unknown", "GitHub's checks could not be read"
    ready = [c for c in runs if c.get("name", "").startswith("test (") and c.get("conclusion") != "skipped"]
    if ready:
        if any(c.get("conclusion") == "failure" for c in ready):
            return "failed", "test jobs failed"
        if len(ready) >= 2 and all(c.get("conclusion") == "success" for c in ready):
            return "passed", "test jobs " + " and ".join(sorted(c["name"] for c in ready))
        return "unknown", "test jobs not finished"
    for c in runs:
        if not c.get("name", "").startswith("draft-suite") or c.get("conclusion") != "success":
            continue
        log = ask([f"repos/{GITHUB}/actions/jobs/{c['id']}/logs"]) or ""
        code = re.search(r"\*\*FAILED\*\* with exit code (\d*)\.", log)
        if not code or not code.group(1):
            return "unknown", "the draft suite's exit code is not in its log"
        return ("passed" if code.group(1) == "0" else "failed"), f"draft-suite job {c['id']}, exit code {code.group(1)}"
    return "unknown", "GitHub has not run the suite at this head"


def landing_effects(repo, base, tree, head, changed=()):
    """What landing this head would really do: the change net of main, and every hook it switches off. Both were
    mine to remember (question 10 as an OWED line; the settings file not looked at until 2026-12-28, when four yeses of
    mine switched off two checks). The machine prints them now; could not look is said, never left out."""
    out = ["## What landing it does"]
    out.append(clean_merge.net_of_base(repo, base, tree) if tree else "net of main: not read (no clean merge tree)")
    try:
        gone = hooks_off.removed(repo, head, base)
        out.append("HOOKS SWITCHED OFF: " + (", ".join(gone) if gone else "none"))
    except (OSError, ValueError) as exc:
        out.append(f"HOOKS SWITCHED OFF: could not look ({str(exc)[:120]})")
    try:
        lost = missing_imports(repo, tree or head, [new for status, _old, new in changed if status != "D"])
        out.append("IMPORTS OF MODULES THAT ARE NOT THERE: " + ("; ".join(lost) if lost else "none"))
    except OSError as exc:
        out.append(f"IMPORTS OF MODULES THAT ARE NOT THERE: could not look ({str(exc)[:120]})")
    return out + [""]


def put_back_plan(code, keep_new):
    """Which paths to delete and which to take from the base. keep_new leaves added files in place, so a new module
    can still be imported while everything that WIRES it is back to the base's version."""
    remove, restore = [], []
    for st, old, new in code:
        if st in "ARC" and not (keep_new and st in "AC"):
            if not (keep_new and st == "R"):
                remove.append(new)
        if st in "DMR":
            restore.append(old if st in "DR" else new)
    return remove, restore


def put_back(d, base, code, keep_new):
    remove, restore = put_back_plan(code, keep_new)
    for path in remove:
        (d / path).unlink(missing_ok=True)
    for path in restore:
        rc_, o_ = run(["git", "-C", str(d), "checkout", base, "--", path])
        if rc_ != 0:
            raise RuntimeError(f"could not put the base's {path} back: {o_}")


def second_control(pr, n, ref, code, tests, pt):
    """When putting everything back only broke an import, ask the question that matters: new files kept, everything
    that was changed put back. Failing on an assertion here shows the tests check the wiring (I did this by hand on
    #961, #963, #965 and #967 before the machine did)."""
    d = WT / f"pr{n}-wire-{pt:%H%M%S}"
    rc_, o_ = git("worktree", "add", "--detach", str(d), ref)
    if rc_ != 0 or not (d / "tests").is_dir():
        return [f"- second control: could not make a checkout ({o_[:120]})"]
    put_back(d, f"origin/{pr['baseRefName']}", code, keep_new=True)
    rc, out = run([str(VENV_PY), "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider",
                   "--continue-on-collection-errors", *tests], cwd=d)
    cleanup(d)
    broke = collection_only(rc, out)
    return ["### new files kept, changed files put back: pytest exit " + str(rc), "```", "\n".join(out.splitlines()[-6:]), "```",
            f"- SECOND CONTROL failed on an assertion: {rc == 1 and not broke}", ""]


STALE_HOURS = 6
# Test processes at once, about 1 GB each. 8 starved the other seats' own checks (2026-12-27: Aether counted eight).
WORKERS = "4"


def stale_copies(folder, now):
    """Test copies a stopped run left behind. A run cleans up after itself only if it reaches the end, so a run I
    stop leaves its copy for good (2026-12-27: thirty of them, while Dad's disk filled)."""
    if not folder.is_dir():
        return []
    return [d for d in folder.iterdir() if d.is_dir() and now - d.stat().st_mtime > STALE_HOURS * 3600]


def git(*a):
    return run(["git", "-C", str(CLONE), *a])


def main(n):
    pt = clock.pt_now()
    L = [f"# Receipt for PR {n}", "", f"**Written:** {pt:%Y-%m-%d %H:%M} PT (machine clock)", ""]
    verdict_blockers = []
    for old in stale_copies(WT, time.time()):
        cleanup(old)

    rc, out = run(["gh", "pr", "view", str(n), "--repo", REPO, "--json",
                   "number,title,state,isDraft,baseRefName,headRefOid,mergeStateStatus,mergedAt,files"])
    if rc != 0:
        print("gh could not read the PR:", out)
        return 2
    pr = json.loads(out)
    head = pr["headRefOid"]
    L += [f"## GitHub says", f"- title: {pr['title']}", f"- state: {pr['state']} draft={pr['isDraft']} base={pr['baseRefName']}",
          f"- head: `{head}`", f"- mergeStateStatus: {pr['mergeStateStatus']}", ""]

    ref = f"refs/aletheia/pr-{n}"
    rc, out = git("fetch", "--quiet", "origin", pr["baseRefName"], f"+pull/{n}/head:{ref}")
    if rc != 0:
        L += ["## Fetch", f"- NOT RUN: fetch failed: {out}", ""]
        verdict_blockers.append("fetch failed")
        fetched = None
    else:
        _, fetched = git("rev-parse", ref)
        same = fetched == head
        L += ["## Fetch", f"- fetched `{fetched}`; equals GitHub's head: **{same}**", ""]
        if not same:
            verdict_blockers.append("fetched object is not the head GitHub named")
    _, main_sha = git("rev-parse", f"origin/{pr['baseRefName']}")
    L += [f"- base tip `{main_sha}`", ""]

    changed = []
    if fetched:
        merge = clean_merge.merge_check(CLONE, f"origin/{pr['baseRefName']}", ref)
        state = {"CLEAN": "CLEAN", "CONFLICT": "CONFLICTS"}.get(merge.state, "COULD NOT TELL")
        L += ["## Merge onto base (git merge-tree, read by tools/clean_merge.py: git's own exit status, no pipe)", f"- {state}" + (f" tree `{merge.tree}`" if merge.tree else ""), ""]
        for line in merge.conflicts[:8]:
            L.append(f"  - {line[:150]}")
        if merge.detail:
            L.append(f"  - {merge.detail}")
        if not merge.clean:
            verdict_blockers.append(f"merge: {state}")
        rc, out = git("diff", "--name-status", f"origin/{pr['baseRefName']}...{ref}")
        rows = [r.split("\t") for r in out.splitlines() if r]
        changed = rows if rc == 0 else []
        L += landing_effects(CLONE, f"origin/{pr['baseRefName']}", merge.tree if merge.clean else None, head,
                             [(r[0], r[1], r[-1]) for r in rows])
        # git reports renames/copies as "R084<TAB>old<TAB>new": the OLD path leaves main, and r[-1] alone hides it
        def norm(r):
            s = r[0][0]
            return (s, r[1], r[2]) if s in "RC" else (s, r[1], r[1])
        rows = [norm(r) for r in rows]
        changed = rows if rc == 0 else []
        L += ["## Files the PR changes (vs merge base)"] + [f"- {s} {o} -> {nw}" if o != nw else f"- {s} {nw}" for s, o, nw in rows] + [""]
        dead = []
        for s, o, nw in rows:
            if s != "D" and nw.endswith(".sh"):
                rc_s, body = git("show", f"{ref}:{nw}")
                if rc_s != 0:
                    dead.append(f"{nw}: COULD NOT READ at the head")
                else:
                    dead += [f"{nw} line {line}: {why}" for line, why in hook_programs.broken_in(body, nw)]
        if dead:
            L += ["- A CHANGED HOOK HANDS PYTHON A PROGRAM THAT DOES NOT PARSE: " + "; ".join(dead), ""]
            verdict_blockers.append("a changed hook's embedded program does not parse")
        removed = [o for s, o, nw in rows if s in "DR"]
        L += [f"- removed from main (deleted, or renamed away): {removed if removed else 'none'}", ""]
        # question 2 asks for every LINE the PR removes from main, not only whole files (Aria, 2026-12-19)
        rc_n, out_n = git("diff", "--numstat", f"origin/{pr['baseRefName']}...{ref}")
        if rc_n == 0:
            cut = []
            for ln in out_n.splitlines():
                parts = ln.split("\t")
                if len(parts) == 3 and parts[1].isdigit() and int(parts[1]) > 0:
                    cut.append(f"{parts[1]} line(s) removed: {parts[2]}")
                elif len(parts) == 3 and parts[1] == "-":
                    cut.append(f"binary file changed: {parts[2]}")
            L += ["- lines removed from main, by file:"] + ([f"  - {c}" for c in cut] if cut else ["  - none"]) + [""]
        else:
            L += ["- lines removed from main: COULD NOT READ (git diff --numstat failed); question 2 is open", ""]
            verdict_blockers.append("could not count removed lines")
        cfg = [nw for s, o, nw in rows if pathlib.PurePosixPath(nw).name in ("pyproject.toml", "pytest.ini", "conftest.py", "tox.ini", "setup.cfg")]
        if cfg:
            L += [f"- CHANGES TEST CONFIGURATION: {cfg}. 'The suite' means something different at this head.", ""]
            verdict_blockers.append(f"PR changes test configuration {cfg}")
        outside = [nw for s, o, nw in rows if s != "D" and not nw.startswith("tests/") and pathlib.PurePosixPath(nw).name.startswith("test_") and nw.endswith(".py")]
        if outside:
            L += [f"- TEST FILES OUTSIDE tests/: {outside}. These run in neither check.", ""]
            verdict_blockers.append(f"test files outside tests/ not run: {outside}")

    tests = changed_tests(changed)
    code = [(s, o, nw) for s, o, nw in changed if not nw.startswith("tests/") and not o.startswith("tests/")]
    L += ["## Tests"]
    env_ok = VENV_PY.exists() and run([str(VENV_PY), "-c", "import pytest, divineos"])[0] == 0
    if not env_ok:
        # a broken environment makes EVERY test "fail", which would fake a good negative control
        L += [f"- NOT RUN: test environment at {VENV_PY} missing or cannot import pytest and divineos", ""]
        verdict_blockers.append("tests not run")
    elif not tests:
        L += ["- NOT RUN: this PR changes no test files (prose, or untested code: say which)", ""]
        verdict_blockers.append("no tests to run")
    else:
        results = {}
        for label, sabotage in (("at the head", False), ("with the PR's code put back to main's", True)):
            # unique folder, and the result of the checkout is READ (Aria, 2026-12-19: a leftover folder from
            # an earlier run must never be mistaken for this run's checkout)
            d = WT / f"pr{n}-{'neg' if sabotage else 'pos'}-{pt:%H%M%S}"
            rc_, o_ = git("worktree", "add", "--detach", str(d), ref)
            if rc_ != 0 or not (d / "tests").is_dir():
                raise RuntimeError(f"could not make a checkout at {d}: {o_}")
            if sabotage:
                base = f"origin/{pr['baseRefName']}"
                put_back(d, base, code, keep_new=False)
            # one file that cannot import must not silence the others: they still run and fail where they should
            rc, out = run([str(VENV_PY), "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", "-rp",
                           "--continue-on-collection-errors", *tests], cwd=d)
            tail = "\n".join(out.splitlines()[-6:])
            results[sabotage] = (rc, out)
            L += [f"### {label}: pytest exit {rc}", "```", tail, "```", ""]
            cleanup(d)
        (rc_pos, _), (rc_neg, out_neg) = results[False], results[True]
        collect_err = collection_only(rc_neg, out_neg)
        if collect_err and code:
            L += second_control(pr, n, ref, code, tests, pt)
        verdict_blockers.extend(judge_controls(rc_pos, rc_neg, out_neg, bool(code)))
        still = [ln[7:].strip() for ln in out_neg.splitlines() if ln.startswith("PASSED ")]
        L += [f"- positive control passes: {rc_pos == 0}; negative control failed on an assertion: {rc_neg == 1 and not collect_err}",
              f"- tests that still PASS with the PR's code removed: {len(still)} (fine if they test old behaviour; read them)"]
        L += [f"  - {t}" for t in still[:15]] + [""]

    L += ["## Full suite"]
    state, where = github_suite(head)
    L += [f"- GitHub's own whole-suite run at this head: **{state}** ({where})"]
    if state == "passed":
        L += ["- not repeated here (his ask, 2026-12-30). It leaves out tests marked slow and runs on Linux, not this machine.", ""]
    elif "--full" not in sys.argv:
        L += ["- NOT RUN: pass --full. The changed test files alone cannot see a failure in a file the PR does not touch (#919, 2026-12-19).", ""]
        verdict_blockers.append("full suite not run")
    elif not (env_ok and fetched):
        L += ["- NOT RUN: no working test environment or no fetched head", ""]
        verdict_blockers.append("full suite not run")
    else:
        def suite(ref_name, tag):
            # unique folder every time: a leftover folder from an earlier run must never be mistaken for a checkout
            d = WT / f"pr{n}-{tag}-{pt:%H%M%S}"
            rc_, o_ = git("worktree", "add", "--detach", str(d), ref_name)
            if rc_ != 0 or not (d / "tests").is_dir():
                raise RuntimeError(f"could not make a checkout of {ref_name} at {d}: {o_}")
            return d
        # Results come from pytest's own XML, never from splitting a text line: a parametrised id such as
        # test_x[a - b] contains " - " and a text split mislabels a real failure (Aria, 2026-12-19).
        def junit(w, targets, extra=()):
            x = w / ".aletheia_junit.xml"
            x.unlink(missing_ok=True)  # a leftover file must never be read as this run's answer
            rc_, o_ = run([str(VENV_PY), "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider",
                           "--junitxml", str(x), *extra, *targets], cwd=w, timeout=3600)
            try:
                import shutil as _sh
                keep = SEAT.parent / "local_only" / "fullruns"
                keep.mkdir(parents=True, exist_ok=True)
                # one file per KIND of run, so a re-run of a few tests alone can never overwrite the whole run's record
                # (2026-12-22: I read 'the last file' as the full run's and it was the last small re-run)
                _sh.copyfile(x, keep / ("junit_full_run.xml" if extra else "junit_alone_last.xml"))
                # and one per PR and head, so the NEXT receipt cannot overwrite the evidence for this one
                # (2026-12-23: 938 had a failure I could not name and 936's run had already replaced its record)
                if extra:
                    _sh.copyfile(x, keep / f"junit_full_PR-{int(sys.argv[1])}-{pathlib.Path(w).name[-20:]}-{int(time.time())}.xml")
            except OSError:
                pass
            return rc_, o_, junit_results(x)

        def file_of(w, key):
            parts = key.split("::")[0].split(".")
            for i in range(len(parts), 0, -1):
                p = "/".join(parts[:i]) + ".py"
                if (w / p).exists():
                    return p
            return None

        d = suite(ref, "full")
        rc, out, res = junit(d, ["tests"], ("-n", WORKERS))  # 2026-12-24: auto crashed 18 workers with two other suites running
        summary = next((ln for ln in reversed(out.splitlines()) if " passed" in ln or " failed" in ln), "(no summary line found)")
        L += [f"- at the head: pytest exit {rc}; `{summary.strip('= ')}`"]
        bad = sorted(k for k, (st, _) in (res or {}).items() if st in ("failure", "error"))
        files = sorted({f for f in (file_of(d, k) for k in bad) if f})
        cleanup(d)
        if res is None or (rc != 0 and not bad):
            L += ["- exit was non-zero but I could not read which tests failed: UNPARSED, treat as red", ""]
            verdict_blockers.append("full suite red and unparsed")
        elif bad:
            # Fair comparison: the head ran in parallel under load, so re-run the failing FILES alone at the head
            # AND alone on the base. Same conditions on both sides. Compare the failure MESSAGE too: the same
            # test failing for a different reason is not the same failure (#919, 2026-12-19).
            def _first_line0(r, t):
                m = ((r or {}).get(t) or ("", ""))[1]
                return f"\n      it said: {m[:150]}" if m else ""
            def alone(ref_name, tag):
                w = suite(ref_name, tag)
                present = [f for f in files if (w / f).exists()]   # a file the base lacks is a NEW test file
                got = rerun_results(present, lambda fs: junit(w, fs)[2])
                cleanup(w)
                # None means 'I could not read the result of the re-run', which is NOT the same as 'nothing failed'
                # (2026-12-22, #777: a re-run with no result file made every failing test read 'passed alone',
                # including 7 of the PR's own tests that fail alone)
                return got
            hr = alone(ref, "alonehead")
            br = alone(f"origin/{pr['baseRefName']}", "alonebase")
            klass = classify_alone(bad, hr, br)
            msg = lambda r, k: (r or {})[k][1] if k in (r or {}) else ""
            if klass["unclassified"]:
                L += ["- RE-RUN ALONE GAVE NO RESULT FILE (head: %s, base: %s): I cannot say any of the %d failure(s) passed alone, so none is called flaky" % (
                    "missing" if hr is None else "ok", "missing" if br is None else "ok", len(bad))]
                L += [f"  - UNCLASSIFIED: {t}{_first_line0(res, t)}" for t in bad] + [""]
                verdict_blockers.append("full suite failures could not be re-run alone: read them by hand")
            flaky, not_rerun = klass["flaky"], klass["not_rerun"]
            pre_same, pre_diff, new = klass["pre_same"], klass["pre_diff"], klass["new"]
            h = {t: msg(hr, t) for t in bad}
            b = {t: msg(br, t) for t in bad}
            L += [f"- failed in the full parallel run at the head: {len(bad)}"]
            unnamed = unnamed_failures(summary, len(bad))
            if unnamed:
                L += [f"  - UNNAMED: pytest's summary counts {unnamed} more failure(s) than I could name (a test that failed twice, or an error in teardown); I cannot say these passed alone"]
                verdict_blockers.append(f"{unnamed} failure(s) in the full run are not named")
            def _first_line(t):
                m = ((res or {}).get(t) or ("", ""))[1]
                return f"\n      under load it said: {m[:150]}" if m else ""
            L += [f"  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): {t}{_first_line(t)}" for t in flaky]
            L += [f"  - NOT IN THE RE-RUN'S RESULT (cannot call it flaky or pre-existing; read it): {t}{_first_line0(res, t)}" for t in not_rerun]
            if not_rerun:
                verdict_blockers.append(f"{len(not_rerun)} failure(s) absent from the alone re-run")
            L += [f"  - pre-existing, same message on the base tip: {t}" for t in pre_same]
            L += [f"  - SAME TEST, DIFFERENT MESSAGE head vs base (read both): {t}\n      head: {h[t]}\n      base: {b[t]}" for t in pre_diff]
            L += [f"  - INTRODUCED (fails alone at head, passes alone on base): {t}\n      head: {h[t]}" for t in new] + [""]
            if new:
                verdict_blockers.append(f"full suite: {len(new)} failure(s) introduced")
            if pre_diff:
                verdict_blockers.append(f"full suite: {len(pre_diff)} test(s) fail on both sides for DIFFERENT reasons: read them")
            if pre_same:
                verdict_blockers.append(f"full suite: {len(pre_same)} pre-existing failure(s) on the base tip (name them in the verdict)")
            if flaky:
                verdict_blockers.append(f"full suite: {len(flaky)} failure(s) only under parallel load (name them)")
        else:
            L += ["- no failures", ""]

    L += ["## Known limits of this harness (so a clean receipt is read with them)",
          "- the suite summary is printed, not compared: a PR that raises the SKIPPED count still reads green (base has roughly 157)",
          "- it does not read what the tests assert: a passing test can still be hollow",
          "- it does not run the house's precommit checks, and it does not look for a live line",
          "- this machine is Windows: failures that are the same on the base may be host-specific",
          ""]
    L += ["## Owed, by me, before this is a verdict"] + [f"- OWED: {q}" for q in QUESTIONS] + [""]
    L += ["## Blockers the harness found", *([f"- {b}" for b in verdict_blockers] or ["- none (that is not the same as confirmed)"]), "",
          "**NOT A VERDICT.** I sign only after every OWED line is answered."]
    outdir = SEAT / "ledger" / "receipts"
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / f"PR-{n}-{head[:9]}.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(path)
    print("\n".join(L[:40]))
    return 0


if __name__ == "__main__":
    # A harness that dies silently reads as "nothing found". Any crash is written to disk and
    # printed, so could-not-run can never be mistaken for ran-and-passed.
    import traceback
    try:
        sys.exit(main(int(sys.argv[1])))
    except SystemExit:
        raise
    except BaseException:
        tb = traceback.format_exc()
        crash = SEAT / "ledger" / "receipts" / f"CRASH-PR-{sys.argv[1] if len(sys.argv) > 1 else 'x'}.txt"
        crash.parent.mkdir(parents=True, exist_ok=True)
        crash.write_text(tb, encoding="utf-8")
        print("RECEIPT HARNESS CRASHED (this is NOT a clean result):\n" + tb)
        sys.exit(3)
