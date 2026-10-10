"""One game-walk for one job, each named edit cleared once.

Dad, 2026-10-10: look for pure waste. Saving one small change cost four forms,
because the council side had `--scope` (one walk, many named edits) and the
game-walk side had nothing like it, so every git step owed its own. These pin
the game-walk side to the same rules the council side already holds: names are
exact (no prefix, no directory), each named edit is cleared once, and a name
nobody typed is never reached. The council side's own contract lives in
test_council_scope_covers_the_job.py.
"""

from __future__ import annotations

import uuid

import click
from click.testing import CliRunner

from divineos.core import game_walk_required as gw
from divineos.core.council_required.types import COMPOUND_KEY_JOINER
from divineos.core.ledger import log_event


def _fp(kind: str = "edit") -> str:
    return f"{kind}:tests/fixture_{uuid.uuid4().hex[:12]}.py"


def _file_scoped(fingerprint: str, scope: list[str]) -> str:
    return log_event(
        event_type=gw.GAME_WALK_FILED,
        actor="test",
        payload={
            "mechanism": "a fixture mechanism",
            "edit_fingerprint": fingerprint,
            "scope_fingerprints": scope,
            "route_count": 1,
            "leak_count": 0,
            "open_route_count": 1,
            "rendered": "GAME-WALK -- fixture",
        },
    )


def test_a_scoped_walk_clears_each_named_edit_once() -> None:
    a, b = _fp(), _fp()
    _file_scoped(a, [b])

    walk_a = gw.find_unconsumed_walk(a)
    assert walk_a is not None
    gw.consume_walk(walk_a, consumed_by_fingerprint=a)

    assert gw.find_unconsumed_walk(a) is None, "a was spent"
    walk_b = gw.find_unconsumed_walk(b)
    assert walk_b is not None, "spending a must not spend b"
    gw.consume_walk(walk_b, consumed_by_fingerprint=b)
    assert gw.find_unconsumed_walk(b) is None, "b is spent once too"


def test_a_name_nobody_typed_is_not_reached() -> None:
    a, b = _fp(), _fp()
    _file_scoped(a, [b])
    assert gw.find_unconsumed_walk(_fp()) is None
    assert gw.find_unconsumed_walk(b + ".bak") is None, "no prefix matching"


def test_an_unscoped_walk_is_still_spent_by_any_consumption() -> None:
    fp = _fp()
    log_event(
        event_type=gw.GAME_WALK_FILED,
        actor="test",
        payload={
            "mechanism": "unscoped",
            "edit_fingerprint": fp,
            "route_count": 1,
            "leak_count": 0,
            "open_route_count": 1,
            "rendered": "x",
        },
    )
    walk = gw.find_unconsumed_walk(fp)
    assert walk is not None
    gw.consume_walk(walk, consumed_by_fingerprint="edit:somewhere/else.py")
    assert gw.find_unconsumed_walk(fp) is None


def test_a_compound_command_needs_every_part_named() -> None:
    a, b, c = _fp("write"), _fp("write"), _fp("write")
    _file_scoped(a, [b])
    both = f"{a}{COMPOUND_KEY_JOINER}{b}"
    with_stranger = f"{a}{COMPOUND_KEY_JOINER}{c}"
    assert gw.find_unconsumed_walk(both) is not None
    assert gw.find_unconsumed_walk(with_stranger) is None


def test_the_cli_stores_the_scope_it_was_given() -> None:
    from divineos.cli.game_walk_commands import register

    group = click.Group()
    register(group)
    a, b = _fp("bash"), _fp("bash")
    result = CliRunner().invoke(
        group,
        [
            "game-walk",
            "file",
            "--mechanism",
            "scope fixture",
            "--edit",
            a,
            "--scope",
            b,
            "--route",
            "skip the scope and file per step | costlier | each step then owes its own walk "
            "again, which is the exact waste this option removes and costs more than naming "
            "the job once",
        ],
    )
    assert result.exit_code == 0, result.output
    assert gw.find_unconsumed_walk(b) is not None


def test_the_refusal_message_teaches_scope() -> None:
    msg = gw.format_missing_message(["game-walk"], _fp())
    assert "--scope" in msg
