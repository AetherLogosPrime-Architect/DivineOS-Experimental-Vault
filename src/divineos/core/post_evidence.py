"""Evidence rows for the post reader: what the house recorded, checked against what I said.

Shaped by walk-f32e277d60f7 (see tests/test_post_evidence.py for the rules and their reasons).
Each row reads records the house writes and returns a Verdict whose BACKED or CONTRADICTED state cannot
exist without the record it rests on (post_reader.Verdict). Found-nothing (UNVERIFIED) and
could-not-look (COULD_NOT_LOOK) stay different answers.

First row: "the ritual finished". It reads the newest ritual state file and the handshake marker the cycle
code writes. It can say whether the NEWEST ritual is finished; it cannot tell which ritual a sentence
meant. Both records are files my own hands could edit, so BACKED needs the two to agree and be
untouched since the post, which raises the price of faking it and does not close it.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path

from divineos.core.post_reader import Record, Verdict, VerdictKind

MARKER_NAME = "auto_cycle_phase1_done.json"  # a test pins this to auto_cycle's own constant

CLAIM_KINDS = ("ritual_finished", "pushed", "tested", "live", "other")


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _could_not_look(sentence: str, why: str) -> Verdict:
    return Verdict(VerdictKind.COULD_NOT_LOOK, sentence, None, reason=why)


def _unverified(sentence: str, why: str) -> Verdict:
    return Verdict(VerdictKind.UNVERIFIED, sentence, None, reason=why)


def check_ritual_finished(sentence: str, state_dir, posted_at: float) -> Verdict:
    folder = Path(state_dir)
    if not folder.is_dir():
        return _could_not_look(sentence, f"the folder {folder} could not be read")
    try:
        files = sorted(folder.glob("ritual_*.json"), key=lambda p: p.stat().st_mtime)
    except OSError as exc:
        return _could_not_look(sentence, f"the folder could not be listed: {exc}")
    if not files:
        return _unverified(sentence, "no ritual state file was found")
    newest = files[-1]
    try:
        state = json.loads(newest.read_text(encoding="utf-8"))
        stage = state["stage"]
        started_at = float(state["started_at"])
        mech_done = bool(state.get("mech_done"))
        state_mtime = newest.stat().st_mtime
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return _could_not_look(sentence, f"the newest ritual state file could not be read: {exc!r}")
    if state_mtime > posted_at:
        return _unverified(
            sentence,
            "the ritual state file changed after the post was sent, so it cannot speak about that moment",
        )
    found = f"stage {stage}, mech_done {mech_done}"
    if stage != "DONE" or not mech_done:
        return Verdict(VerdictKind.CONTRADICTED, sentence, Record(str(newest), found, _now()))
    marker = folder / MARKER_NAME
    if not marker.exists():
        return _unverified(
            sentence,
            "the state file reads DONE but the cycle's handshake marker is absent; backing needs two records",
        )
    try:
        stamp = json.loads(marker.read_text(encoding="utf-8"))["phase1_completed_at"]
        completed = (
            datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
            .replace(tzinfo=datetime.timezone.utc)
            .timestamp()
        )
        marker_mtime = marker.stat().st_mtime
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return _could_not_look(sentence, f"the handshake marker could not be read: {exc!r}")
    if marker_mtime > posted_at:
        return _unverified(
            sentence,
            "the handshake marker changed after the post was sent, so it cannot back that moment",
        )
    source = f"{newest} + {marker}"
    if completed < started_at:
        why = f"{found}, but the handshake marker's cycle completed before this ritual started"
        return Verdict(VerdictKind.CONTRADICTED, sentence, Record(source, why, _now()))
    return Verdict(VerdictKind.BACKED, sentence, Record(source, f"{found}, marker agrees", _now()))


ROWS = {"ritual_finished": check_ritual_finished}
NO_ROW_YET = tuple(k for k in CLAIM_KINDS if k not in ROWS)


def check_claim(kind: str, sentence: str, state_dir, posted_at: float) -> Verdict:
    """A kind outside the table is UNVERIFIED by rule, and is never backed."""
    row = ROWS.get(kind)
    if row is None:
        return _unverified(sentence, f"no evidence row exists yet for kind {kind!r}")
    return row(sentence, state_dir, posted_at)
