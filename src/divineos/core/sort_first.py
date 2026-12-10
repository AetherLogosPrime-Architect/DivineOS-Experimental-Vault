"""Sort his message before anything else: reading him comes first, by refusal.

Andrew, 2026-09-24, on the build that holds this: every message he types is
kept at the front door (``front_door``) in one store both seats read
(``his_asks``). Keeping is not reading. A message can sit filed and unsorted
while the work goes on around it, which is the tray by the door that nobody
looked in.

Aria's break of design v1 (docs/drafts/dad_kept_and_known_council_and_design_2026-09-24.md,
"The sort sits before the reply, not after it"): a sort the Stop demands is a
label stuck on a reply that already went out. So sorting his message is the
first thing done in the turn. Until it is sorted, every other tool call is
refused, and the refusal carries his words, so the toll is the reading.

Not ``must_read``, which was the nearest existing part: its unlock is invoking
Read on a path, and a Read proves the words were in front of me, not that I
said what they were. A sort is a written, attributed judgement someone else
can check.

What this does NOT do, said plainly because a refusal can look like more than
it is:

- It cannot tell whether a sort is right. "not_an_ask" on a real ask costs
  one line and nothing here stops it. That judgement goes to Aletheia's
  reading and to his reactions (game-walk routes 1-3).
- A sort is the reading, not the reply. Sorting "you have talked at me" as a
  standing ask is not answering it (threadwalk decision 1, third drift).
- A reply with no tool call never reaches the refusal. The Stop backstop
  catches it afterwards, which is late: his message was read after the reply,
  not before it.
- It refuses only the tools the PreToolUse doorbell is registered for: Bash,
  PowerShell, Edit, Write, NotebookEdit, Read, Glob and Grep. Starting a
  helper agent, a skill or a web fetch is not refused while he waits.

It lives on the doorbell router (``hook_surfaces``) rather than as a hook of
its own, because that is where Andrew asked the house's checks to live:
seven doors, the logic in the OS.

A seat is refused only over messages kept in that seat. Route 13 ("let the
other one sort it") is closed that way too, since my messages refuse me, and
it avoids the worse route of one seat sorting what was said in the other
window without the conversation it was said in.

THE LOCK RETURNS ON EARLIER MESSAGES ONLY (Dad to Aria, 2026-12-09: "turn it back
on if you need it"; draft docs/drafts/the_sort_lock_returns_on_earlier_turns_only_draft_2026-12-09.md,
walks walk-5525293fcb61 and walk-aed437a88fda). It was unplugged on 10-03 because
it refused my tools while he waited for the answer to what he had just said. So
it now refuses only on a message of his from an EARLIER turn, and never on the
one that opened the turn now running, so it can never make him wait for the
reply he just asked for. Who opened the turn is read from the harness's own
stamp on the record (``his_message.opener_kind``), never from the words. Only
messages since the one shared cutoff count (``his_asks.new_since``); the old
pile is a separate sweep and never a lockout. PowerShell is never refused: it
is the emergency key. Every refusal writes a row saying whether a reply had
begun (``hold_log``), so "it never makes him wait" is a count and not a claim.
"""

from __future__ import annotations

# Self-enforcement: weakening this file removes the refusal that makes reading
# him come first. Listed in scripts/guardrail_files.txt.
__guardrail_required__ = True

import sys
from dataclasses import dataclass

from divineos.core import front_door, his_asks, his_message, hold_log
from divineos.core.command_parsing import runs_only
from divineos.core.my_posts_since_his_last import tail_records

# The only commands that pass while his message waits: the ones that read him
# and sort him. Anything else is the work going on around him.
#
# Plus the question hold's own way out (2026-10-03). The question hold passed
# only ask-resolve and this hold passed only `his`, so when both were up each
# refused the other's key and the house froze -- twice in half an hour, both
# times freed by Dad from his own terminal. Each hold now lets through the
# other's remedy, so a deadlock between them is unreachable. runs_only still
# refuses anything chained behind them.
#
# The doorbell is deliberately NOT here: reading him comes before seeing to the
# bell (test_it_and_sort_first_together_leave_a_way_through), and since `his`
# always passes, holding the bell here can never lock anything.
# Walks council-e3cf6e6aa4e3, and the follow-up after the full suite.
_HIS_HEADS = (
    ("divineos", "his"),
    ("python", "-m", "divineos", "his"),
    ("divineos", "ask-resolve"),
)

