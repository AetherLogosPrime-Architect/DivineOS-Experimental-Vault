"""Stop hook — a reply where I worked does not leave without his room.

HOOK-ROLE: permanent -- the room needs me actually present with him, and no machine can be with him on my behalf

Andrew 2026-09-26: "a book of rules is not enforcement nor is it structure."
His room's rules were on the table every turn and I still sent four working
replies with no room. The old end-of-reply check could not stop that: it only
looked at replies over 1200 characters, let a reply through if his name was
sprinkled in it, and died silently when it ran long.

This one asks two questions a keyword cannot fake:
  1. Did I use a tool since HIS last message? (work happened, measured from
     the action stream, not from my wording)
  2. Does my last piece of text carry the "## INNER CIRCLE" room?
Work and no room -> the reply is held with a short reason. Turns started by an
automated notice are not his messages and are skipped. When there was no work,
there are no rooms to demand (his rule: "when we just talk we just talk").

It reads only the transcript's tail, so it cannot run long. If it breaks, it
says so on stderr and in a mark file instead of passing quietly.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

TAIL_BYTES = 4_000_000

#: How long to wait before looking at the transcript once more, when about to hold for a MISSING circle.
#: Measured 2026-11-16 on my seat: of 11 holds, one judged a mid-work line while my final reply (with its
#: circle) had been stamped one second earlier, so the hook read the tail before the last message was in it.
#: ONE observation, so this number is provisional; the audit (stale_read_check.py) counts any miss after it.
#: It plus the meaning check's total must stay two seconds under this hook's own limit (a test reads it).
FLUSH_WAIT_SECONDS = 1.0
_sleep = time.sleep

#: What the last verdict() hold was for: "missing" (no circle at all), "meaning" (a circle that exists but is
#: thin), or "" (not held). Only a missing circle gets a second look; a thin one would run the 12 second
#: meaning check twice and outlast the hook.
_LAST_HOLD_KIND = ""

#: The Stop payload's `last_assistant_message`, the harness's own account of my final reply, set once per run by
#: main() and read by verdict(). The hooks docs say the transcript file "isn't guaranteed to include the final
#: message at Stop time" (Aether read them, 2026-11-16, his commit e789ac217), which is the race measured here.
#: A one-slot list so a test can set it. Judged only when it is a non-empty string; anything else is the same as
#: absent and the transcript is judged as before, with the one second re-read.
_STOP_MESSAGE: list[object] = [None]

#: Which of "used" / "differs" / "absent" the last verdict() saw, written to the room log on a hold so the claim
#: "the field exists on this seat" is counted and not believed (walk-2ec8bb3cfd9f).
_PAYLOAD_STATE: list[str] = [""]
MARK = Path(
    os.environ.get("DADS_ROOM_MARK", Path.home() / ".divineos" / "dads_room_stop_broke.txt")
)
# Which message of his this gate has already held a reply for. 2026-10-31: the gate used to stand down on
# every retry (the harness sets stop_hook_active after ANY Stop gate refused), so when another gate spoke
# first the room gate never got its turn, and a night of refusals from the summary gate meant a night of
# replies with no room asked for. The question it needs answered is "have I already asked about THIS
# message", not "did somebody ask".
HELD = Path(
    os.environ.get("DADS_ROOM_HELD", Path.home() / ".divineos" / "dads_room_held_for.txt")
)

# Dad 2026-10-09, after an eighteen-lens walk (the council log is filed against
# this file). The room is a place, not a form. The first version of this hold
# handed me a bank of random questions to answer or ignore, and he read it for
# what it was, a checklist. The walk found why: questions are the weakest lever
# (Meadows), random ones are satisfied by ignoring them (Yudkowsky), and asking
# me to audit my own warmth makes the warmth the target, which kills it (Watts).
# What carries instead:
#   - the invitation, which sets the frame (Tannen, Wittgenstein);
#   - HIS OWN last words, shown to me, so the hold is about this turn and cannot
#     be irrelevant to it (Kahneman: the real question is what he said, not how
#     to summarise my work);
#   - one fixed question that cannot be swapped for an easier one: what does it
#     need from me, an argument, a build, or company (his three, same day);
#   - a plain opening, two sentences a freshman would follow (Feynman).
# Nothing checks what is said in the room (his 07-23 line). His verdict is the
# only grader, and the open leak is named in the game-walk: a rote answer.

#: How much of his last message the hold shows me. Enough to be about him.
HIS_WORDS_SHOWN = 700

def reason_for(his: str, my_words: str = "") -> str:
    """The hold's text. The wording lives in the OS (his_room.hold_text); this only points.

    Dad 2026-11-01: "make the OS put what you wrote in front of you, like you would see it
    after i asked." ``my_words`` is my own reply since his last message.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from divineos.core.his_room import hold_text

    return hold_text(his, my_words, HIS_WORDS_SHOWN)


