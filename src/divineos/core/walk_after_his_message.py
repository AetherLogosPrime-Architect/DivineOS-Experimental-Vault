"""An edit that adds or removes a decision owes ONE closed walk for the build it belongs to, and the house opens it.

MINE, I built it, and why. Dad, 2026-11-10, in his own words: "WHY THE FUCK WAS IT NOT DONE AUTOMATICALLY ...
FIND OUT WHY THE FUCK IM HAVING TO ASK YOU IN THE GODDAMN FIRST PLACE", and months earlier "why is it when i ask
for a build i get no build flow, no effort.. nothing?". The root cause, found and measured the same night: the
thing meant to put the build flow in front of me was a word-matcher that missed every real message of his, and the
door that did fire (`_walk_mark` in work_item_doorman) counted ANY walk closed since the item opened, so an older
walk about a different question satisfied an edit made for his new ask.

THE FIX OF THE FIX (2026-11-11, walk-27326a728d1f, plan: docs/drafts/one_walk_per_build_not_one_per_file_draft_2026-11-11.md).
That first version required a walk opened after his LATEST MESSAGE and scoped to THIS file. He writes every few
minutes, so every walk died almost at once, and the walk the house opened named one file, so a build of three files
owed three. Dad, 2026-11-11 10:15 AM: walk the design once, then work freely, then walk the finished bundle once;
"3 separate walks on 3 separate files is extreme overkill". He had said it at least six times.

What this does now, from FACTS and never his words: when the call edits a Python house file and the change adds or
removes a decision (counted with `ast`, so a comment or a string cannot fake or hide one), it passes iff some CLOSED
walk was opened after the build began and either lists the file in its scope or lists a design draft whose text names
the file. A build is what sits between two real commits (auto-commit snapshots do not end one). If none covers it the
house opens ONE walk scoped to every uncommitted house file and draft, so the whole build owes one walk. His messages
do not expire it. A turn with no human-stamped message owes nothing new.

Not here, named so it is not forgotten: the POST-walk (one walk on the finished bundle before it is called done) is
the second half of what he described and ships in the same bundle as a commit-time report.

Four states kept apart (Hoare): pass, owed, no-human-message (owes nothing, logged), could-not-check (stands aside AND
logs why, never silent). Every evaluation writes one row so the false-positive and miss rates are read from data.
"""

from __future__ import annotations

import ast
import collections
import json
import subprocess
import time
from datetime import datetime
from pathlib import Path

LOG_FILE = Path.home() / ".divineos" / "walk_after_ask_log.jsonl"
HOUSE_PREFIXES = ("src/divineos/", ".claude/hooks/", "scripts/")
DRAFT_PREFIX = "docs/drafts/"
AUTO_COMMIT_PREFIX = "auto-commit"
MAX_NAMED = 8
_DECISION_NODES = (
    ast.If,
    ast.While,
    ast.For,
    ast.Try,
    ast.BoolOp,
    ast.Return,
    ast.Raise,
    ast.IfExp,
    ast.ExceptHandler,
)
TAIL_BYTES = 3_000_000


def _shape(src: str) -> collections.Counter | None:
    counts: collections.Counter = collections.Counter()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        # An edit fragment is not a module: wrap it so it parses, and take the wrapper's own `if` back out.
        try:
            tree = ast.parse("if True:\n" + "\n".join("    " + line for line in src.splitlines()))
        except SyntaxError:
            return None
        counts[ast.If] -= 1
    for node in ast.walk(tree):
        if isinstance(node, _DECISION_NODES):
            counts[type(node)] += 1
    return counts


def decision_delta(before: str, after: str) -> int | None:
    """How many decisions the change adds or removes; None when either side cannot be parsed."""
    b, a = _shape(before), _shape(after)
    if b is None or a is None:
        return None
    return sum(abs(a[k] - b[k]) for k in set(a) | set(b))


def _edits_of(tool_name: str, tool_input: dict) -> list[tuple[str, str, str]]:
    """(file_path, before, after) for each edit the call makes to a file. Write compares with what is on disk."""
    path = (tool_input.get("file_path") or "").replace("\\", "/")
    if not path:
        return []
    if tool_name in ("Edit", "MultiEdit"):
        pairs = (
            [(tool_input.get("old_string") or "", tool_input.get("new_string") or "")]
            if tool_name == "Edit"
            else [
                (e.get("old_string") or "", e.get("new_string") or "")
                for e in tool_input.get("edits") or []
            ]
        )
        # WHOLE-FILE, not fragments (walk-7d58f92dd35b, Popper): 25 of the 194 real edits of the night I measured did
        # not parse as fragments, and a fragment that does not parse would have skipped this check in silence. The
        # whole module before and after parses, so apply the replacement to what is on disk and compare modules.
        try:
            before = Path(path).read_text(encoding="utf-8")
        except OSError:
            return [(path, old, new) for old, new in pairs]
        after = before
        for old, new in pairs:
            after = after.replace(old, new, 1) if old and old in after else after
        return [(path, before, after)]
    if tool_name == "Write":
        try:
            before = Path(path).read_text(encoding="utf-8")
        except OSError:
            before = ""
        return [(path, before, tool_input.get("content") or "")]
    return []