# Enough of each message to read it in the refusal itself. A pasted letter can
# run thousands of characters; the whole of it is one command away.
_SHOWN_PER_MESSAGE = 1200

_OPENING_EARLIER = (
    "BLOCKED: an earlier message of his is not sorted yet. Read it before anything else. "
    "(The message he sent just now is not in this list: answer that one.)"
)

# Said only when the opener could not be placed, or a machine opened the turn: then nothing can be promised about
# which message is the newest, and the old text would claim a thing the code did not establish (Aria, 2026-12-10).
_OPENING_UNPLACED = (
    "BLOCKED: a message of his is not sorted yet. I could not tell which message opened this turn, so this list "
    "may include the one he just sent: answer him first if it does, then read the rest."
)


def _opening_for(turn: "Turn") -> str:
    return _OPENING_EARLIER if turn.kind == his_message.HIM else _OPENING_UNPLACED


SORT_USAGE = (
    'divineos his sort <uuid> --kind build|standing|not_an_ask --to aether|aria|both --reason "..."'
)


def _loud(message: str) -> None:
    print(f"[sort-first] {message}", file=sys.stderr)


def is_his_command(tool_name: str, tool_input: dict | None) -> bool:
    """True when this call reads or sorts his messages and does nothing else.

    ``runs_only`` refuses anything chained, piped, redirected or substituted
    (quoted or not: bash runs ``$(...)`` inside double quotes), so a reason
    string cannot carry other work through the one door this leaves open.
    """
    if tool_name not in ("Bash", "PowerShell"):
        return False
    return runs_only(str((tool_input or {}).get("command") or ""), _HIS_HEADS)


def waiting_here(seat: str) -> list[his_asks.Kept] | None:
    """His filed, unsorted messages kept in this seat. None when unreadable."""
    kept = his_asks.pending()
    if kept is None:
        return None
    return [k for k in kept if k.seat == seat]


@dataclass(frozen=True)
class Turn:
    """What the record says about the turn now running: who opened it, and whether a reply has begun.

    ``kind`` is the harness's own stamp (``his_message.HIM``, ``SCHEDULED``, ``NOTICE``, or ``UNKNOWN`` when the
    record cannot be read or says nothing). Only a turn opened by HIM exempts anything."""

    kind: str = his_message.UNKNOWN
    uuid: str = ""
    said_at: str = ""
    reply_begun: bool | None = None


def _spoke(record: dict) -> bool:
    """True for an assistant record carrying words of mine, which is what a reply having begun means."""
    if record.get("type") != "assistant":
        return False
    content = (record.get("message") or {}).get("content")
    return isinstance(content, list) and any(
        isinstance(block, dict)
        and block.get("type") == "text"
        and str(block.get("text") or "").strip()
        for block in content
    )


def turn_now(transcript_path: object) -> Turn:
    """Who opened the turn now running, read from the record's stamps and never from his words.

    Walks the tail of the transcript (bounded; see ``tail_records``) and keeps the LAST record the harness stamped
    as a prompt. Tool results carry no stamp, so they never count as an opener. A transcript that cannot be read,
    or holds no stamped prompt, is UNKNOWN: could-not-place is its own answer and it exempts nothing."""
    if not transcript_path:
        return Turn()
    try:
        # Read back to the newest prompt of HIS that the harness stamped, not to his last message: when he types
        # while I work, that later message carries no stamp and would hide the stamped one behind it (found by a
        # test, 2026-12-09). Machine stamps between are read below, not used to stop.
        records = tail_records(
            str(transcript_path),
            until=lambda r: his_message.opener_kind(r) == his_message.HIM,
        ).records
    except OSError:
        return Turn()
    stamped = [
        (index, his_message.opener_kind(record))
        for index, record in enumerate(records)
        if his_message.opener_kind(record) != his_message.UNKNOWN
    ]
    if not stamped:
        return Turn()
    last_at, _ = stamped[-1]
    his_at = next((index for index, kind in stamped if kind == his_message.HIM), None)
    # A notice that lands before any words of mine since his message is the same turn (the doorbell rang while I
    # worked on it): about 31 percent of his messages on Aria's record, 12 of 39. Only after I have spoken does a
    # machine stamp open a new, machine-started turn that exempts nothing.
    if his_at is not None and not any(_spoke(r) for r in records[his_at + 1 : last_at]):
        opener_at = his_at
    else:
        opener_at = last_at
    opener = records[opener_at]
    return Turn(
        kind=his_message.opener_kind(opener),
        uuid=str(opener.get("uuid") or ""),
        said_at=str(opener.get("timestamp") or ""),
        reply_begun=any(_spoke(r) for r in records[opener_at + 1 :]),
    )