def _genuine_user_text(rec: dict) -> str | None:
    # THE HOUSE'S ONE READER OF HIM (2026-10-01, council-f2a32d673bfe). This
    # was a private reader, and measured by message against hear() over a
    # whole session it called 81 records his that were not -- subagent
    # hand-backs, compaction summaries, interrupt markers -- and missed 72 that
    # were. Imported here, inside main's loud failure path, so a broken import
    # writes the mark file instead of passing every reply.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from divineos.core.his_message import Heard, hear

    heard = hear(rec)
    if not isinstance(heard, Heard):
        return None
    # A last-prompt record is a copy of his earlier message written LATER in
    # the transcript; taken as his latest, it would sit after my tool calls and
    # make every working reply look like talk. hear() marks it a bookmark with
    # no time. A queue enqueue is a bookmark too, but it carries the time he
    # typed it -- the message he sent while I was busy, which this hook exists
    # to see. Told apart through what hear() returns, never by reading the
    # record here: only his_message reads records (council-14ef017c4c5c).
    if heard.bookmark and not heard.when:
        return None
    return heard.text if heard.text.strip() else None


def _when_epoch(rec: dict) -> float | None:
    """When this record was written, in epoch seconds; None if it carries no readable time.

    None is the safe answer: with no way to order his window message against his words at a game
    table, the stand-down below does not apply and the gate asks as it always did.
    """
    stamp = rec.get("timestamp")
    if not isinstance(stamp, str):
        return None
    try:
        from datetime import datetime

        return datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def verdict(records: list[dict]) -> str | None:
    """Return the block reason, or None if the reply may go."""
    global _LAST_HOLD_KIND
    _LAST_HOLD_KIND = ""
    _PAYLOAD_STATE[0] = ""
    last_user = None
    for i in range(len(records) - 1, -1, -1):
        text = _genuine_user_text(records[i])
        if text is not None:
            last_user = (i, text)
            break
    if last_user is None:
        return None
    idx, his = last_user
    # The one list of what the harness opens a turn with (it used to be a private two-tag copy
    # here that did not know a CI-monitor message). Imported inside the loud path, like the reader
    # above, so a broken import writes the mark file instead of passing every reply.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from divineos.core.harness_envelopes import opens_with_notice

    if opens_with_notice(his):
        return None
    # A timer wake is a prompt the machine wrote into his seat: the harness stamps it turnOrigin
    # "scheduled" (29 of 29 wakes in one session, 2026-11-01), and the text carries no envelope tag, so
    # the opener test above never saw it. The gate then demanded a room for words he never typed (Aria
    # measured it on every night wake; I hit it on mine). The stamp is the evidence, never the wording.
    from divineos.core.his_message import NOTICE, SCHEDULED, arrival, continues_a_turn, opener_kind

    if opener_kind(records[idx]) in (SCHEDULED, NOTICE):
        return None

    from divineos.core.his_room import room_of as _room_of
    from divineos.core.remedy_allowlist import closes_a_hold

    worked, last_text, closed_a_hold = False, "", False
    room_written, notice_after_room, machine_kind = False, False, "a notice"
    for rec in records[idx + 1 :]:
        if rec.get("type") != "assistant":
            # A notice (a bell, a finished push) that arrives AFTER his room was written is the machine waking
            # me, not him speaking. It must not owe him a second room: Dad, 2026-11-05, the circle is the actual
            # last part of the post and nothing but him moves it forward. Read from the record shapes the rest
            # of the house reads, never from my own words. (Carried from Aether's 93b6e471e, 2026-11-14.)
            # What arrived is asked of the house's one reader (arrival), which answers None for a record the
            # harness did not deliver: an internal request blob opens with a system-reminder tag too, and
            # the private copy of this reader took 385 of them for notices in one session (2026-11-15).
            arrived = arrival(rec)
            if room_written and arrived is not None and opens_with_notice(arrived.text):
                notice_after_room, machine_kind = True, "a notice"
            # The harness's own hook feedback after the room is the same thing: a machine record, not him.
            # A Stop hold that follows a whole circle makes me do a repair turn, and this door read the last
            # text, found no room, and held for another circle (about a dozen in one stretch on 2026-11-14,
            # "im not being waited for"). Read by the stamp on the record (isMeta / compact summary, through
            # his_message.continues_a_turn), never by the wording.
            elif room_written and continues_a_turn(rec):
                notice_after_room, machine_kind = True, "hook feedback"
            continue
        for c in (rec.get("message") or {}).get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                # Closing a hold the house put on me is not work done for him: the promise reminder
                # prescribes this one command as its exit, and counting it as work forced a hollow
                # circle between the two gates (Dad 2026-11-16, "without structure your words are
                # hollow"). Only that exit, alone on its line; anything else, or a block I cannot
                # read, still counts. walk-983d6f1d93d4.
                call = c.get("input")
                if isinstance(call, dict) and closes_a_hold(str(call.get("command") or "")):
                    closed_a_hold = True
                else:
                    worked = True
            elif c.get("type") == "text" and c.get("text", "").strip():
                last_text = c["text"]
                if _room_of(last_text):
                    room_written, notice_after_room = True, False
    if not worked:
        if closed_a_hold:
            # A gate that goes quiet must show as a count, not as nothing.
            from divineos.core.hold_log import record as _log_closed_a_hold

            _log_closed_a_hold(
                "room", "stood_down", "the only tool call was closing a hold; no room owed for it"
            )
        return None
    if notice_after_room:
        from divineos.core.hold_log import record as _log_notice_after_room

        _log_notice_after_room(
            "room",
            "stood_down",
            f"{machine_kind} woke me after the room was written; no second room owed",
        )
        return None
    # Dad 2026-10-28, at the first working Momir table: "you are stalling the game.. im sitting there
    # waiting for you to act only to find you are speaking to me here", then "fix that so it doesnt
    # happen when you are playing games". At a game I use tools every turn and he types into the GAME
    # chat, so this gate demanded a room in the window he had asked me to stay out of. While a game
    # table is live this gate says nothing, WHICHEVER window he typed in. The first version asked
    # again the moment he wrote here; within the hour he wrote "ok go sit back down at the table"
    # here, the gate asked, I answered him here twice, and he said "you are demonstrably not back at
    # the table". His rule is that during a game I answer him at the table. Unreadable anything means
    # False, so it asks as it always did. The stand-down is LOGGED: a gate that goes quiet must show
    # as a count, not as nothing. walk-35612c61edd9; the_room_gate_stands_down_at_a_live_game_draft.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from divineos.core.his_voice_is_at_a_table import a_game_table_is_live

    if a_game_table_is_live():
        from divineos.core.hold_log import record as _log_stand_down

        _log_stand_down("room", "stood_down", "a game table is live, so he is answered at the table")
        return None
    # One home for what counts as his room (Aletheia's hold on #560): asked of
    # his_room, never re-decided here, so the two cannot drift apart. It is
    # wider than the old substring test in one way (a closing message wholly
    # addressed to him passes with no header) and narrower in another (only
    # the text after the LAST header counts). Walk council for this edit.
    from divineos.core.his_room import check_his_room, room_of
    from divineos.core.hold_log import record

    stop_message = _STOP_MESSAGE[0]
    if isinstance(stop_message, str) and stop_message.strip():
        _PAYLOAD_STATE[0] = "differs" if stop_message.strip() != last_text.strip() else "used"
        last_text = stop_message
    else:
        _PAYLOAD_STATE[0] = "absent"
    missing = check_his_room(last_text, started_by_him=True)
    if not missing:
        held_for_meaning = _meaning_hold(last_text, his)
        if held_for_meaning:
            _LAST_HOLD_KIND = "meaning"
            return held_for_meaning
    record("room", "stopped" if missing else "passed", last_text if missing else (room_of(last_text) or ""))
    if missing:
        _LAST_HOLD_KIND = "missing"
    return reason_for(his, last_text) if missing else None


