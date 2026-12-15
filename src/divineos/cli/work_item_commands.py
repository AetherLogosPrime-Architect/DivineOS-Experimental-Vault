"""Commands for the build-flow doorman. See core/work_item_doorman.py.

Deliberately thin. The one command that matters is ``gate``, and it is called
by a hook rather than by me -- the whole design turns on nothing here needing
to be remembered.
"""

from __future__ import annotations

import sys

import click

from divineos.core import work_item_doorman as doorman


def register(cli: click.Group) -> None:
    @cli.group("work-item")
    def work_item_cmd() -> None:
        """The front of the build flow: no code edit without an open piece of work."""

    @work_item_cmd.command("gate")
    def gate() -> None:
        """Read a hook payload on stdin; exit 2 to hold the tool call.

        Exit 0 allows. Exit 2 holds and prints the reason on stderr, which is
        where the hook contract puts text in front of me.
        """
        decision = doorman.gate_from_stdin(sys.stdin.read())
        if decision.allows:
            # An allow is something the checker SAYS. The hook treats exit 0 without these words as "could not
            # answer", so a checker that crashed quietly can no longer pass for a yes. The hook carries the same
            # literal; tests/test_the_doorman_cannot_go_silently_asleep.py pins the two together.
            click.echo("work-item-gate: allow")
            raise SystemExit(0)
        click.echo(decision.message, err=True)
        raise SystemExit(2)

    @work_item_cmd.command("status")
    def status() -> None:
        """What is open on this branch and which marks it still lacks."""
        click.echo(doorman.render_status())

    @work_item_cmd.command("holds")
    def holds() -> None:
        """How often the door has refused an edit, on what, and how large. Read-only.

        The door could say how often it was bypassed and never how often it refused, so it could not be tuned
        (walk-de7b96ab8e69). A hold is the door working; this asks whether it is proportionate, not who failed.
        """
        import time as _time

        summary = doorman.hold_summary()
        if summary is None:
            click.echo(
                "The record of holds could not be read. That is not the same as there being none."
            )
            return
        noun = "hold" if summary.total == 1 else "holds"
        click.echo(
            f"{summary.total} {noun} recorded (at least: a crash before the write leaves no row), "
            f"{summary.distinct} distinct (work item, path) pairs."
        )
        for title, counts in (
            ("by decision", summary.by_decision),
            ("by place", summary.by_place),
            ("by edit size (lines)", summary.by_size),
        ):
            if counts:
                click.echo(
                    f"  {title}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
                )
        if summary.newest_at is not None:
            click.echo(
                f"  newest hold: {_time.strftime('%Y-%m-%d %H:%M', _time.localtime(summary.newest_at))}"
            )
        click.echo(f"  failed writes of this record: {summary.failed_writes}")

    @work_item_cmd.command("bypass")
    @click.argument("item_id")
    @click.option("--reason", required=True, help="Why, in a sentence. Recorded, not hidden.")
    @click.option(
        "--his-words",
        default="",
        help=(
            "Required when the reason leans on Andrew: his words, verbatim, from his "
            "latest message. Checked against the transcript, not taken on trust."
        ),
    )
    def bypass(item_id: str, reason: str, his_words: str) -> None:
        """Let this item through without its marks, and count that it happened.

        Truth #12: a bypass is a tool, not a sin, and the guard is that it is
        visible. It is also the deadlock escape -- a doorman broken in the
        refusing direction cannot otherwise be repaired, because its own fix
        is an edit it would refuse.
        """
        if len(reason.strip()) < 20:
            raise click.UsageError(
                "The reason is the whole point of the escape. Say what is actually "
                "happening in a sentence someone could read back to you later."
            )
        from divineos.core import his_name_gate as hw

        verified = ""
        if hw.invokes_him(reason) or his_words.strip():
            # His name is not a key (core/his_name_gate.py). Four bypasses in one
            # session said "Andrew is here" and he had said yes to none of them.
            if not his_words.strip():
                click.echo(hw.refusal(reason.strip(), None), err=True)
                raise SystemExit(2)
            verdict = hw.check_quote(his_words)
            if not verdict.ok:
                click.echo(hw.refusal(reason.strip(), verdict), err=True)
                raise SystemExit(2)
            verified = his_words.strip()
        doorman.record_bypass(item_id, reason.strip(), his_words=verified)
        click.echo(f"Bypass recorded for {item_id}. It is in the store, not in the air.")
        if verified:
            click.echo("  His words, checked against his own message, are stored beside it.")

    @work_item_cmd.command("bind")
    @click.argument("item_id")
    @click.option(
        "--request",
        "request_id",
        default=None,
        type=int,
        help="The number of the ask of his this work answers (divineos his owed lists them).",
    )
    @click.option(
        "--message",
        "message_id",
        default=None,
        help="Or the short id of one of his newest words, copied from the door's list; its row is opened for you.",
    )
    @click.option(
        "--how",
        "how",
        required=True,
        help="One sentence, in plain words someone else can read, saying how this work answers his ask "
        "(at least 20 characters). It is stored beside the tie and never judged by its words.",
    )
    def bind(item_id: str, request_id: int | None, message_id: str | None, how: str) -> None:
        """Say which of his asks this piece of work answers, and how.

        The one half of the station that is mine. Which ask the work answers
        is a judgement I make and can get wrong, so it is written where others
        can read it; whether it landed is his, and nothing here closes a row.
        The sentence is the claim written down: Dad, Aria and Aletheia can read it.
        Tie to a row he already has with --request, or to words of his that have
        no row yet with --message, which opens the row in his own words.
        """
        from divineos.core import andrew_request_repeats as repeats
        from divineos.core import his_asks
        from divineos.core import station_marks as marks

        # Checked FIRST, before any lookup or write, so a re-tie to the same ask (which writes nothing) cannot let a
        # one-word sentence through. Found by running the real door, not by the unit tests.
        try:
            marks.require_how(how)
        except marks.MarkRefused as exc:
            raise click.ClickException(str(exc)) from exc
        if (request_id is None) == (message_id is None):
            raise click.ClickException(
                "give exactly one of --request (a row he already has) or --message (words of his "
                "from the door's list)"
            )
        if message_id is not None:
            # Everything that could refuse is checked BEFORE the row is opened, so a refused tie never
            # leaves a stray row of his behind (walk-790bf877a045, Wayne).
            if marks.opened(item_id) and marks.bound_request_of(item_id) is not None:
                raise click.ClickException(
                    f"{item_id} is already tied to one of his asks; a tie is not re-pointed."
                )
            if marks.how_is_used_on_another_tie(how, item_id):
                raise click.ClickException(
                    "that is the same sentence another tie already carries; say how THIS work "
                    "answers his words, in words that are about this work"
                )
            from divineos.core.sibling_audit_rounds import this_seat

            try:
                request_id, _ = his_asks.open_row_from_message(message_id, this_seat() or "unknown")
            except his_asks.HisAsksRefused as exc:
                raise click.ClickException(str(exc)) from exc
        if request_id is None:
            raise click.ClickException("no row was named")
        conn = repeats._conn()
        try:
            row = conn.execute("SELECT plain FROM requests WHERE id = ?", (request_id,)).fetchone()
        finally:
            conn.close()
        if row is None:
            raise click.ClickException(f"there is no ask of his numbered {request_id}")
        try:
            # An item the door holds but whose folder was never made (every one opened before the door began
            # making it) gets its folder now. An id the door never held is never made into an item.
            if not marks.opened(item_id):
                if not doorman.knows_item(item_id):
                    raise click.ClickException(
                        f"the door has no record of a work item called {item_id}, so nothing was tied. "
                        "`divineos work-item status` shows the one that is open."
                    )
                marks.open_item(item_id)
            current = marks.bound_request_of(item_id)
            if current is not None and current != request_id:
                raise click.ClickException(
                    f"{item_id} is already tied to his ask #{current}. A second tie that quietly "
                    "replaced the first would let finished work be re-pointed at an easier row."
                )
            if current is None:
                marks.bind_to_request(item_id, request_id, how)
        except marks.MarkRefused as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo(f"{item_id} is tied to his ask #{request_id}: {row[0]}")
        if current is None:
            click.echo(f"How, in my words: {how.strip()}")
        click.echo("Only his own words close it; tying it did not.")

    @work_item_cmd.command("declare-unbound")
    @click.argument("item_id")
    @click.option(
        "--reason", default="", help="Retired; accepted only so an old habit gets an answer."
    )
    def declare_unbound(item_id: str, reason: str) -> None:
        """Retired. There is no longer a way to say this work answers none of his asks.

        It used to grant a skip with one word and count it at no cost. Dad, 2026-12-14: "If you can skip
        it then its not working is it?" Nothing here writes anything now; it only explains and exits.
        """
        click.echo(
            "That skip is gone, so nothing was written. Every piece of work ties to one of his open asks "
            f'with `divineos work-item bind {item_id} --request <N> --how "<one sentence, in plain words>"` '
            "(a repair or a refactor ties to the ask it serves; a conduct ask is served by naming the "
            "structure the work builds for it). If the door itself is broken, the honest, counted way "
            "through is `divineos work-item bypass`.",
            err=True,
        )
        raise SystemExit(2)

    @work_item_cmd.command("close")
    @click.argument("item_id")
    def close(item_id: str) -> None:
        """Close a piece of work. The next code edit opens a fresh one."""
        doorman.close_item(item_id)
        click.echo(f"{item_id} closed.")