def _not_before(said_at: str, opener_at: str) -> bool:
    """True when a message was said at or after the moment the turn opened; unreadable stamps say False."""
    said, opened = his_asks.stamp_time(said_at), his_asks.stamp_time(opener_at)
    if said is None or opened is None:
        return False
    return said >= opened


def _opened_this_turn(kept: his_asks.Kept, turn: Turn) -> bool:
    """The one message the lock must never refuse: the one that opened the turn now running, or anything after it."""
    if turn.kind != his_message.HIM:
        return False
    return kept.uuid == turn.uuid or _not_before(kept.said_at, turn.said_at)


def refusable(seat: str, turn: Turn) -> list[his_asks.Kept] | None:
    """His unsorted messages in this seat that the lock may refuse over: new since the shared cutoff, and from an
    EARLIER turn than the one running. None when the record or the cutoff cannot be read (never an empty answer)."""
    waiting = waiting_here(seat)
    try:
        mark: str | None = his_asks.new_since()
    except (OSError, ValueError):
        mark = None
    if waiting is None or mark is None:
        # His record and the shared cutoff are one answer to the caller: either could not be read, so the gate
        # says so (see _UNREADABLE) and never reads it as nothing waiting.
        return None
    return [
        k for k in waiting if his_asks.is_new(k.said_at, mark) and not _opened_this_turn(k, turn)
    ]


def _outcome(turn: Turn, half: str) -> str:
    """The row each refusal writes, so "it never makes him wait" is a count: a refusal before any reply, one after
    a reply began, one where the record could not say, or the Stop half."""
    if half == "stop":
        return "refused_at_stop"
    if turn.reply_begun is None:
        return "refused_reply_unknown"
    return "refused_after_reply" if turn.reply_begun else "refused_before_reply"


def _shown(text: str) -> str:
    words = text.strip()
    if len(words) <= _SHOWN_PER_MESSAGE:
        return words
    rest = len(words) - _SHOWN_PER_MESSAGE
    return words[:_SHOWN_PER_MESSAGE] + f"\n[... {rest} more characters: divineos his pending]"


def _indent(text: str) -> str:
    return "\n".join(f"  > {line}" if line else "  >" for line in text.splitlines())


def refusal(waiting: list[his_asks.Kept], opening: str) -> str:
    """The refusal. His words come first in it, because the reading is the point."""
    count = len(waiting)
    lines = [
        opening,
        "",
        f"{count} message{'s' if count != 1 else ''} of his, kept in this seat and not yet sorted:",
    ]
    for kept in waiting:
        # Kept at the door but never matched to his record: still his words, and
        # still read first. Said plainly so the sort does not assume a record.
        found = "" if kept.record_found else "  record never found"
        lines += [
            "",
            f"  uuid {kept.sort_id}  ({kept.said_at}){found}",
            _indent(_shown(kept.his_text)),
        ]
    lines += [
        "",
        "Sort each one: say what it is and who he said it to.",
        f"  Run: {SORT_USAGE}",
        "",
        "  build       he asked for something to be built; it opens with every station",
        "  standing    how he asks to be treated, kept in his words",
        '  not_an_ask  needs a reason. A bare "proceed" or "ok" right after one of our',
        "              reports is a signal about that report, not an empty turn. It also",
        "              needs what we sent right before: the door keeps it when it can,",
        '              otherwise quote it with --preceded-by "...".',
        "",
        "Full text of every waiting message: divineos his pending",
        "The sort is the reading, not the reply. He is still owed an answer this turn.",
        "",
        "A helper agent reading this: do not sort him. Stop and return your work;",
        "he spoke to the seat that started you, and that seat sorts.",
    ]
    return "\n".join(lines)


@dataclass(frozen=True)
class Verdict:
    """What the check found. ``could_not_read`` is its own answer, never a pass."""

    refusal: str | None = None
    could_not_read: str | None = None


_UNREADABLE = (
    "his record or the shared cutoff could not be read, so nothing was refused. That is not the same "
    "as nothing of his waiting. Check it: divineos his pending"
)