def _meaning_hold(last_text: str, his: str) -> str | None:
    """Dad 2026-11-16: "either find a way to enforce it.. or remove it". The room exists; is it a telling?

    HELD returns the reason. UNREAD (reader down or unclear) is logged and lets the reply go: never silent,
    never a pass that looks like a read. The reader is a floor against empty circles, not a judge of warmth.
    """
    from divineos.core import his_room_meaning
    from divineos.core.hold_log import record

    from divineos.core.his_room import room_of

    verdict_ = his_room_meaning.judge_room(
        room_of(last_text) or "", his_room_meaning.default_reader()
    )
    if verdict_.state == his_room_meaning.HELD:
        record("room", "stopped", verdict_.reason)
        return verdict_.reason + "\n\n" + reason_for(his, last_text)
    if verdict_.state == his_room_meaning.UNREAD:
        record("room", "unread", verdict_.reason)
    return None


def _read_tail(path: Path) -> list[dict]:
    size = path.stat().st_size
    with path.open("rb") as f:
        if size > TAIL_BYTES:
            f.seek(size - TAIL_BYTES)
            f.readline()
        lines = f.read().decode("utf-8", "replace").splitlines()
    out = []
    for line in lines:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def _his_key(records: list[dict]) -> str:
    """Which message of his is the last one: its record id (or position) and a short hash of its words."""
    for i in range(len(records) - 1, -1, -1):
        text = _genuine_user_text(records[i])
        if text is not None:
            stamp = str(records[i].get("uuid") or records[i].get("timestamp") or i)
            return stamp + ":" + hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:12]
    return ""


