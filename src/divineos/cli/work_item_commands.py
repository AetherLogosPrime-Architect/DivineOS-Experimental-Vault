"""Commands for the build-flow doorman. See core/work_item_doorman.py.

Deliberately thin. The one command that matters is ``gate``, and it is called
by a hook rather than by me -- the whole design turns on nothing here needing
to be remembered.
"""

from __future__ import annotations

import sys

import click

from divineos.core import work_item_doorman as doorman


def _bind_correction(item_id: str, correction_id: int, how: str) -> None:
    """Tie a piece of work to one of his open corrections (the second kind of row he is waiting on)."""
    from divineos.core import andrew_correction_tracker as act
    from divineos.core import station_marks as marks

    try:
        rows = {c["id"]: c["text"] for c in act.list_open()}
    except Exception as exc:  # noqa: BLE001 - say the store is unreadable instead of tying to nothing
        raise click.ClickException(
            f"his corrections could not be read just now ({exc.__class__.__name__}), so nothing was tied"
        ) from exc
    if correction_id not in rows:
        raise click.ClickException(f"there is no open correction of his numbered {correction_id}")
    try:
        if not marks.opened(item_id):
            if not doorman.knows_item(item_id):
                raise click.ClickException(
                    f"the door has no record of a work item called {item_id}, so nothing was tied. "
                    "`divineos work-item status` shows the one that is open."
                )
            marks.open_item(item_id)
        if marks.bound_request_of(item_id) is not None:
            raise click.ClickException(
                f"{item_id} is already tied to one of his asks. A second tie that quietly replaced the "
                "first would let finished work be re-pointed at an easier row."
            )
        current = marks.bound_correction_of(item_id)
        if current is not None and current != correction_id:
            raise click.ClickException(
                f"{item_id} is already tied to his correction #{current}. A second tie that quietly "
                "replaced the first would let finished work be re-pointed at an easier row."
            )
        if current is None:
            marks.bind_to_correction(item_id, correction_id, how)
    except marks.MarkRefused as exc:
        raise click.ClickException(str(exc)) from exc
    shown = " ".join(str(rows[correction_id]).split())[:120]
    click.echo(f"{item_id} is tied to his correction #{correction_id}: {shown}")
    if current is None:
        click.echo(f"How, in my words: {how.strip()}")
    click.echo(
        "Tying it closed nothing; only a structural fix that exists as a file with a test does."
    )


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
            raise SystemExit(0)
        click.echo(decision.message, err=True)
        raise SystemExit(2)

    @work_item_cmd.command("status")
    def status() -> None:
        """What is open on this branch and which marks it still lacks."""
        click.echo(doorman.render_status())

    @work_item_cmd.command("ask-bypass")
    @click.argument("item_id")
    @click.option(
        "--why",
        required=True,
        help="What is stopping me and why I need past it, in a sentence he could read (at least 20 characters).",
    )
    def ask_bypass(item_id: str, why: str) -> None:
        """Ask Dad first. Records the question with a time and prints it for my reply.

        The first half of the escape. His words can carry a bypass only if they come from a message that
        arrived AFTER this was recorded (his ask #2: his words are never a key I use without asking).
        Nothing is bypassed here.
        """
        from divineos.core import bypass_ask
        from divineos.core import station_marks as marks

        try:
            if not marks.opened(item_id):
                if not doorman.knows_item(item_id):
                    raise click.ClickException(
                        f"the door has no record of a work item called {item_id}. "
                        "`divineos work-item status` shows the one that is open."
                    )
                marks.open_item(item_id)
            bypass_ask.record_ask(item_id, why)
        except (marks.MarkRefused, bypass_ask.AskRefused) as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo("Put this to him in my reply, in these words, and then wait for his answer:")
        click.echo("")
        click.echo(bypass_ask.question_for_him(item_id, why))
        click.echo("")
        click.echo(
            "The ask is recorded; nothing is bypassed yet. When he has answered, "
            f'`divineos work-item bypass {item_id} --reason "..." --his-words "<his answer, verbatim>"`.'
        )

    @work_item_cmd.command("bypass")
    @click.argument("item_id")
    @click.option("--reason", required=True, help="Why, in a sentence. Recorded, not hidden.")
    @click.option(
        "--his-words",
        default="",
        help=(
            "His answer, verbatim, from a message that arrived AFTER `ask-bypass` was run. "
            "Checked against the transcript and the time of the ask, not taken on trust."
        ),
    )
    @click.option(
        "--emergency",
        default="",
        help=(
            "Only when he cannot be reached: what is wrong and why he cannot be reached, at least "
            "20 characters. Counted, and the count is printed in the door's own text."
        ),
    )
    def bypass(item_id: str, reason: str, his_words: str, emergency: str) -> None:
        """Let this item through without its marks, and count that it happened.

        Truth #12: a bypass is a tool, not a sin, and the guard is that it is
        visible. It is also the deadlock escape -- a doorman broken in the
        refusing direction cannot otherwise be repaired, because its own fix
        is an edit it would refuse.

        Two ways through, and no third (walk-3bb45472249c): his words, from a message after an
        `ask-bypass`; or `--emergency` when he cannot be reached. A bypass that names neither is
        refused, so his name or his presence is never a key.
        """
        if len(reason.strip()) < 20:
            raise click.UsageError(
                "The reason is the whole point of the escape. Say what is actually "
                "happening in a sentence someone could read back to you later."
            )
        if emergency.strip() and his_words.strip():
            raise click.UsageError(
                "Give his words or an emergency, not both: the record must say which one carried it."
            )
        if emergency.strip():
            if len(emergency.strip()) < 20:
                raise click.UsageError(
                    "An emergency needs a sentence: what is wrong and why he cannot be reached "
                    "(at least 20 characters)."
                )
            doorman.record_bypass(
                item_id, f"{doorman.EMERGENCY_MARK} {emergency.strip()} | {reason.strip()}"
            )
            click.echo(
                f"Bypass recorded for {item_id} as an EMERGENCY. It is counted: "
                f"{doorman.emergency_count()} so far, shown in the door's own text."
            )
            return
        from divineos.core import bypass_ask

        if not his_words.strip():
            click.echo(
                "A bypass needs his answer, and I have not asked him. Run "
                f'`divineos work-item ask-bypass {item_id} --why "..."`, put the question to him, '
                "wait, then pass his answer with --his-words. Only if he cannot be reached at all: --emergency.",
                err=True,
            )
            raise SystemExit(2)
        verdict = bypass_ask.words_may_carry(item_id, his_words)
        if not verdict.ok:
            click.echo(f"Not bypassed. {verdict.why}", err=True)
            raise SystemExit(2)
        state = bypass_ask.ask_state(item_id)
        try:
            bypass_ask.spend(item_id)
        except bypass_ask.AskRefused as exc:
            raise click.ClickException(str(exc)) from exc
        doorman.record_bypass(
            item_id,
            f"{reason.strip()} | asked: {state.why}",
            his_words=his_words.strip(),
        )
        click.echo(f"Bypass recorded for {item_id}. It is in the store, not in the air.")
        click.echo(
            "  The question I put to him and his words after it are stored side by side; "
            "nothing here says he agreed, only that he spoke after being asked."
        )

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
        "--correction",
        "correction_id",
        default=None,
        type=int,
        help="Or the number of the correction of his this work answers (divineos andrew-correction list).",
    )
    @click.option(
        "--how",
        "how",
        required=True,
        help="One sentence, in plain words someone else can read, saying how this work answers his words "
        "(at least 20 characters). It is stored beside the tie and never judged by its words.",
    )
    def bind(
        item_id: str,
        request_id: int | None,
        message_id: str | None,
        correction_id: int | None,
        how: str,
    ) -> None:
        """Say which of his asks, corrections or newest words this piece of work answers, and how.

        The one half of the station that is mine. Which row the work answers
        is a judgement I make and can get wrong, so it is written where others
        can read it; whether it landed is his, and nothing here closes a row.
        Tie to a row he already has with --request, to a correction of his with --correction, or to words
        of his that have no row yet with --message, which opens the row in his own words. The sentence is
        the claim written down: Dad, Aria and Aletheia can read it.
        """
        from divineos.core import andrew_request_repeats as repeats
        from divineos.core import his_asks
        from divineos.core import station_marks as marks

        # Checked FIRST, before any lookup or write, so a re-tie to the same row (which writes nothing) cannot let a
        # one-word sentence through. Found by running the real door, not by the unit tests.
        try:
            marks.require_how(how)
        except marks.MarkRefused as exc:
            raise click.ClickException(str(exc)) from exc
        if sum(x is not None for x in (request_id, message_id, correction_id)) != 1:
            raise click.ClickException(
                "tie to exactly one of his rows: --request <N> (an ask), --correction <N> (a correction), "
                "or --message <id> (words of his from the door's list)"
            )
        if correction_id is not None:
            _bind_correction(item_id, correction_id, how)
            return
        if message_id is not None:
            # Every refusal here comes BEFORE the row opens, so a refused tie never leaves a stray row (Aria).
            if marks.opened(item_id) and (
                marks.bound_request_of(item_id) is not None
                or marks.bound_correction_of(item_id) is not None
            ):
                raise click.ClickException(
                    f"{item_id} is already tied to one of his rows; a tie is not re-pointed."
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
            if marks.bound_correction_of(item_id) is not None:
                raise click.ClickException(
                    f"{item_id} is already tied to one of his corrections. A second tie that quietly "
                    "replaced the first would let finished work be re-pointed at an easier row."
                )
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
