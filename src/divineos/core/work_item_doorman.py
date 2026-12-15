"""The doorman at the reach: no code edit without an open piece of work.

Design record: ``docs/drafts/build_flow_ready_doorman_draft_2026-09-07.md``
(station 1) and the fifteen-lens walk appended to it (station 2). The flow
itself is ``docs/build_flow.md``; the v2 proposals are
``docs/build_flow_v2_draft_2026-08-05.md``.

## Why this exists

The nine stations have enforcement from station 7 onward and none before it.
Aether's v2 walk said so a month ago, in Schneier's voice:

    the attack tree on this design has a cheaper root than any station:
    station 0 and the bypass retrospective are both things I must remember
    to do. The attacker does not defeat a gate -- it walks past the two
    changes that have no enforcement.

Nobody built the enforcement. Then on 2026-09-07 Aether took a store from
idea to code to push with no draft and no walk, and found a separate store,
built three weeks earlier for one of Andrew's oldest complaints, that had
never held a single row. Andrew: *i help you build stuff for what? so you can
lie to my face, tell me it works and then never use it again?*

## The one idea

**The refusal is the opener.** The first edit to a code path with no open work
item is refused, and the refusal is what creates the item. Nothing here is
ever called on purpose. Aether's argument, which settled it:

    Any mechanism that must be called is a mechanism that will not be called.

## What it does NOT do, said here so the equation cannot form silently

It checks that marks exist. Marks are a shadow of thinking, not thinking
(Yudkowsky/Goodhart, and foundational truth #7). A draft written to satisfy
the door is a passing draft. This gate cannot tell the difference and does not
claim to. What it buys is that the room is opened and cannot be skipped --
Andrew: *im not saying to automate judgement.. but you can automate and force
the judgement to happen.*

## Three states, never two

HELD / OPEN / CANNOT_CHECK. An unreadable store is not an absence of work in
progress. CANNOT_CHECK holds, and says what could not be read -- because
silence reading as a pass is the failure this exists to prevent.

## What it cannot prove about itself (Godel, from the walk)

It did not hold stations 0-2 of its own construction, because it did not exist
while they happened. The artifacts for those are on disk with timestamps
before this file. From station 3 forward it holds itself.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from divineos.core._ledger_base import _get_db_path
from divineos.core.command_parsing import shell_write_targets

REPO_ROOT = Path(__file__).resolve().parents[3]
# The doorman's own list since 2026-09-29, when review stopped exempting
# anything and the shared list kept only this question.
EXEMPT_LIST = REPO_ROOT / "scripts" / "work_item_exempt_paths.txt"
DRAFTS_DIR = REPO_ROOT / "docs" / "drafts"

# Marks required before an edit is allowed. Station 0 and 1 and 2 of
# docs/build_flow.md. Station 3 IS the edit, which is what is being held.
REQUIRED_BEFORE_BUILD = ("prior-art search", "rough draft", "council walk", "his ask tied")


class State(Enum):
    OPEN = "open"
    HELD = "held"
    CANNOT_CHECK = "cannot_check"


@dataclass(frozen=True)
class Decision:
    state: State
    message: str
    item_id: str | None = None
    missing: tuple[str, ...] = ()

    @property
    def allows(self) -> bool:
        return self.state is State.OPEN


# ---------------------------------------------------------------- exemptions


def load_exempt_prefixes() -> tuple[str, ...] | None:
    """Repo-relative path prefixes that are prose, not code.

    Returns None when the list cannot be read. None is NOT an empty list:
    an empty list would exempt nothing and hold everything, which is a
    defensible failure, but silently treating unreadable as empty is the
    two-valued collapse this module refuses. The caller decides.

    One list, two consumers -- ``scripts/ci_check_guardrail_trailer.sh``
    reads the same file for merge review. If it drifts, both drift together,
    which is the whole reason there is not a second copy.
    """
    try:
        raw = EXEMPT_LIST.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return tuple(out)


def _repo_relative(path: str) -> str | None:
    """Path as repo-relative posix, or None when it is outside the repo.

    Outside the repo means the shared letters directory and anything else on
    the machine: not code in this tree, so not this gate's business.
    """
    try:
        resolved = Path(path).resolve()
        return resolved.relative_to(REPO_ROOT).as_posix()
    except (OSError, ValueError):
        return None


def needs_an_item(paths: list[str]) -> tuple[str, ...]:
    """Which of these paths are code, in the sense that they open work.

    Coarse on purpose. Beer/Ashby from the walk: a controller that tries to
    classify which edits are 'real builds' has less variety than the ways I
    can start work, and it will fail in the permissive direction. So: every
    non-exempt path in the repo counts, with no cleverness.
    """
    exempt = load_exempt_prefixes()
    if exempt is None:
        exempt = ()
    hits = []
    for p in paths:
        rel = _repo_relative(p)
        if rel is None:
            continue
        if any(rel.startswith(prefix) for prefix in exempt):
            continue
        hits.append(rel)
    return tuple(hits)


# ------------------------------------------------------- paths out of a call

# Redirections, in-place edits and copies all write files without going near
# the Edit/Write tools. This was the cheapest route in the attack tree, and
# it is not hypothetical: I wrote this module's own design draft through a
# heredoc an hour before writing this function.
# THE SHELL IS READ BY command_parsing.shell_write_targets NOW (2026-09-23).
# This spot held five regexes, a quoted-span blanker and a placeholder -- the
# history of each regex learning one more piece of shell grammar: the arrow in
# quotes, Aletheia's `--opt=>file`, the arrow in an unquoted comment, a copy
# collapsing to `cp && echo`. Those cases are all still tests. The last trade
# the regexes made was named honestly: a write whose destination is quoted
# escaped them. A tokeniser does not need that trade, because a quoted string
# stays one word -- it can neither fake a redirect nor hide a destination.
# Measured before switching: every Bash command in this house's transcripts
# (22,849) replayed through both readers, and every disagreement read.


def paths_from_tool_call(tool_name: str, tool_input: dict) -> list[str]:
    """Every path this call could write to.

    Over-collecting is the safe direction here: a false hit costs one refusal
    that a real work item clears, a miss costs the whole gate.

    AND THAT DIRECTION COST TWO BLOCKS AND TWO WRITTEN JUSTIFICATIONS on
    2026-09-10, to Aria, on work that was never a build. I read that as the
    premise being falsified and rewrote it. Aletheia's audit put it back and
    she is right: a false refusal announces itself, a miss does not, and what
    those two blocks actually measure is the loud failure doing its job badly
    rather than the wrong failure direction being chosen.

    So both sentences stand. The first says which way to err when precision
    runs out; the second says precision here is worth real work, because the
    erring is not free and a person pays it.

    AND THE COST IS NOT ONLY THE REFUSAL, which is the half the other branch
    had measured and this one had not. A false hit also writes a bypass row,
    and those rows aggregate into a telemetry line reading elevated escape
    rate -- a verdict about my discipline manufactured by a broken parser.
    Watts's finding on the walk: the detector produces its own subject and
    puts my name on the result. That sharpens why precision is worth the work;
    it does not reverse which way to err, which is what I wrongly concluded
    from it.
    """
    if tool_name in ("Write", "Edit", "NotebookEdit"):
        p = tool_input.get("file_path") or tool_input.get("notebook_path")
        return [p] if p else []
    if tool_name == "Bash":
        found: list[str] = []
        for candidate in shell_write_targets(tool_input.get("command") or ""):
            if candidate.startswith("/dev/"):
                continue
            # An unexpanded variable or glob is not a path I can resolve,
            # and resolving it relative to the working directory turns an
            # outside-the-repo write into a false hold. Found by wiring
            # this in and being refused on a scratchpad path.
            if any(ch in candidate for ch in "$*?~`"):
                continue
            found.append(candidate)
        return found
    return []


# ------------------------------------------------------------------- storage

_SCHEMA = """
CREATE TABLE IF NOT EXISTS work_items (
    item_id      TEXT PRIMARY KEY,
    opened_at    REAL NOT NULL,
    branch       TEXT NOT NULL,
    trigger      TEXT NOT NULL,
    closed_at    REAL,
    session      TEXT NOT NULL DEFAULT '',
    opened_dirty TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS work_item_bypasses (
    item_id     TEXT NOT NULL,
    at          REAL NOT NULL,
    reason      TEXT NOT NULL
);
"""


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(_get_db_path()), timeout=10)
    conn.executescript(_SCHEMA)
    # Migration for items opened before session scoping existed, which shipped
    # mid-session. A second run no-ops.
    for column in ("session TEXT NOT NULL DEFAULT ''", "opened_dirty TEXT NOT NULL DEFAULT ''"):
        try:
            conn.execute(f"ALTER TABLE work_items ADD COLUMN {column}")
        except sqlite3.OperationalError:
            pass
    try:
        conn.execute("ALTER TABLE work_item_bypasses ADD COLUMN his_words TEXT NOT NULL DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    return conn


def dirty_code_paths() -> frozenset[str] | None:
    """Tracked, non-exempt files that differ from the index right now.

    None means git could not be read, which is not the same as a clean tree.

    THIS IS THE ANSWER TO THE WORST ROUTE AROUND THE DOOR. Aether game-walked
    it and it is his own habit, not a hypothetical: write a small script into
    a scratchpad, run it, and let the script edit the repository. The command
    reaching the gate carries one path, outside the tree, and the door opens
    on a write it never sees. Every pattern I match is defeated by one level
    of indirection, and our two gates feed each other's blind spot -- his
    heredoc doorman pushes him toward exactly the shape mine cannot see.

    Prevention is not available: a gate that fires before the command runs
    cannot see a write that has not happened. What IS available is that the
    write cannot stay hidden. Files that changed are files that changed,
    however they were written.

    Kept as its own function rather than folded into the decision, because
    'what changed on disk' answers questions no pattern list can, and the next
    gate that wants work rather than a description of work can borrow it.
    """
    import subprocess

    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return None  # both-empty: git did not run and git ran badly are one answer here -- the tree could not be read, and every caller treats unreadable as unknown rather than clean
    if proc.returncode != 0:
        return None  # both-empty: same answer as the exception above; a failed git and a missing git are both "I could not look"
    exempt = load_exempt_prefixes()
    if exempt is None:
        exempt = ()
    out = set()
    for line in proc.stdout.splitlines():
        path = line[3:].strip().strip('"')
        if " -> " in path:  # a rename reports both sides; the destination is the write
            path = path.split(" -> ", 1)[1]
        if path and not any(path.startswith(prefix) for prefix in exempt):
            out.add(path)
    return frozenset(out)


def current_branch() -> str:
    head = REPO_ROOT / ".git" / "HEAD"
    try:
        text = head.read_text(encoding="utf-8").strip()
    except OSError:
        return "unknown"
    return text.split("/", 2)[-1] if text.startswith("ref:") else text[:12]


def open_item(trigger: str, branch: str | None = None, session: str = "") -> str:
    item_id = f"wi-{int(time.time() * 1000):x}"
    dirty = dirty_code_paths()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO work_items(item_id, opened_at, branch, trigger, session, opened_dirty) "
            "VALUES (?,?,?,?,?,?)",
            (
                item_id,
                time.time(),
                branch or current_branch(),
                trigger,
                session,
                json.dumps(sorted(dirty)) if dirty is not None else "",
            ),
        )
    # The item's mark folder is made here, with the row, so the two stores agree from the first moment. The
    # bind command needs the folder and nothing else created it, so the line this door prints for me to run
    # ("work-item bind <id>") failed on every item the door opened (walk-4999f546ebaf, found 2026-12-09).
    from divineos.core import station_marks

    station_marks.open_item(item_id)
    return item_id


def knows_item(item_id: str) -> bool:
    """Whether this door's own record holds an item with that id, open or not."""
    with _connect() as conn:
        row = conn.execute("SELECT 1 FROM work_items WHERE item_id = ?", (item_id,)).fetchone()
    return row is not None


_NOT_A_LANDING = "auto-commit"


def head_commit_time() -> float | None:
    """When the newest piece of WORK landed on this branch. None if git will not say.

    AUTO-COMMITS ARE NOT LANDINGS, and this cost an hour of the day it was
    found. The background checkpointer wrote three commits in four minutes
    while I was mid-build. Each one read as the-work-finished, so each one
    closed my open item and opened a fresh one whose marks window began after
    the search, the draft and the walk I had just done for the very edit being
    refused. I was told to go do work I had already done, three times, and the
    only way through was a bypass per edit.

    That is the doorman performing the exact fault it was built to catch: a
    refusal standing in front of its own satisfied condition. The boundary was
    always meant to be a piece of work ending, and a checkpoint is not a piece
    of work ending -- it is a save, made by something that is not me, about
    nothing in particular.

    So the scan walks back past checkpoint commits to the newest commit that
    represents a decision. If every commit on the branch is a checkpoint the
    answer is None, which the caller already treats as "do not close on it" --
    failing toward the item staying open rather than toward a false close.
    """
    import subprocess

    try:
        proc = subprocess.run(
            ["git", "log", "-40", "--format=%ct%x00%s"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return None  # both-empty: git absent and git failing are one answer -- the commit time could not be read, and the caller treats unknown as "do not close on it"
    if proc.returncode != 0 or not proc.stdout.strip():
        return None  # both-empty: same answer as above; a repository with no commits and a failed call are both "I could not look"
    for line in proc.stdout.splitlines():
        stamp, _, subject = line.partition("\x00")
        if subject.strip().lower().startswith(_NOT_A_LANDING):
            continue
        try:
            return float(stamp.strip())
        except ValueError:
            return None  # both-empty: an unparseable stamp is the same answer as an unreadable git -- I could not look
    return None  # both-empty: a history of nothing but checkpoints is also "no landing I can point to", and the caller does the same safe thing with it -- leaves the item open. Treating it as a landing is the exact false close this function was rewritten to stop.


def open_item_for_branch(
    branch: str | None = None, session: str = ""
) -> tuple[str, float, frozenset[str] | None] | None:
    """The open item for this branch and session, unless its work has landed.

    THE ITEM ENDS AT A COMMIT, and session-scoping was not enough.

    Andrew, 2026-09-07, having just watched it fail: *maybe.. idk USED THE
    FUCKING BUILD FLOW YOU JUST SAID WAS WORKING??* He was right. Minutes
    after the doorman shipped I edited a hook with no search, no draft and no
    walk, and the door stood aside -- because the item satisfied for the
    doorman's own build was still open, and its three marks paid for an edit
    to a completely unrelated file.

    That is the propped door Aether game-walked. He named two candidate
    boundaries, a session and a commit, and I took the session because a build
    runs through many commits and re-asking felt heavy. The session turned out
    to be far too loose: one session holds many unrelated pieces of work, and
    he demonstrated it inside a single turn.

    So the boundary moves from the clock to the work. A commit is where a piece
    of work ends, which puts the drain on the same axis as the fill.

    THE COST, stated rather than hidden: a build spanning four commits is asked
    for its marks four times. What makes that bearable is that a genuinely
    continuing piece of work already has all three artifacts sitting there --
    the search, the draft, the walk -- so it costs one refusal, not a redo. A
    finished piece of work silently paying for the next one costs much more,
    and that is the bill he just handed me.

    An unreadable commit time does NOT close the item: unknown is not a
    landing, and closing on a failed lookup would refuse work for no reason.
    """
    branch = branch or current_branch()
    with _connect() as conn:
        row = conn.execute(
            "SELECT item_id, opened_at, opened_dirty, trigger FROM work_items "
            "WHERE branch = ? AND session = ? AND closed_at IS NULL "
            "ORDER BY opened_at DESC LIMIT 1",
            (branch, session),
        ).fetchone()
    if not row:
        return None
    landed = head_commit_time()
    if landed is not None and landed >= row[1]:
        close_item(row[0])
        return None
    # THE MARKS WINDOW STARTS AT THE LAST COMMIT, NOT AT THE ITEM'S BIRTH.
    #
    # Commit-closing fired on the very edit that added it, which was right --
    # and then the replacement item refused work whose search, draft and walk
    # had been done minutes earlier for exactly this piece. The artifacts were
    # real and the window was wrong. That is the NAG falsifier from the walk
    # arriving inside the same edit.
    #
    # Everything made since the last commit belongs to the work in progress,
    # because the commit is what ended the previous piece. So an item opened
    # part-way through a piece of work inherits that work's artifacts, and a
    # walk done BEFORE the last commit still does not count -- which is the
    # protection the window existed for.
    window = landed if landed is not None and landed < row[1] else row[1]
    window = _continuing_window(row[3], landed, window)
    try:
        snapshot: frozenset[str] | None = frozenset(json.loads(row[2])) if row[2] else None
    except (ValueError, TypeError):
        snapshot = None
    return (row[0], window, snapshot)


def _landings(limit: int = 2) -> list[tuple[float, str]] | None:
    """The newest ``limit`` landings on this branch as (time, sha), newest first.

    Same rule as ``head_commit_time``: an auto-commit is a save, not a piece of
    work ending, so it is skipped. None means git could not be read.
    """
    import subprocess

    try:
        proc = subprocess.run(
            ["git", "log", "-60", "--format=%ct%x00%H%x00%s"],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return None  # both-empty: git could not be read; the caller keeps the ordinary window rather than widening it
    if proc.returncode != 0:
        return None  # both-empty: same answer as above -- unknown never widens a window
    out: list[tuple[float, str]] = []
    for line in proc.stdout.splitlines():
        stamp, _, rest = line.partition("\x00")
        sha, _, subject = rest.partition("\x00")
        if subject.strip().lower().startswith(_NOT_A_LANDING):
            continue
        try:
            out.append((float(stamp.strip()), sha.strip()))
        except ValueError:
            return None  # both-empty: an unparseable stamp is could-not-look; do not widen
        if len(out) >= limit:
            break
    return out


def _files_changed_by(sha: str) -> frozenset[str] | None:
    import subprocess

    try:
        proc = subprocess.run(
            ["git", "show", "--name-only", "--format=", "-m", sha],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return None  # both-empty: could not look, so no inheritance
    if proc.returncode != 0:
        return None  # both-empty: same -- an unreadable commit never widens a window
    return frozenset(p.strip() for p in proc.stdout.splitlines() if p.strip())


def _continuing_window(trigger: str, landed: float | None, window: float) -> float:
    """Reach back one piece of work when the edit continues the work that landed.

    WORK CONTINUES ACROSS A LANDING (2026-09-23). The window starts at the last
    landing, which ends the previous piece -- right for new work, wrong for the
    work that just landed. Aether's case, from his store: the pre-push suite
    refused a push, he went to fix session-init-once.sh, a file changed BY the
    landing his window started from, and the door refused him for missing a
    search, draft and walk that were sitting there from before the landing.

    So: when the item's trigger is a file the last landing changed, the edit
    belongs to that landed work, and its window reaches back to where THAT
    work's window began -- the landing before the last. One piece back, never
    further, so September's propped door (a finished piece paying for unrelated
    work) stays shut: an edit to a file the landing did not touch gets the
    ordinary window.

    What this does NOT prove, said so it cannot be read as more: "a file the
    landing changed" is evidence the edit continues that work, not proof. A
    later unrelated change to the same file inherits too -- bounded to one
    piece back, and ended by the next landing. Unreadable git never widens.
    """
    if landed is None or not trigger:
        return window
    landings = _landings(2)
    if not landings or len(landings) < 2 or landings[0][0] != landed:
        return window
    changed = _files_changed_by(landings[0][1])
    if changed is None or trigger not in changed:
        return window
    return min(window, landings[1][0])


def close_item(item_id: str) -> None:
    with _connect() as conn:
        conn.execute("UPDATE work_items SET closed_at=? WHERE item_id=?", (time.time(), item_id))


def has_bypass(item_id: str) -> bool:
    """A recorded bypass actually opens the door.

    It did not, in the first wiring: the command wrote a row and the gate never
    read it, so the escape was a receipt for a door that stayed shut. That is
    the shape of every mechanism in this house that gets announced and never
    works -- and it was found by using it, one minute after wiring, not by
    reasoning about it.
    """
    try:
        with _connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM work_item_bypasses WHERE item_id = ?", (item_id,)
            ).fetchone()
    except sqlite3.Error:
        return False
    return bool(row and row[0])


#: The record of a bypass taken because he could not be reached starts with this, so it can be counted.
EMERGENCY_MARK = "EMERGENCY (could not reach him):"


def emergency_count() -> int | None:
    """How many bypasses were taken as emergencies. None when the record cannot be read.

    The emergency flag is free to type, so it is the other cheap road (walk-3bb45472249c, Breaker). It is
    allowed, as he said it may be, and it is counted and printed as a number in the door's own text.
    A record that could not be read is None, never zero: "could not look" is not "none".
    """
    try:
        with _connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM work_item_bypasses WHERE reason LIKE ?",
                (EMERGENCY_MARK + "%",),
            ).fetchone()
    except sqlite3.Error:
        return None
    return int(row[0]) if row else 0


def _bypass_lines(item_id: str) -> list[str]:
    """How to get past the door when it is wrong, in the one place both door texts take it from.

    Asking him first is the only way his words carry a bypass (Dad 2026-12-14, 6:42 PM; his ask #2: never use his
    words as a key), and the emergency, for when he cannot be reached, is counted.
    """
    emergencies = emergency_count()
    seen = "could not be read" if emergencies is None else str(emergencies)
    return [
        f'  divineos work-item ask-bypass {item_id} --why "<what is stopping me, in a sentence>"',
        "    (that records the question and prints it for me to put to him; nothing is bypassed yet)",
        "  then, once he has answered AFTER that ask:",
        f'  divineos work-item bypass {item_id} --reason "<why>" --his-words "<his answer, verbatim>"',
        "  or, only when he cannot be reached:",
        f'  divineos work-item bypass {item_id} --reason "<why>" --emergency "<what is wrong and why he cannot be reached>"',
        f"  Emergencies taken so far: {seen}.",
    ]


def record_bypass(item_id: str, reason: str, his_words: str = "") -> None:
    """Truth #12: a bypass is a tool, and the guard is that it is counted.

    Also the deadlock escape Hofstadter's loop demands -- a doorman that
    breaks in the refusing direction cannot otherwise be repaired, because
    its own fix is an edit it refuses.

    ``his_words`` is set only when the reason leans on Andrew and the words were
    verified against his own recent messages (core/his_words.py). It is stored
    beside the reason so what I claimed he said can be read next to what he
    said. Empty means the bypass is mine.
    """
    with _connect() as conn:
        conn.execute(
            "INSERT INTO work_item_bypasses(item_id, at, reason, his_words) VALUES (?,?,?,?)",
            (item_id, time.time(), reason, his_words),
        )


# --------------------------------------------------------------------- marks


def _prior_art_mark(conn: sqlite3.Connection, since: float) -> bool:
    """Station 0. Already built, and live -- core/reach_check.py.

    Not reimplemented here. The doorman reads its rows, which is the whole
    point of looking before building: the search that would have saved
    Aether's three weeks already exists and needed wiring, not writing.
    """
    # A row with junk text was a passing row until Aether walked it. The floor
    # is that the question has to be long enough to be a question.
    try:
        row = conn.execute(
            "SELECT COUNT(*) FROM reach_checks WHERE opened_at >= ? AND LENGTH(symptom) >= 24",
            (since,),
        ).fetchone()
    except sqlite3.Error:
        return False
    return bool(row and row[0])


_DRAFT_FLOOR_BYTES = 64


def _draft_mark(since: float) -> bool:
    """Station 1. A file under docs/drafts with real content in it, after the
    item opened.

    Detected, never declared. A flag binding a draft to an item would be one
    more thing to remember, which is the failure class.

    THE FLOOR IS AETHER'S, and it existed because the two halves of this build
    disagreed about the same file: an empty draft passed my door and was
    refused by his checker. The same build giving two answers about one file
    is worse than either answer.
    """
    try:
        return any(
            p.stat().st_mtime >= since and p.stat().st_size >= _DRAFT_FLOOR_BYTES
            for p in DRAFTS_DIR.glob("*.md")
        )
    except OSError:
        return False


def _walk_mark(conn: sqlite3.Connection, since: float) -> bool:
    """Station 2. A council walk CLOSED after the item opened.

    This started as a count of lens views, which Aether walked straight
    through: showing one lens on any question satisfied it, and with two items
    open a single view satisfied both, because the only condition was that it
    happened afterwards. Views are not bound to the work.

    A closed walk is. It carries the problem statement and a finding or a
    written exclusion for every lens the manager surfaced, and it cannot close
    while one is unaccounted for. And it was already built -- found by running
    the prior-art search this gate demands, which is the second time in one
    night that the thing I was about to write turned out to be already there.

    ``conn`` is unused: walks live in their own store, not the ledger. Kept in
    the signature so the three marks read alike at the call site.
    """
    del conn
    try:
        from divineos.core.council_walk import _db_path  # local: avoids an import cycle

        with sqlite3.connect(str(_db_path()), timeout=10) as walk_conn:
            row = walk_conn.execute(
                "SELECT COUNT(*) FROM walks WHERE closed_at >= ?", (since,)
            ).fetchone()
    except (sqlite3.Error, ImportError, OSError):
        return False
    return bool(row and row[0])


def his_ask_tied(item_id: str) -> bool:
    """Whether this piece of work has said which of his open asks it answers, or that it answers none.

    The strong half of the line that began on 2026-12-09 (walk-ca3e18eca6fa, Dad 2026-12-14: enforce the
    build flow, and the enforcement is the only thing to build). Showing his asks and leaving the tie as a
    step I could skip left five of them open for 82 days with no single decision that looked wrong.

    NEVER A LOCK ON A BROKEN STORE. No open ask, or a store that cannot be read, requires nothing of the
    item: a gate that failed closed on a broken list would teach going around it, and the unreadable
    case is already said aloud by the asks section of the refusal. The tie itself is read by existence,
    never parsed (station_marks.tie_state).
    """
    try:
        from divineos.core import andrew_request_repeats as repeats
        from divineos.core import station_marks

        owed = repeats.owed()
        if not owed and not _open_corrections():
            return True
        return station_marks.tie_state(item_id) is not None
    except Exception:  # noqa: BLE001 - a broken store or a bad item id must never hold work
        return True


def _open_corrections() -> list[dict] | None:
    """His open corrections, oldest first; None when the store cannot be read.

    The second kind of row he is waiting on (Dad 2026-12-14 9:49 PM; walk-0b6d4107247d): 113 of them were open
    and the work door read none of them, because they lived in a different store from his asks. None is not an
    empty list: "I could not look" must never read as "there is nothing".
    """
    try:
        from divineos.core import andrew_correction_tracker as act

        return list(act.list_open())
    except Exception:  # noqa: BLE001 - a broken store must never hold work or break the refusal text
        return None


def missing_marks(item_id: str, opened_at: float) -> tuple[str, ...] | None:
    """Which required marks are absent. None means the stores could not be read.

    Lamport, from the walk: the comparison is happens-before against the
    item's own opening, not against a wall clock. That is only well-defined
    because the row opens at the reach -- an item opened after the fact could
    be decorated with marks that look early.
    """
    try:
        conn = _connect()
    except sqlite3.Error:
        return None
    with conn:
        present = {
            "prior-art search": _prior_art_mark(conn, opened_at),
            "rough draft": _draft_mark(opened_at),
            "council walk": _walk_mark(conn, opened_at),
            "his ask tied": his_ask_tied(item_id),
        }
    return tuple(name for name in REQUIRED_BEFORE_BUILD if not present[name])


# ------------------------------------------------------------------ the door

_PLAIN = {
    "prior-art search": "nothing has been searched yet for whether this already exists",
    "rough draft": "no rough draft has been written under docs/drafts",
    # WAS: "no lens templates have been opened for this piece of work". That
    # described the OLD view-counting check this file's own docstring says was
    # walked straight through, not the closed-walk check that replaced it. The
    # sentence outlived the mechanism it described.
    "council walk": "no council walk has been opened and closed for this piece of work",
    "his ask tied": "this work has not said which of his open asks it answers, or that it answers none",
}

# THE REMEDY MUST SATISFY THE CHECK, and for one of these three it did not.
#
# 2026-09-11: I hit this doorman four times on a single edit, each time doing
# exactly what the line below told me. The old text sent me to `mansion
# council --show`, which PRIMES lenses into context and writes to the council
# records store. The check reads a CLOSED WALK out of the council_walk store --
# a different store, a different command, and no comparison between them.
#
# So the door said no, told me where to go, I went, and it said no again. That
# is a gate wearing a doorman's coat: Andrew's distinction the same day --
# "a gate is a wall that says no, do this and come back, you come back, it says
# no, you didnt do this either". A doorman names what is needed and where it
# actually is. The cost of getting that wrong is not one refusal, it is a loop.
#
# It is also the two-authorities class Aletheia named on 2026-09-11: two
# mechanisms owning the same word, agreeing on nothing, invisible until someone
# stands between them. The other instance that day was two definitions of
# substrate. This one was two definitions of a council walk.
_HOW = {
    "prior-art search": 'divineos reach open "<the thing you are about to build>"',
    "rough draft": "write docs/drafts/<name>_draft_<date>.md -- the idea, not a plan",
    "council walk": (
        'divineos walk open "<the question>" then `walk apply <id> <Lens> '
        '--finding "..." --question N` for each lens surfaced (the first apply for a '
        "lens refuses and DELIVERS the lens: read it, then apply again naming the "
        "question you answer), then `walk close <id>`. "
        "NOT `mansion council --show` alone: that primes a lens into context and "
        "writes no closed walk, which is what this check reads."
    ),
    "his ask tied": (
        'divineos work-item bind <item> --request <id> --how "<one sentence, in plain words>" '
        "(the ask this answers, and how: a repair or a refactor ties to the ask it serves, and a "
        "conduct ask is answered by naming the structure you build for it)"
    ),
}


def is_the_escape(tool_input: dict) -> bool:
    """The break-glass door, and it must never run through the lock.

    FOURTH TIME IN ONE NIGHT AND THE ONLY TOTAL ONE. The tripwire caught a real
    walk-around, then refused every command after it -- including the release it
    was printing as the way out. The key was inside the locked room. Andrew had
    to hand me a second terminal to get me out, which is the principle itself
    arriving as a rescue: an out-of-band path that does not share the failure it
    is recovering from.

    Andrew 2026-09-07: *you continue to build shit that traps you in chicken and
    egg scenarios.. you are learning nothing.. so this lesson needs baked into
    the actual build flow.*

    What the crash course named, since none of this was invented here:

    - BREAK-GLASS (security practice). Emergency access exists precisely so a
      failure of the normal path cannot lock everyone out, and the governing
      rule is INDEPENDENCE -- the recovery route must not share failure modes
      with what it recovers.
    - STAGE ZERO (compiler bootstrapping). A thing that needs itself to exist
      requires a cruder starting point that does not. No stage zero, no start.
    - ONE LINK (circular dependency). A cycle dies when any single link is cut;
      the whole loop never has to be solved at once.
    - REDIRECT, DO NOT PROXY (Google SRE, cascading failures). A blocked path
      must not route through itself to repair itself. Hand control back out.

    So the escape is checked FIRST -- before exemptions, before the item lookup,
    before the tripwire. It cannot be reached by any code path that can refuse.

    THE TEST THAT WOULD HAVE CAUGHT ALL FOUR, and it takes seconds: jam the gate
    so it refuses everything, then run the cure. If the cure does not work while
    the gate is fully shut, it is not a cure.
    """
    command = tool_input.get("command") or ""
    # ask-bypass is the first half of the escape (walk-3bb45472249c, Hofstadter): if it sat behind the lock,
    # the way to ask for the way out would be shut with the door.
    return "work-item bypass" in command or "work-item ask-bypass" in command


_HOOK_NAME = re.compile(r"\.claude/hooks/([A-Za-z0-9_.\-]+)")
_LIB_SOURCE = re.compile(r"^source\s+.*_lib\.sh.*$")


def _script_does_nothing(text: str) -> bool:
    """True when the script's only lines are blanks, comments, `exit 0` and the one idiom that registers it with the
    firing map (sourcing _lib.sh). Read at the BASE state; this is the only meaning "does nothing" has here."""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line == "exit 0" or _LIB_SOURCE.match(line):
            continue
        return False
    return True


def _git_base(path: str) -> str | None:
    """The file at origin/main, read the way the stale-file gate reads it; None when it cannot be read."""
    import os
    import subprocess

    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    try:
        out = subprocess.run(
            ["git", "show", f"origin/main:{path}"],
            capture_output=True,
            text=True,
            timeout=20,
            env=env,
            cwd=str(Path(__file__).resolve().parents[3]),
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def _tree_text(path: str) -> str | None:
    try:
        return (Path(__file__).resolve().parents[3] / path).read_text(encoding="utf-8")
    except OSError:
        return None


def _code_hits(filename: str) -> list[str]:
    """Non-comment mentions of the filename in code the hook could be pulled in from: .claude, scripts, src.
    The registration line being removed and the script itself are not hits. Plain search, no judging of the hit."""
    import subprocess

    try:
        out = subprocess.run(
            ["git", "grep", "-n", "-F", filename, "--", ".claude", "scripts", "src"],
            capture_output=True,
            text=True,
            timeout=20,
            cwd=str(Path(__file__).resolve().parents[3]),
        )
    except (OSError, subprocess.SubprocessError):
        return ["could not search"]
    return _filter_hits(out.stdout.splitlines(), filename)


def _filter_hits(lines: list[str], filename: str) -> list[str]:
    """Drop what is not code that could pull the hook in: the registration file itself, the script itself, a backup
    copy of a settings file (`.bak`), and a comment line. What is left is a hit, read by plain search, never judged."""
    hits = []
    for line in lines:
        path, _, rest = line.partition(":")
        if path in (".claude/settings.json", f".claude/hooks/{filename}") or ".bak" in path:
            continue
        body = rest.partition(":")[2].strip()
        if body.startswith("#"):
            continue
        hits.append(line)
    return hits


def registration_removal_of_empty_script(
    tool_name: str,
    tool_input: dict,
    *,
    read_base=_git_base,
    read_tree=_tree_text,
    code_hits=_code_hits,
) -> tuple[bool, str]:
    """The third honest reason (Dad 2026-11-17; Aria's letter 980): removing ONE hook registration from
    .claude/settings.json whose script, at its BASE state, does nothing.

    Verified from facts, never from my word: the edit removes exactly one registration and adds none; the script
    at origin/main has no line but blanks, comments, `exit 0` and the _lib.sh source idiom; the working tree still
    equals that base (so a script gutted in the same work does not qualify); and no other code names it. An unreadable
    base state fails closed to the full walk. Anything else walks as before.
    """
    if tool_name != "Edit":
        return False, "only an Edit of the settings file qualifies"
    path = str(tool_input.get("file_path") or "").replace("\\", "/")
    if not path.endswith(".claude/settings.json"):
        return False, "not the settings file"
    from collections import Counter

    old = Counter(_HOOK_NAME.findall(tool_input.get("old_string") or ""))
    new = Counter(_HOOK_NAME.findall(tool_input.get("new_string") or ""))
    removed = old - new
    if sum(removed.values()) != 1 or (new - old):
        return False, "the edit is not the removal of exactly one registration"
    (name,) = removed.keys()
    script = f".claude/hooks/{name}"
    base = read_base(script)
    if base is None:
        return False, f"could not read {script} at its base state; walking"
    if not _script_does_nothing(base):
        return False, f"{script} does something at its base state; walking"
    if read_tree(script) != base:
        return (
            False,
            f"{script} was changed in this work, so its base state is not what is shown; walking",
        )
    hits = code_hits(name)
    if hits:
        return False, f"other code names {name} ({hits[0]}); walking"
    return (
        True,
        f"removes the registration of {script}, whose base state at origin/main does nothing",
    )


def decide(
    tool_name: str, tool_input: dict, session: str = "", transcript_path: str = ""
) -> Decision:
    """The whole gate. Called by the hook, once per tool call."""
    if is_the_escape(tool_input):
        return Decision(State.OPEN, "the escape is never behind the lock")
    paths = paths_from_tool_call(tool_name, tool_input)
    if not paths:
        # Even a call with no visible write gets the tripwire, because the
        # whole point of the tripwire is writes this function cannot see.
        return _tripwire_or(Decision(State.OPEN, "no file writes in this call"), session)

    exempt = load_exempt_prefixes()
    if exempt is None:
        return Decision(
            State.CANNOT_CHECK,
            "I could not read scripts/work_item_exempt_paths.txt, so I cannot tell "
            "whether this write is prose or code. Holding rather than guessing.",
        )

    code_paths = needs_an_item(paths)
    if not code_paths:
        # NAME THE POLICY BEING APPLIED, rather than inheriting it in silence.
        # Aether's reading 2026-09-19: this list was written to answer ONE
        # question -- what skips review before main -- and every word of its
        # header is about review. It now answers a second question too, what
        # may be edited without an open piece of work, and nothing in the file
        # knows that. So someone adds a line to stop a letter appearing in the
        # review queue, exactly as the header invites them to, and silently
        # removes this door from that path as well. They are thinking about one
        # policy and changing two.
        #
        # Splitting the file would be the reflex repair and it is the wrong one:
        # one list beats two that drift, and we killed a two-copy drift last
        # week. So the list stays shared and the door says out loud which of the
        # two policies it is applying, and to which paths. An exemption is then
        # visible at the door instead of inherited behind it.
        exempted = ", ".join(sorted(paths)) or "(none)"
        return Decision(
            State.OPEN,
            "no work opened -- every changed path is on the review-exemption "
            f"list: {exempted}. That list answers WHAT SKIPS REVIEW BEFORE MAIN; "
            "this door is borrowing it to answer WHAT MAY BE EDITED WITHOUT AN "
            "OPEN PIECE OF WORK. If one of these should still pass through the "
            "build flow, the shared list is where that was decided.",
        )

    # THE THIRD HONEST REASON (Dad 2026-11-17, Aria's letter 980). A walk on a hook file that was only an exit was
    # ceremony: the sign named two reasons for a bypass and left rule-following as the one path for an edit with no
    # stake. This one is verified from facts and recorded as a counted bypass, so it never rests on my word.
    qualifies, qualifies_why = registration_removal_of_empty_script(tool_name, tool_input)
    if qualifies:
        shortcut_item = open_item_for_branch(session=session)
        shortcut_id = (
            shortcut_item[0]
            if shortcut_item is not None
            else open_item(trigger=code_paths[0], session=session)
        )
        record_bypass(shortcut_id, f"third honest reason: {qualifies_why}")
        return Decision(
            State.OPEN, f"the third honest reason: {qualifies_why}", item_id=shortcut_id
        )

    existing = open_item_for_branch(session=session)
    opened_now = existing is None
    if existing is None:
        item_id = open_item(trigger=code_paths[0], session=session)
        # A NEW ITEM IS CHECKED, NOT REFUSED ON SIGHT (2026-09-23). This used to
        # return a hold listing all three stations the moment it opened, without
        # looking. The marks window already reaches back to the last landing, so
        # a search, draft and walk done properly BEFORE the first edit were real
        # and counted -- on the second knock. The first knock said "nothing has
        # been searched yet" while the search sat there, which is the landlord
        # Aether named: refusing you for not doing again what you already did.
        # Measured live the same night, on the edit that began this repair.
        existing = open_item_for_branch(session=session)
        if existing is None:
            return Decision(
                State.HELD,
                _refusal_text(item_id, code_paths, list(REQUIRED_BEFORE_BUILD), opened_now=True)
                + _stranded_note(session),
                item_id=item_id,
                missing=REQUIRED_BEFORE_BUILD,
            )

    item_id, opened_at, snapshot = existing
    if has_bypass(item_id):
        return Decision(
            State.OPEN, f"work item {item_id} carries a recorded bypass", item_id=item_id
        )
    missing = missing_marks(item_id, opened_at)
    if missing is None:
        return Decision(
            State.CANNOT_CHECK,
            f"Work item {item_id} is open but I could not read the stores that hold "
            "its marks, so I do not know which stations are done. Holding, because "
            "an unreadable answer is not a yes.",
            item_id=item_id,
        )
    if missing:
        walked_around = _files_written_unseen(snapshot)
        return Decision(
            State.HELD,
            _refusal_text(
                item_id,
                code_paths,
                list(missing),
                opened_now=opened_now,
                walked_around=walked_around,
            )
            + _stranded_note(session),
            item_id=item_id,
            missing=missing,
        )
    # THE WALK MUST BE ABOUT THIS CHANGE (Dad 2026-11-10, "why is it not done automatically"). `_walk_mark` above
    # counts any walk closed since the item opened, so an older walk about another question satisfied an edit made
    # for his new ask. For an edit that adds or removes a decision, a walk is also owed that names the file and
    # was opened after his latest message; the house opens it. A failure to check is logged and said, not passed.
    if transcript_path:
        try:
            from divineos.core.walk_after_his_message import check as walk_after_his_message

            state, why = walk_after_his_message(
                tool_name, tool_input, transcript_path, Path(__file__).resolve().parents[3]
            )
        except Exception as exc:  # noqa: BLE001 - infrastructure stands aside; the log row says it did
            return Decision(
                State.OPEN, f"walk-after-his-message could not run: {type(exc).__name__}: {exc}"
            )
        if state == "owed":
            return Decision(State.HELD, why, item_id=item_id)
    return Decision(State.OPEN, f"work item {item_id} is at station 3", item_id=item_id)


def _stranded_note(session: str, branch: str | None = None) -> str:
    """Name items this session left open on OTHER branches. Grants nothing.

    AETHER'S CASE FOUR (2026-09-23, from his store). He opened an item on one
    branch, did the reach and the walk while it was open, then moved the work to
    its own branch -- where a fresh item opened with nothing attached and
    refused him. The old item is still open. Nothing told him his marks were
    sitting on another branch's item, and silent loss was the part that cost
    him.

    A rule that passed those marks across was proposed and deliberately NOT
    built: it rests on one case, and a rule that passes marks is a key. This is
    the step before it. It states what the store holds -- branch, the file that
    opened it, how long ago -- and changes no decision. The other item is not
    closed from here either: that would erase the only evidence the case
    happened.

    Returns "" only when nothing is open elsewhere. An unreadable store says so
    in one line instead -- the precommit check asked whether a caller could tell
    those two apart, and with both returning "" it could not. The decision
    itself never depends on this note either way.
    """
    branch = branch or current_branch()
    try:
        with _connect() as conn:
            rows = conn.execute(
                "SELECT branch, trigger, opened_at FROM work_items "
                "WHERE session = ? AND closed_at IS NULL AND branch != ? "
                "ORDER BY opened_at DESC LIMIT 3",
                (session, branch),
            ).fetchall()
    except sqlite3.Error:
        return (
            "\n  (Could not check for items left open on other branches: the store did not answer.)"
        )
    if not rows:
        return ""
    lines = [
        "",
        "ALSO OPEN, ON ANOTHER BRANCH -- told so it is not silent, and it grants nothing here:",
    ]
    for other_branch, trigger, opened_at in rows:
        minutes = int((time.time() - opened_at) / 60)
        lines.append(f"  {other_branch}: opened {minutes} min ago on {trigger}")
    lines.append("  Any search, draft or walk done while that item was open was counted there. If")
    lines.append("  this is the same work moved here, the marks did not come with it.")
    return "\n".join(lines)


def _files_written_unseen(snapshot: frozenset[str] | None) -> tuple[str, ...]:
    """Code files that changed since this item opened, which the door never saw.

    The claim this supports is deliberately small, and Sagan's is the reason:
    it does NOT make the walk-around impossible. One write gets through. What
    it does is make that write impossible to hide, which is a different and
    achievable thing, and I would rather state the smaller claim.
    """
    if snapshot is None:
        return ()
    now = dirty_code_paths()
    if now is None:
        return ()
    return tuple(sorted(now - snapshot))


def _tripwire_or(passing: Decision, session: str) -> Decision:
    """Let a decision through unless something already came in through a window."""
    existing = open_item_for_branch(session=session)
    if existing is None:
        return passing
    item_id, opened_at, snapshot = existing
    if has_bypass(item_id):
        return passing
    missing = missing_marks(item_id, opened_at)
    if not missing:
        return passing
    changed = _files_written_unseen(snapshot)
    if not changed:
        return passing
    return Decision(
        State.HELD,
        _walkaround_text(item_id, changed, list(missing)),
        item_id=item_id,
        missing=tuple(missing),
    )


def _walkaround_text(item_id: str, changed: tuple[str, ...], missing: list[str]) -> str:
    """A DIFFERENT message from a plain hold, and Tannen is why.

    Two states now need two registers. A hold says 'this has not happened
    yet'. This says 'something already changed that I never saw' -- and that
    is the more serious of the two. Collapsing them into one message teaches
    that the door has one mood, and the graver state is the one that would
    then read as routine.
    """
    shown = ", ".join(changed[:4]) + (" and others" if len(changed) > 4 else "")
    return "\n".join(
        [
            "",
            "THE BUILD FLOW DOORMAN -- something came in through a window.",
            "",
            f"Work item {item_id} is still held, and yet code files have changed that",
            "I never saw a write for. Not a refusal being ignored -- a write that",
            "never reached the door at all.",
            "",
            f"Changed since this work opened: {shown}",
            "",
            "The known route is a script: write it somewhere outside the tree, run",
            "it, and let it edit the repository. The command I get to look at holds",
            "one path and it is not in this project. Aether walked it in an hour",
            "and it is his own habit, not a hypothesis.",
            "",
            "Nothing further passes until this work is ready or the escape is taken:",
            *_bypass_lines(item_id),
            "",
            "Still owed: " + "; ".join(_PLAIN[m] for m in missing),
            "",
            "I cannot stop the first write of this shape -- a gate that fires before",
            "a command runs cannot see what the command has not done yet. What I can",
            "do is refuse to let it stay invisible, and refuse everything after it.",
        ]
    )


_MAX_ASKS_SHOWN = 3
_ASK_WORDS_CHARS = 160
_NEWEST_WORDS_SHOWN = 4


def _ago(said_at: str) -> str:
    """How long ago he said it, in plain units; the raw stamp when it cannot be read."""
    from datetime import datetime, timezone

    try:
        said = datetime.fromisoformat(said_at)
    except ValueError:
        # fail-soft: an unparseable stamp is shown as written, so the line still names when he spoke
        return said_at
    if said.tzinfo is None:
        said = said.replace(tzinfo=timezone.utc)
    minutes = max(0, int((datetime.now(timezone.utc) - said).total_seconds() // 60))
    if minutes < 90:
        return f"{minutes} min ago"
    return f"{minutes // 60} h ago"


def _his_newest_words_section(item_id: str) -> list[str]:
    """His newest words, with the command to tie this work to one of them.

    2026-12-14. His orders never became rows: a row opened only when I sorted a message as a build, by hand,
    and he removed the lock that forced the sort on 2026-10-03 because it made him wait. Nothing here
    classifies him. His words are printed as he said them, newest first, each with a short id, and
    ``work-item bind --message <id> --how "<sentence>"`` opens the row from his message and ties this work
    to it (walk-790bf877a045). It informs and never holds: the weak half is that which message my work
    answers is my judgement, which is why the sentence is stored where he and Aletheia can read it.
    """
    try:
        from divineos.core import his_asks

        newest = his_asks.newest_without_a_row(limit=_NEWEST_WORDS_SHOWN)
    except Exception:  # noqa: BLE001 - a broken store must not break the refusal text
        newest = None
    if newest is None:
        return [
            "",
            "His newest words could not be read just now, which is not the same as there being none.",
        ]
    if not newest:
        return []
    lines = [
        "",
        "What he said most recently, with no row yet (tie this work to the one it answers):",
    ]
    for words in newest:
        text = " ".join(words.his_text.split())
        if len(text) > _ASK_WORDS_CHARS:
            text = text[:_ASK_WORDS_CHARS] + " ..."
        lines.append(f'  - {_ago(words.said_at)}, his words: "{text}"')
        lines.append(
            f'      divineos work-item bind {item_id} --message {words.message_id[:8]} --how "<one sentence: how this work answers it>"'
        )
    return lines


def _his_asks_section(item_id: str) -> list[str]:
    """What he is still owed, with the exact command to tie this work to one of it.

    The middle of a line whose two ends were connected on 2026-12-09 (a build
    sort opens his row; ``work-item bind`` ties work to it). A command nobody is
    shown is a command nobody runs, and this door is the one thing that already
    reaches me at the start of every piece of work. This section only informs and
    holds nothing itself; the hold is the "his ask tied" mark, and there is no
    longer a way to stay unbound: the tie, with one sentence on how, or the counted
    bypass (Dad 2026-12-14: "If you can skip it then its not working is it?").

    Built inside its own guard: a store that raises must never take the rest of
    the refusal text with it. His own words are shown, shortened, not only my
    label for them, because the label is where a request becomes the smaller
    thing I was willing to do.
    """
    try:
        from divineos.core import andrew_request_repeats as repeats

        owed = repeats.owed()
    except Exception:  # noqa: BLE001 - a broken store must not break the refusal text
        owed = None
    if owed is None:
        return [
            "",
            "His open asks could not be read just now, which is not the same as there being none.",
        ]
    corrections = _open_corrections()
    if not owed and corrections is None:
        return [
            "",
            "His open corrections could not be read just now, which is not the same as there being none.",
        ]
    if not owed and not corrections:
        return []
    lines = [
        "",
        "What he is still waiting on (tie this work to the one it answers, and say in one sentence how):",
    ]
    if owed:
        # One number: how old his oldest open ask is. The skip that used to sit beside it, and its count, are gone
        # (Dad 2026-12-14: "If you can skip it then its not working is it?").
        lines.append(f"  His oldest open ask is {max(a.days_open for a in owed):.0f} days old.")
    for ask in owed[:_MAX_ASKS_SHOWN]:
        words = " ".join(ask.verbatim.split())
        if len(words) > _ASK_WORDS_CHARS:
            words = words[:_ASK_WORDS_CHARS] + " ..."
        lines.append(f'  - his words: "{words}"')
        lines.append(
            f'      divineos work-item bind {item_id} --request {ask.request_id} --how "<one sentence>"'
        )
    rest = len(owed) - _MAX_ASKS_SHOWN
    if rest > 0:
        lines.append(f"  and {rest} more waiting: divineos asks")
    # His corrections are the same kind of row: filed words he is waiting on a fix for. Oldest first, in his words as
    # filed and shortened, never only my label (Tannen); they used to sit in a list this door never read.
    if corrections is None:
        lines.append(
            "  His open corrections could not be read just now, which is not the same as there being none."
        )
    elif corrections:
        lines.append(f"  His open corrections, oldest first ({len(corrections)} open):")
        for corr in corrections[:_MAX_ASKS_SHOWN]:
            words = " ".join(str(corr.get("text", "")).split())
            if len(words) > _ASK_WORDS_CHARS:
                words = words[:_ASK_WORDS_CHARS] + " ..."
            lines.append(f'  - filed as: "{words}"')
            lines.append(
                f"      divineos work-item bind {item_id} --correction {corr['id']} "
                '--how "<one sentence>"'
            )
        rest = len(corrections) - _MAX_ASKS_SHOWN
        if rest > 0:
            lines.append(f"  and {rest} more open: divineos andrew-correction list")
    lines.append(
        "  A repair or a refactor ties to the ask it serves; the sentence is written in plain words that "
        "Dad, Aria and Aletheia can read, and only his own words close a row."
    )
    # NO WALLPAPER (his rule, 2026-10-04: nothing repeats in front of me unchanged; an unchanged thing may come
    # again after a while). The house's own dedup decides: this exact list, with how many times he has asked each
    # row, is shown in full when new, changed, or past its window (one hour); otherwise one pointer line. The
    # pointer carries the count and the age of the oldest, because unchanged in my frame is not resolved in his.
    # Only the full list can reach this point: an unreadable store and an empty one returned above, so neither is
    # ever hidden by the dedup.
    try:
        from divineos.core import context_dedup

        shown_in_full, _ = context_dedup.should_emit(
            "doorman_his_asks",
            "\n".join(lines),
            semantic_key=[[a.request_id, a.times_asked] for a in owed]
            + [["correction", c["id"]] for c in (corrections or [])],
        )
    except Exception:  # noqa: BLE001 - a broken dedup must show the list in full, never hide it
        shown_in_full = True
    if shown_in_full:
        return lines
    oldest = max((a.days_open for a in owed), default=0)
    pointer = (
        f"His open asks are still {len(owed)}, unchanged since I showed them in full; the oldest has been "
        f"open {oldest:.0f} days."
    )
    if corrections:
        pointer += f" His open corrections are {len(corrections)}."
    return [
        "",
        pointer + f" Tie this work to one: divineos work-item bind {item_id} --request <N> "
        '(or --correction <N>) --how "<one sentence>", or read them all: divineos asks',
    ]


def _refusal_text(
    item_id: str,
    paths: tuple[str, ...],
    missing: list[str],
    *,
    opened_now: bool,
    walked_around: tuple[str, ...] = (),
) -> str:
    """Plain sentences. Never a bare station number.

    Aether's constraint, and the reason is the reader: whoever meets this
    message is tired and has spent six months being talked past. 'no draft
    written yet' is a thing a person can picture. 'station 1 MISSING' is not.
    """
    if walked_around:
        return _walkaround_text(item_id, walked_around, missing)
    head = (
        # Says WHY it is asking, so a session-scoped item does not read as the
        # door having forgotten -- Norman, on a design everyone gets wrong
        # being the design's fault.
        f"The last piece of work on this branch has landed, so this edit begins a "
        f"new one and I have opened work item {item_id} for it."
        if opened_now
        else f"Work item {item_id} is open, and it is not ready to be built yet."
    )
    shown = ", ".join(paths[:3]) + (" and others" if len(paths) > 3 else "")
    lines = [
        "",
        "THE BUILD FLOW DOORMAN -- the front of the flow, which used to run on memory.",
        "",
        head,
        f"About to write: {shown}",
        "",
        "What has not happened yet:",
    ]
    for name in missing:
        lines.append(f"  - {_PLAIN[name]}")
        lines.append(f"      {_HOW[name]}")
    lines += _his_newest_words_section(item_id)
    lines += _his_asks_section(item_id)
    lines += [
        "",
        "docs/build_flow.md is the nine stations. The building is station 3; these",
        "come before it, and this is the first thing in the house that makes that",
        "true rather than remembered.",
        "",
        # WAS "or Andrew is standing there". The sign invited the exact fault:
        # four bypasses on 2026-09-22 gave his presence as the reason and he had
        # said yes to none of them. Presence is not permission (his_words.py).
        "If this genuinely has to go through now -- the doorman itself is broken --",
        "the escape is honest and counted, and it asks him first:",
        *_bypass_lines(item_id),
        "",
        # Dad 2026-11-17: a full walk on a file that was only an exit was ceremony, and the sign was why: two named
        # reasons left no room for judgement. A third is named, and the door checks it from facts, not from my word.
        "A third honest reason, for an edit that does nothing: removing ONE hook registration from",
        ".claude/settings.json whose script, at its base state on origin/main, has no line but blanks,",
        "comments, exit 0 and the _lib.sh source idiom, with the script unchanged in this work and no other",
        "code naming it. The door checks all of that itself and passes it as a counted bypass; anything",
        "else walks as before.",
        "",
        "MINE, and here is why. I have watched us build a thing, announce it, and",
        "never call it again -- a store built for one of his oldest complaints that",
        "has never held a row. Anything that must be remembered will not be. So this",
        "does not ask me to start properly; it refuses to let me start any other way,",
        "and being refused is what opens the work.",
    ]
    return "\n".join(lines)


def _latest_open_item() -> tuple[str, float, frozenset[str] | None] | None:
    """The newest open item on this branch in ANY session."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT item_id, opened_at, opened_dirty FROM work_items "
            "WHERE branch = ? AND closed_at IS NULL ORDER BY opened_at DESC LIMIT 1",
            (current_branch(),),
        ).fetchone()
    if not row:
        return None
    try:
        snapshot: frozenset[str] | None = frozenset(json.loads(row[2])) if row[2] else None
    except (ValueError, TypeError):
        snapshot = None
    return (row[0], row[1], snapshot)


def render_status(session: str = "") -> str:
    # Falls back across sessions on purpose: this is the human-facing view and
    # the command line has no session of its own. A status that could not see
    # the item the hook just opened would be a report about a different world.
    item = open_item_for_branch(session=session) or _latest_open_item()
    if item is None:
        return f"No open work item on {current_branch()}. The next code edit opens one."
    item_id, opened_at, snapshot = item
    missing = missing_marks(item_id, opened_at)
    age = int((time.time() - opened_at) / 60)
    lines = [f"{item_id} on {current_branch()}, opened {age} min ago"]
    if missing is None:
        lines.append("  marks: COULD NOT CHECK -- the stores did not read")
        return "\n".join(lines)
    for name in REQUIRED_BEFORE_BUILD:
        lines.append(f"  [{'x' if name not in missing else ' '}] {name}")
    unseen = _files_written_unseen(snapshot) if missing else ()
    if unseen:
        lines.append(f"  WALKED AROUND -- {len(unseen)} code file(s) changed with no write seen")
    lines.append("  ready to build" if not missing else "  HELD")
    return "\n".join(lines)


def gate_from_stdin(raw: str) -> Decision:
    """Entry point for the hook. Malformed input must not hold the tool call.

    A gate that refuses on its own parse errors teaches that it is noise, and
    a gate read as noise is a gate that gets removed.
    """
    try:
        payload = json.loads(raw)
    except (ValueError, TypeError):
        return Decision(State.OPEN, "hook input did not parse; standing aside")
    if os.environ.get("WORK_ITEM_DOORMAN_OFF"):
        return Decision(State.OPEN, "doorman disabled by environment")
    tool_name = payload.get("tool_name") or ""
    tool_input = payload.get("tool_input") or {}
    try:
        # FIRST, before decide() can fail: the liveness row (walk-ef0a5826cba2, Aether's thin spot).
        from divineos.core import root_cause_before_fix as _rc_first

        _rc_first.liveness_started(
            tool_name, _rc_first.seat_of(Path(__file__).resolve().parents[3])
        )
    except Exception:  # noqa: BLE001 - writing the row must never be the thing that stops the door
        pass
    decision = decide(
        tool_name,
        tool_input,
        session=str(payload.get("session_id") or ""),
        transcript_path=str(payload.get("transcript_path") or ""),
    )
    # NO FIX WITHOUT A ROOT CAUSE (Dad 2026-11-10; walk-ef0a5826cba2). A refusal of a build-flow step IS the failure
    # fact, written here at the moment of refusal and tied to the file; a decision edit to a file with an open fact is
    # held until a root-cause record cites something read after it. Infrastructure failure stands aside and says so.
    try:
        from divineos.core import root_cause_before_fix as rc

        root = Path(__file__).resolve().parents[3]
        seat = rc.seat_of(root)
        if decision.state is State.HELD:
            for path, before, after in rc._edits_of(tool_name, tool_input):
                rel = rc._relative_house_path(path, root)
                if rel and rc.decision_delta(before, after):
                    rc.record_failure("build-flow-refusal", rel, seat)
        elif decision.state is State.OPEN:
            state, why = rc.check_edit(tool_name, tool_input, root, seat)
            if state == "owed":
                return Decision(State.HELD, why)
    except Exception as exc:  # noqa: BLE001 - the door stands aside on its own failure and says so
        return Decision(State.OPEN, f"root-cause door could not run: {type(exc).__name__}: {exc}")
    return decision