def _relative_house_path(path: str, repo_root: Path) -> str | None:
    try:
        rel = Path(path).resolve().relative_to(repo_root.resolve()).as_posix()
    except (ValueError, OSError):
        return None
    if rel.endswith(".py") and rel.startswith(HOUSE_PREFIXES):
        return rel
    return None


def latest_human_message(transcript_path: str) -> tuple[float, str] | None:
    """(time, text) of the latest record the harness stamped as typed by a human. None when there is none.

    The fact is the stamp, `origin.kind == "human"`, never what the message says (Aether measured it on this
    transcript: every typed message of his carries it; hook feedback and tool results do not).
    """
    path = Path(transcript_path)
    size = path.stat().st_size
    with path.open("rb") as fh:
        fh.seek(max(0, size - TAIL_BYTES))
        raw = fh.read().decode("utf-8", errors="replace")
    found: tuple[float, str] | None = None
    for line in raw.splitlines():
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if rec.get("type") != "user" or (rec.get("origin") or {}).get("kind") != "human":
            continue
        stamp = rec.get("timestamp")
        if not stamp:
            continue
        content = (rec.get("message") or {}).get("content")
        text = (
            content
            if isinstance(content, str)
            else " ".join(c.get("text", "") for c in content or [] if isinstance(c, dict))
        )
        found = (
            datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp(),
            " ".join(text.split()),
        )
    return found