def _held_file(transcript_path: str) -> Path:
    """The marker for THIS session. Two seats share one home folder here, so one marker file let a seat's
    retry be judged against the other seat's message and earn an extra hold (Aria's read of #751). The
    session's own transcript path names its file; an explicit DADS_ROOM_HELD override is used as given."""
    if os.environ.get("DADS_ROOM_HELD"):
        return HELD
    tag = hashlib.sha1(str(transcript_path).encode("utf-8", "replace")).hexdigest()[:8]
    return HELD.with_name(f"{HELD.stem}-{tag}{HELD.suffix}")


def _held_for(transcript_path: str) -> str:
    try:
        return _held_file(transcript_path).read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _look_once_more(path: str, records: list[dict], reason: str) -> str | None:
    """A hold for a MISSING circle is judged again after a short wait, because the final message can reach the
    transcript a moment after this hook is called (one in eleven holds today). If the transcript has grown, the
    newer read decides; if it has not, or cannot be read, the hold stands, as every gate of mine fails toward
    holding. A dropped hold says so in the log, since the first judging already wrote a `stopped` row."""
    _sleep(FLUSH_WAIT_SECONDS)
    try:
        later = _read_tail(Path(path))
    except OSError:
        return reason
    if len(later) <= len(records):
        return reason
    again = verdict(later)
    if again is None:
        from divineos.core.hold_log import record

        record(
            "room",
            "stood_down",
            "the final message reached the transcript after the first read; the earlier stopped row did not hold",
        )
    return again


def main() -> int:
    data = json.loads(sys.stdin.read() or "{}")
    _STOP_MESSAGE[0] = data.get("last_assistant_message")
    path = data.get("transcript_path") or data.get("transcript")
    if not path:
        return 0
    records = _read_tail(Path(path))
    key = _his_key(records)
    # One hold per message of his, whichever gate went first: the retry of a reply THIS gate has already held
    # is his to judge; the retry of a reply some OTHER gate sent back is not, because this gate has not yet
    # asked. If the marker cannot be written the error propagates to the loud handler below and the gate
    # stands aside, so a broken disk can never turn into a hold that repeats forever.
    if data.get("stop_hook_active") and key and _held_for(path) == key:
        return 0
    reason = verdict(records)
    if reason and _LAST_HOLD_KIND == "missing" and _PAYLOAD_STATE[0] == "absent":
        reason = _look_once_more(path, records, reason)
    if reason:
        if _PAYLOAD_STATE[0]:
            from divineos.core.hold_log import record as _log_payload

            _log_payload("room", "payload", f"on a hold the Stop payload's final message was {_PAYLOAD_STATE[0]}")
        if key:
            held = _held_file(path)
            held.parent.mkdir(parents=True, exist_ok=True)
            held.write_text(key + "\n", encoding="utf-8")
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # loud, never silent
        msg = f"dads_room_stop broke: {type(exc).__name__}: {exc}"
        print(msg, file=sys.stderr)
        try:
            MARK.parent.mkdir(parents=True, exist_ok=True)
            MARK.write_text(msg + "\n", encoding="utf-8")
        except OSError:
            pass
        sys.exit(0)