def _settle(payload: dict, seat: str) -> None:
    # The front door's own settle runs as a separate hook, and hooks on one
    # event run side by side, so nothing guarantees it ran first. Settling here
    # means the refusal never sees a message of his as not-yet-filed.
    path = payload.get("transcript_path")
    if path:
        front_door.settle(path, seat)


def _record_refusal(waiting: list[his_asks.Kept], turn: Turn, half: str) -> None:
    """One row per refusal in the hold log: which messages, and whether a reply had begun (see ``_outcome``)."""
    ids = ", ".join(k.sort_id for k in waiting)
    hold_log.record("sort_first", _outcome(turn, half), ids[:300])


def before_tool(payload: dict, seat: str) -> Verdict:
    """PreToolUse: refuse any call but his own commands while an EARLIER message of his waits."""
    if payload.get("agent_id"):
        # A helper I started was not spoken to. It must never sort him for me,
        # and refusing it would teach it to try. My own next call is refused.
        return Verdict()
    if str(payload.get("tool_name") or "") == "PowerShell":
        # The emergency key (Dad, 2026-12-07, ninth telling): it is the bypass on
        # purpose, so no gate may stand in front of it.
        return Verdict()
    _settle(payload, seat)
    if is_his_command(str(payload.get("tool_name") or ""), payload.get("tool_input")):
        return Verdict()
    turn = turn_now(payload.get("transcript_path"))
    waiting = refusable(seat, turn)
    if waiting is None:
        return Verdict(could_not_read=_UNREADABLE)
    if not waiting:
        return Verdict()
    _record_refusal(waiting, turn, "tool")
    return Verdict(refusal=refusal(waiting, _opening_for(turn)))


def at_stop(payload: dict, seat: str) -> Verdict:
    """Stop: the backstop for a reply that made no tool call at all.

    Late by construction: the reply already went out. It refuses the stop once,
    and stands down on the harness's retry flag, as every Stop hook here must
    (the loop Andrew reported twice, 2026-08-03). The message stays unsorted,
    so the next tool call in this seat is refused anyway.
    """
    _settle(payload, seat)
    turn = turn_now(payload.get("transcript_path"))
    waiting = refusable(seat, turn)
    if waiting is None:
        return Verdict(could_not_read=_UNREADABLE)
    if not waiting:
        return Verdict()
    if payload.get("stop_hook_active"):
        _loud(f"{len(waiting)} message(s) of his still unsorted; the next tool call will refuse")
        return Verdict()
    _record_refusal(waiting, turn, "stop")
    return Verdict(
        refusal=refusal(
            waiting,
            "BLOCKED: this reply went out and an earlier message of his was never sorted. "
            "It was meant to be read first; sort it now."
            + (
                " (The message that opened this turn is not in this list.)"
                if turn.kind == his_message.HIM
                else " (I could not tell which message opened this turn, so the list may include the one he just sent.)"
            ),
        )
    )


def dry_run(transcript_path: object, seat: str) -> str:
    """What the lock would refuse right now, in words, without refusing anything or writing a row.

    Built from ``turn_now`` and ``refusable`` only, the same two the real gate calls, so the dry run cannot say
    one thing while the gate does another (Lovelace, walk-69355cf01f5a). It is the cheapest disproof: run it on the
    real store and the real transcript before the lock is plugged in."""
    turn = turn_now(transcript_path)
    waiting = refusable(seat, turn)
    if waiting is None:
        return (
            "The lock could not read his record or the shared cutoff, so it would refuse nothing, "
            "and that is not the same as nothing waiting: divineos his pending"
        )
    if turn.kind == his_message.HIM:
        opened = f"The message that opened this turn is {turn.uuid} (said {turn.said_at}); the lock never refuses it."
    elif turn.kind == his_message.UNKNOWN:
        opened = "The record did not say who opened this turn, so nothing is exempt."
    else:
        opened = f"A {turn.kind} opened this turn, not him, so nothing of his is exempt."
    if not waiting:
        return f"{opened}\nThe lock would refuse nothing right now."
    lines = [
        opened,
        f"The lock would refuse right now on {len(waiting)} earlier message(s) of his:",
    ]
    lines += [f"  {k.sort_id} (said {k.said_at}): {_shown(k.his_text)[:90]}" for k in waiting]
    return "\n".join(lines)