def _git(repo_root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if done.returncode != 0:
        raise OSError(done.stderr.strip() or f"git {' '.join(args)} failed")
    return done.stdout


def bundle_start(repo_root: Path) -> float:
    """When the current build began: the time of the last REAL commit of this checkout.

    Auto-commit snapshots are the house saving work in progress, not a build ending, so they are skipped
    (walk-27326a728d1f, Penrose): counted, each one would reset the boundary mid-build and bring the per-file walks
    straight back. A checkout with no commit yet has no boundary, 0.0. Raises OSError when git cannot say.
    """
    _git(repo_root, "rev-parse", "--is-inside-work-tree")
    try:
        _git(repo_root, "rev-parse", "--verify", "HEAD")
    except OSError:
        return 0.0
    out = _git(
        repo_root, "log", "-1", "--format=%ct", "--invert-grep", f"--grep=^{AUTO_COMMIT_PREFIX}"
    ).strip()
    return float(out) if out else 0.0


def bundle_files(repo_root: Path) -> list[str]:
    """Every uncommitted house file and design draft: what the build in progress touches, from git, not from memory."""
    found: set[str] = set()
    for line in _git(repo_root, "status", "--porcelain", "-uall").splitlines():
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ")[-1]
        path = path.replace("\\", "/")
        is_house = path.endswith(".py") and path.startswith(HOUSE_PREFIXES)
        is_draft = path.endswith(".md") and path.startswith(DRAFT_PREFIX)
        if is_house or is_draft:
            found.add(path)
    return sorted(found)


def scope_paths(scope: str | None) -> set[str]:
    """The paths a walk's scope lists, split on commas AND newlines.

    Two writers fill this field with different formats: the walk command stores exactly what was typed, a
    comma-joined line, and the house opens walks with one path per line. My own closed pre-walk of 2026-11-11 was
    refused for it (walk-6a40e4123529, Polya, Peirce). Blank entries cover nothing.
    """
    parts = (scope or "").replace(",", "\n").splitlines()
    return {p.strip().replace("\\", "/") for p in parts if p.strip()}


def _draft_names(paths: set[str], rel: str, repo_root: Path) -> bool:
    """Whether a design draft listed in the scope names this file (its path, its path under src/divineos/, or a
    distinctive file name). A draft that cannot be read names nothing."""
    base = rel.rsplit("/", 1)[-1]
    needles = [rel, rel.removeprefix("src/divineos/")] + ([base] if len(base) >= 12 else [])
    for line in paths:
        if not (line.startswith(DRAFT_PREFIX) and line.endswith(".md")):
            continue
        try:
            text = (repo_root / line).read_text(encoding="utf-8").replace("\\", "/")
        except OSError:
            continue
        if any(n in text for n in needles):
            return True
    return False


def _walk_for(rel: str, since: float, repo_root: Path) -> tuple[str, str] | None:
    """('closed' | 'open', walk id) for the newest walk opened at or after `since` that covers this file.

    Covers = lists the file in its scope, or lists a design draft whose text names it. One closed walk therefore
    covers the build it was opened for, however many files and however many messages of his come after.
    """
    from divineos.core.council_walk import _conn

    # council_walk's own connection creates the tables on first use; a raw connect to a fresh store has no `walks`
    # table and failed with "no such table" (found by the test on a real, empty store, not by reading).
    conn = _conn()
    try:
        rows = conn.execute(
            "SELECT id, scope, closed_at FROM walks WHERE opened_at >= ? ORDER BY opened_at DESC",
            (since,),
        ).fetchall()
    finally:
        conn.close()
    best: tuple[str, str] | None = None
    for walk_id, scope, closed_at in rows:
        paths = scope_paths(scope)
        if rel in paths or _draft_names(paths, rel, repo_root):
            if closed_at is not None:
                return "closed", walk_id
            best = best or ("open", walk_id)
    return best


def _log(entry: dict, log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def check(
    tool_name: str,
    tool_input: dict,
    transcript_path: str,
    repo_root: Path,
    log_file: Path = LOG_FILE,
) -> tuple[str, str]:
    """Return (state, message). state: 'pass', 'owed', 'no-human-message', 'could-not-check', 'not-applicable'."""
    decided = []
    for path, before, after in _edits_of(tool_name, tool_input):
        rel = _relative_house_path(path, repo_root)
        if rel is None:
            continue
        delta = decision_delta(before, after)
        if delta:
            decided.append((rel, delta))
    if not decided:
        return "not-applicable", ""
    rel, delta = decided[0]
    row = {"t": time.time(), "file": rel, "delta": delta, "seat": "aria"}
    if not transcript_path:
        _log(
            {**row, "state": "could-not-check", "why": "no transcript path in the hook payload"},
            log_file,
        )
        return "could-not-check", "no transcript path in the hook payload"
    try:
        human = latest_human_message(transcript_path)
    except (OSError, ValueError) as exc:
        _log({**row, "state": "could-not-check", "why": f"{type(exc).__name__}: {exc}"}, log_file)
        return "could-not-check", f"the transcript could not be read: {exc}"
    if human is None:
        _log({**row, "state": "no-human-message"}, log_file)
        return "no-human-message", ""
    when, _text = (
        human  # his message only says a human is here; it no longer decides when a walk expires
    )
    try:
        since = bundle_start(repo_root)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        _log(
            {
                **row,
                "state": "could-not-check",
                "why": f"build boundary: {type(exc).__name__}: {exc}",
            },
            log_file,
        )
        return (
            "could-not-check",
            f"the last real commit could not be read ({exc}), so the build boundary is unknown",
        )
    try:
        walk = _walk_for(rel, since, repo_root)
    except Exception as exc:  # noqa: BLE001 - a gate must say it could not look, never fail quietly
        _log(
            {**row, "state": "could-not-check", "why": f"walk store: {type(exc).__name__}: {exc}"},
            log_file,
        )
        return "could-not-check", f"the walk store could not be read: {exc}"
    if walk and walk[0] == "closed":
        _log({**row, "state": "pass", "human_ts": when, "walk": walk[1]}, log_file)
        return "pass", ""
    if walk:
        walk_id = walk[1]
        head = f"A walk for this build is already open: {walk_id}."
    else:
        from divineos.core.council_walk import WalkRefused, open_walk

        try:
            files = sorted(set(bundle_files(repo_root)) | {rel})
        except (OSError, subprocess.SubprocessError):
            files = [rel]
        named = ", ".join(files[:MAX_NAMED]) + (
            f", and {len(files) - MAX_NAMED} more" if len(files) > MAX_NAMED else ""
        )
        problem = (
            f"The build in progress touches {len(files)} file(s): {named}. "
            "What is the design, and does each edit do it?"
        )
        try:
            walk_id = open_walk(problem, "normal", tuple(files))["walk_id"]
        except WalkRefused as exc:
            _log(
                {**row, "state": "could-not-check", "why": f"the walk could not be opened: {exc}"},
                log_file,
            )
            return "could-not-check", f"the walk could not be opened: {exc}"
        head = (
            f"I opened ONE walk for the whole build in progress ({len(files)} file(s)): {walk_id}."
        )
    _log({**row, "state": "owed", "human_ts": when, "walk": walk_id}, log_file)
    return "owed", (
        f"This edit adds or removes a decision in {rel} ({delta}), and no closed walk since the last real commit "
        f"covers it. {head} Walk its lenses with findings that change the plan, close it once, and every edit in "
        "this build goes through; his messages do not expire it."
    )
