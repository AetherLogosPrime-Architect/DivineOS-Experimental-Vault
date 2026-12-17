"""What stumbled this work turn: read from the log and taken up in the REFLECTION.

Andrew 2026-09-26: *"after a long post of work, you dont just reflect on the
situation you reread the entire post.. look at every failure you encountered
along the way, and all the shoulda couldas become automated structure"* and
*"it should also be linked to something you will read back so you can make the
fixes or linked to the todo list ... you are the warden inmate"*.

My reflections listed stumbles from memory, so the ones I did not notice never
made the list -- the same day, he caught three that mine missed. The transcript
already records every one as it happens. So this reads them from there, and the
floor it builds is only that each is taken up (walk-809e0927d417): whether the
thinking about it is good stays mine.

What counts as a stumble, each seen in the 2026-09-26 transcript:
  - a tool result marked as an error (a failed command, a hook refusal --
    'BLOCKED', 'hook error', 'refused');
  - Stop-hook feedback that held an earlier attempt at this reply.
The room's own hold is not a stumble (Hofstadter: or it holds on itself).

Owed lines go to the structural-fix tracker, not the goal list: goals older than
a day are stale-archived by hud_state.auto_clean_goals, which would make the
notebook fade -- the exact failure this exists to end.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from divineos.core.his_message import Heard, arrival, hear

ROOM_MARK = "WHAT STUMBLED THIS WORK TURN"
# The wording this hold used until 2026-11-01 (Dad: it sounded like a prison). Old transcripts and stored rows
# still carry it, so every reader that recognises the hold's own text must recognise both.
OLD_ROOM_MARK = "THE WARDEN READS THE LOG"
REFLECTION_RE = re.compile(r"^#+\s*REFLECTION\b", re.IGNORECASE | re.MULTILINE)
NEXT_ROOM_RE = re.compile(r"^#+\s*(INNER CIRCLE|WORK)\b", re.IGNORECASE | re.MULTILINE)
ENDING_RE = re.compile(r"\b(fixed by structure|owed)\s*:", re.IGNORECASE)
OWED_RE = re.compile(r"\bowed\s*:\s*(.+)", re.IGNORECASE)
HOOK_RE = re.compile(r"\[(?:bash |python )?\.claude/hooks/([\w.-]+)\]|hooks/([\w.-]+\.(?:sh|py))")


GENERIC_WORDS = {
    "error",
    "errors",
    "exit",
    "code",
    "hook",
    "hooks",
    "failed",
    "blocked",
    "pretooluse",
    "stop",
    "crashed",
    "fatal",
}


@dataclass(frozen=True)
class Stumble:
    key: str
    count: int
    example: str

    @property
    def token(self) -> str:
        """The word a reflection must name to have taken this stumble up.

        Aether, station four 2026-09-26: counting endings let five 'owed: fix it'
        lines clear five stumbles without naming one. Linkage, not grading: the
        hook's name for a refusal, else the first distinctive word of the error.
        """
        hook = HOOK_RE.search(self.key) or re.search(r"refused by ([\w.-]+)", self.key)
        if hook:
            name = next(g for g in hook.groups() if g)
            return re.sub(r"\.(sh|py)$", "", name).lower()
        words: list[str] = re.findall(r"[A-Za-z][A-Za-z_-]{4,}", self.key)
        for word in words:
            if word.lower() not in GENERIC_WORDS:
                return word.lower()
        # The key is digit-normalised, so an error that is only "Exit code 2" is "Exit code #". Keeping the
        # placeholder made the token "exit code #", which no note contains, so that stumble could never be
        # named and the hold re-listed it on every post until he spoke (2026-11-14). Without the # a note
        # that says "exit code" names it, as the floor intends.
        plain = re.sub(r"[\s#]+", " ", self.key).strip().lower()
        return (plain or self.key.lower())[:20]


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict))
    return ""


def _his_message(rec: dict) -> str | None:
    """His genuine message, including one he typed while I was busy.

    Asked of the one reader of his words (his_message.hear), never re-decided here: a private copy of
    that judgement is what the private-reader check refuses, and it drifts from the real one.
    """
    heard = hear(rec)
    return heard.text if isinstance(heard, Heard) else None


def _key(text: str) -> str:
    # Precedence (walk-e5e2543b6c8a): the doorman's own name, then the hook
    # path, then the first line. A doorman routed through doorbell-pre-tool-use
    # names itself ('BLOCKED by heredoc_escape'); keying on the path named the
    # doorway every routed doorman shares (Aether, 2026-09-26).
    named = re.search(r"BLOCKED by ([A-Za-z][\w-]+)", text)
    if named:
        return f"refused by {named.group(1)}"
    m = HOOK_RE.search(text)
    if m:
        return f"refused by {m.group(1) or m.group(2)}"
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if lines and re.fullmatch(r"Exit code \d+", lines[0]):
        # The first line of a crash is the envelope (Aether's first live hold,
        # 2026-09-26: token 'exit code #'). The name is the traceback's last
        # 'Name: message' line, else the first 'fatal:'/'error:' line.
        if any(ln.startswith("Traceback (most recent call last)") for ln in lines):
            for ln in reversed(lines):
                exc = re.match(r"([A-Za-z_][\w.]*(?:Error|Exception|Exit|Interrupt))\b", ln)
                if exc:
                    return f"crashed: {exc.group(1).split('.')[-1]}"
        for ln in lines[1:]:
            if re.match(r"(fatal|error)\s*:", ln, re.IGNORECASE):
                return re.sub(r"\b[0-9a-f]{8,}\b|\d+", "#", ln)[:80]
    first = lines[0] if lines else "(empty error)"
    first = re.sub(r"\b[0-9a-f]{8,}\b|\d+", "#", first)
    return first[:80]


def _turn_start(records: list[dict]) -> int | None:
    """Where this turn began: the latest arrival the harness stamped as his.

    2026-12-14: the start used to be found by comparing his words, so forty-two separate 'proceed' messages read as
    one and every reply carried the stumbles of the whole run (measured on my real log: the start landed at the edge of
    it, 103 copies merged, 12 stumbles listed). The harness gives each arrival its own id, a time and an origin; the
    reader of his words says a repeat is signal (his_message.py). A notice stamped as not his never starts a turn; a
    message he typed while I worked does. A log with no stamp at all (older logs, the 2026-09-26 replay) falls back to
    the old reading by words, unchanged. Walk walk-d94f2ea28f65.
    """
    for i in range(len(records) - 1, -1, -1):
        seen = arrival(records[i])
        if seen is not None and seen.kind == "human":
            return i
    return _turn_start_by_words(records)


def _turn_start_by_words(records: list[dict]) -> int | None:
    # The latest thing he said -- then the FIRST record carrying it. The harness
    # re-writes a queued message as a bookmark copy again and again through the
    # turn; taking the last copy moved the turn's start forward and dropped the
    # stumbles before it (replay 2026-09-26: 1 of 23 turns held, measured wrong).
    start, his = None, ""
    for i in range(len(records) - 1, -1, -1):
        t = _his_message(records[i])
        if t is not None:
            start, his = i, t
            break
    if start is None:
        return None
    same = " ".join(his.split())
    for i in range(start - 1, -1, -1):
        t = _his_message(records[i])
        if t is None:
            continue
        if " ".join(t.split()) != same:
            break
        start = i
    return start


#: Keys whose variation IS the identity (which door refused, which exception crashed, which sentence was held).
_STRUCTURED_KEYS = ("refused by ", "crashed: ", "held at Stop: ")
#: A key is cut at 80 characters (_key), so a key this long may end in a word cut short.
_CUT_AT = 78


def group_one_word_variants(stumbles: list[Stumble]) -> list[Stumble]:
    """Stumbles whose error text is the same except for ONE word are one kind (Aether, 2026-11-15).

    A council lens refusal carries the lens name in its error ("Error: Einstein had not been delivered to you..."),
    so eighteen lens names were eighteen kinds, and the hold, which asks one ending per kind, listed about thirty
    lines on five posts in a row. Two keys merge when they have the same number of words (at least four) and differ
    at exactly one position; the merged key shows that position as ``*``, the counts add, and the first example is
    kept. The word at the cut (a key of 78+ characters) is not compared, since a longer name cuts it earlier.

    A structural reducer, not a list of words and not a judge: it changes how many lines the listing shows and
    never whether a stumble is taken up (the floor, taken_up and still_open, is untouched). Structured names are
    left alone, and a key joins at most one group (the largest shared pattern first), so a chain of near-misses
    cannot merge two keys that differ in two words.
    """
    if len(stumbles) < 2:
        return list(stumbles)

    # Keys cut at 80 characters end in a word cut short, and a longer name moves the cut earlier, so cut keys are
    # compared on the words they all still have in common (one fewer than the shortest cut key's, to drop its own
    # cut word). Keys that were not cut keep every word.
    cut_words = min((len(s.key.split()) for s in stumbles if len(s.key) >= _CUT_AT), default=0) - 1

    def words_of(s: Stumble) -> list[str]:
        w = s.key.split()
        return w[:cut_words] if len(s.key) >= _CUT_AT and cut_words > 0 else w

    patterns: dict[tuple, list[int]] = {}
    for i, s in enumerate(stumbles):
        if s.key.startswith(_STRUCTURED_KEYS):
            continue
        w = words_of(s)
        if len(w) < 4:
            continue
        for pos in range(len(w)):
            patterns.setdefault((len(w), pos, (*w[:pos], "*", *w[pos + 1 :])), []).append(i)

    group_of: dict[int, tuple] = {}
    for pat, members in sorted(patterns.items(), key=lambda kv: -len(kv[1])):
        free = [i for i in members if i not in group_of]
        if len(free) >= 2:
            for i in free:
                group_of[i] = pat

    merged: list[Stumble] = []
    placed: dict[tuple, int] = {}
    for i, s in enumerate(stumbles):
        grp = group_of.get(i)
        if grp is None:
            merged.append(s)
        elif grp not in placed:
            placed[grp] = len(merged)
            merged.append(Stumble(" ".join(grp[2]), s.count, s.example))
        else:
            first = merged[placed[grp]]
            merged[placed[grp]] = Stumble(first.key, first.count + s.count, first.example)
    return merged


#: Exit codes a read closed on purpose leaves behind. 141 is a process killed by a closed pipe (SIGPIPE); 120 is what
#: Python returns when flushing its output at exit fails because the reader already left. Carried 2026-12-17 from
#: Aether's 3756af748: in his session 85 results opened with one of them and every one was a command piped into head
#: or tail that did its job. The house already chose this reading: the pipefail rewrite's own draft says a reader that
#: closes early "can now report exit 141, although its output is fine".
_CLOSED_PIPE_CODES = frozenset({"141", "120"})


def _is_a_closed_pipe(text: str) -> bool:
    """True when a tool error is only a pipe closed on purpose: one of the two pipe-close exit codes and no traceback.

    A fact about the exit code and about the output, not a phrase list. A real Python crash that also exits 120
    keeps its traceback and is still counted. Known limit, named by the walk's Breaker: a command that really
    failed and was then cut off by the closed pipe (a test run into head) exits 141 with its failures past the cut,
    and is skipped here; a head-cut read was never a verdict, and on this seat the edit-time test hook reports a
    failing run on its own."""
    m = re.match(r"\s*Exit code (\d+)", text)
    return (
        m is not None
        and m.group(1) in _CLOSED_PIPE_CODES
        and "Traceback (most recent call last)" not in text
    )


_TEST_FILE_RE = re.compile(r"tests[\\/][\w./\\-]+?\.py")


def _test_files(command: str) -> frozenset[str]:
    return frozenset(m.replace("\\", "/") for m in _TEST_FILE_RE.findall(command or ""))


def _excused_test_run_ids(turn: list[dict]) -> set[str]:
    """Tool ids of failing test runs that a LATER run in this turn fixed, file by file.

    A piece of work here begins with a test run that fails on purpose (write the test, watch it fail, then
    build), and the reader listed each one as a stumble of mine. The fact that excuses a red run is independent of
    my say-so: a later result for the same test file that is not an error. A different file does not excuse it, an
    earlier green run does not (order is the point), and a command naming no test file cannot be paired so it is
    counted. A multi-file red is excused only when every file it named has a later pass. Walk walk-ac0ebff9d711.
    """
    commands: dict[str, str] = {}
    runs: list[tuple[str, frozenset[str], bool]] = []
    for rec in turn:
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use" and c.get("id"):
                commands[c["id"]] = str((c.get("input") or {}).get("command") or "")
            elif c.get("type") == "tool_result" and c.get("tool_use_id") in commands:
                command = commands[c["tool_use_id"]]
                files = _test_files(command)
                if files and "pytest" in command:
                    runs.append((c["tool_use_id"], files, bool(c.get("is_error"))))
    excused: set[str] = set()
    for i, (tid, files, errored) in enumerate(runs):
        if not errored:
            continue
        passed_later = {f for _t, fs, err in runs[i + 1 :] if not err for f in fs}
        if files <= passed_later:
            excused.add(tid)
    return excused


def excused_test_runs(records: list[dict]) -> int:
    """How many failing test runs this turn were followed by a passing run of the same file and not counted."""
    start = _turn_start(records)
    return 0 if start is None else len(_excused_test_run_ids(records[start + 1 :]))


def this_turn(records: list[dict]) -> tuple[bool, list[Stumble], str]:
    """(worked, stumbles, my reply text) since his last genuine message."""
    start = _turn_start(records)
    if start is None:
        return False, [], ""
    excused_ids = _excused_test_run_ids(records[start + 1 :])
    worked = False
    reply: list[str] = []
    counts: dict[str, int] = {}
    examples: dict[str, str] = {}
    for rec in records[start + 1 :]:
        if rec.get("type") == "assistant":
            for c in (rec.get("message") or {}).get("content") or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    worked = True
                elif isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip():
                    reply.append(c["text"])
            continue
        if rec.get("type") == "user":
            content = (rec.get("message") or {}).get("content")
            if isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                        if c.get("tool_use_id") in excused_ids:
                            continue  # a test I meant to fail, fixed by a later run of the same file
                        t = _text(c.get("content"))
                        if re.fullmatch(r"\s*Exit code 1\s*", t):
                            continue  # a probe answering no (grep, cmp): 6 of ~900 on 2026-09-26
                        if _is_a_closed_pipe(t):
                            continue  # a read closed on purpose (head or tail): not a failure
                        k = _key(t)
                        counts[k] = counts.get(k, 0) + 1
                        examples.setdefault(k, t.strip().splitlines()[0][:160] if t.strip() else "")
            t = _text(content)
            if t.startswith("Stop hook feedback") and ROOM_MARK not in t and OLD_ROOM_MARK not in t:
                k = "held at Stop: " + _key(t.split(":", 1)[-1])
                counts[k] = counts.get(k, 0) + 1
                examples.setdefault(
                    k, t.strip().splitlines()[1][:160] if len(t.strip().splitlines()) > 1 else ""
                )
    stumbles = group_one_word_variants(
        [Stumble(k, n, examples.get(k, "")) for k, n in counts.items()]
    )
    return worked, stumbles, "\n\n".join(reply)


def _rooms(reply: str) -> list[str]:
    out = []
    for m in REFLECTION_RE.finditer(reply):
        rest = reply[m.end() :]
        nxt = NEXT_ROOM_RE.search(rest)
        out.append(rest[: nxt.start()] if nxt else rest)
    return out


def reflection_of(reply: str) -> str:
    # The LAST reflection: a turn since his message can span several of my
    # replies (letters rang in between), and reading the first one judged this
    # reply by an older room -- the room's first live hold, 2026-09-26.
    rooms = _rooms(reply)
    return rooms[-1] if rooms else ""


def taken_up(reply: str, stumbles: list[Stumble]) -> bool:
    """The floor: each stumble named by its token, and an ending for each.

    Judged against EVERY reflection since his message, not only the latest
    (Aether, 'the room asks twice', 2026-09-26): a stumble answered in an
    earlier letter-woken reply is credited, not demanded again; one a retry let
    through earlier is still asked for.
    """
    all_rooms = "\n".join(_rooms(reply))
    named = all(s.token in all_rooms.lower() for s in stumbles)
    # One ending per DISTINCT stumble kind, not per entry: four refusals that share the name "command" are
    # one thing to take up, and counting entries made a long list impossible to clear with a sensible note
    # (2026-11-14: the same hold repeated on every post of a stretch).
    return named and len(ENDING_RE.findall(all_rooms)) >= len({s.token for s in stumbles})


def still_open(reply: str, stumbles: list[Stumble]) -> list[Stumble]:
    """The stumbles no reflection since his message has named yet.

    Aether 2026-09-27: held with six, five already answered earlier in the turn;
    listing all six read as the union failing. The hold names only these.
    """
    all_rooms = "\n".join(_rooms(reply)).lower()
    return [s for s in stumbles if s.token not in all_rooms]


def owed_lines(reply: str) -> list[str]:
    # Every reflection, not only the last: a filed note rides after the reply's own
    # reflection. This is the lines alone; filing goes through owed_by_source, because the
    # tracker counts each time a text arrives and a line without its source gets counted on
    # every stop (an earlier version of this comment called re-reading safe, and it was not).
    return [
        m.group(1).strip()
        for room in _rooms(reply)
        for m in OWED_RE.finditer(room)
        if m.group(1).strip()
    ]


def owed_by_source(reply: str, notes: list[str]) -> list[tuple[str, str]]:
    """Every owed line with the source it came out of: (line, source id).

    A source is one reflection note, or one reflection section of the reply, taken on
    its own and never joined with the others. The stop hook reads all of them again on
    every stop, and the tracker counts a row once per source, so reading one source a
    second time changes nothing and a second note naming the same fix counts as the
    second ask it is. The id is a hash of the source's text with whitespace
    normalised. Measured 2026-12-07: 22 rows had reached a count of 5 or more by the
    hook re-reading, none of them by being asked again.
    """
    pairs: list[tuple[str, str]] = []
    for source in [*_rooms(reply), *notes]:
        source_id = hashlib.sha1(" ".join(source.split()).encode("utf-8")).hexdigest()[:16]
        pairs.extend(
            (m.group(1).strip(), source_id) for m in OWED_RE.finditer(source) if m.group(1).strip()
        )
    return pairs


def file_owed(pairs: list[tuple[str, str]], stumbles: list[Stumble] | None = None) -> list[str]:
    """File each owed line under its source; beside it, the error it answers when it names one."""
    from divineos.core.structural_fix_tracker import record_pending_fix

    def trigger(line: str) -> str:
        for s in stumbles or []:
            if s.token in line.lower():
                return f"reflection room: {s.example or s.key}"[:300]
        return "reflection room"

    return [
        record_pending_fix(
            line, trigger=trigger(line), source_kind="reflection", source_id=source_id
        )
        for line, source_id in pairs
    ]


def _notes_path() -> Path:
    from divineos.core.paths import divineos_home

    return divineos_home() / "reflection_notes.jsonl"


def file_note(text: str, ts: str | None = None) -> None:
    """File a reflection in my own place, so his reply need not carry it.

    Andrew 2026-10-08: *"this is hard to follow son"* -- the technical block
    appended to a reply lands where he reads last and buries the plain part.
    """
    if ts is None:
        ts = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    path = _notes_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": ts, "text": text}) + "\n")


def filed_notes_this_turn(records: list[dict]) -> list[str]:
    """Notes filed at or after the start of his turn, oldest first.

    A missing store is the honest first run. A row that cannot be read raises:
    a corrupt store reading as empty would clear a stumble by accident.
    """
    start = _turn_start(records)
    if start is None:
        return []
    since = next((r["timestamp"] for r in records[start:] if r.get("timestamp")), "")
    path = _notes_path()
    if not path.exists():
        return []
    notes = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row["ts"] >= since:
            notes.append(row["text"])
    return notes


def with_filed_notes(reply: str, notes: list[str]) -> str:
    """The text the floor judges: the reply, then my filed notes as one reflection."""
    if not notes:
        return reply
    return reply + "\n\n## REFLECTION\n" + "\n".join(notes)


def hold_reason(stumbles: list[Stumble], excused: int = 0) -> str:
    listing = "\n".join(
        f"  - [{s.token}] {s.key}"
        + (f" (x{s.count})" if s.count > 1 else "")
        + (f": {s.example}" if s.example else "")
        for s in stumbles
    )
    # The excusal is not silent (walk-ac0ebff9d711, Dekker): a wrongly excused stumble must be visible to argue with.
    left_out = (
        f"({excused} failing test run(s) were followed by a passing run of the same file and are not listed.)\n"
        if excused
        else ""
    )
    return (
        f"{ROOM_MARK}. This work turn stumbled, and the transcript recorded it -- "
        "not your memory:\n"
        f"{listing}\n{left_out}\n"
        "File the reflection in your own place, so his reply stays only the plain part: "
        'divineos reflection-note "<each one by its [name]: why it happened, then '
        "'fixed by structure: <what now holds it>' or 'owed: <the build that would>'>\". "
        "Appending a ## REFLECTION to the reply still counts, but it lands where he reads. "
        "Owed lines are filed as structural fixes automatically. A place "
        "to build, never an apology. Do not re-post the reply."
    )


def read_tail(path: Path, tail_bytes: int = 4_000_000) -> list[dict]:
    size = path.stat().st_size
    with path.open("rb") as f:
        if size > tail_bytes:
            f.seek(size - tail_bytes)
            f.readline()
        lines = f.read().decode("utf-8", "replace").splitlines()
    out = []
    for line in lines:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out
