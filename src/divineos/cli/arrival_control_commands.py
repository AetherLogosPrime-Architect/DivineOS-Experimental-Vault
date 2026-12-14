"""CLI for the arrival control: arm it, report what reached me, read the result.

Design: docs/drafts/the_arrival_control_proves_a_line_reaches_me_before_anything_rides_on_it_draft_2026-12-14.md.
``start`` prints no word on purpose: the word is created when a lane's surface prints it, and only its hash is stored.
"""

from __future__ import annotations

import time

import click

from divineos.core import arrival_control


def register(cli: click.Group) -> None:
    cli.add_command(arrival_control_group)


@click.group("arrival-control")
def arrival_control_group() -> None:
    """Prove a line printed on a hook lane reaches the model."""


@arrival_control_group.command("start")
def start_cmd() -> None:
    """Arm both lanes. Each lane's surface prints its one-time word once; report what you see."""
    arrival_control.start()
    click.echo(
        "Armed. The PostToolUse lane prints its word after your next tool call; the "
        "UserPromptSubmit lane prints its word with Dad's NEXT message, so it takes a turn. "
        "Report each with: divineos arrival-control report --lane post|prompt --saw <word|none>. "
        "Saying none is a valid answer."
    )


@arrival_control_group.command("report")
@click.option("--lane", type=click.Choice(arrival_control.LANES), required=True)
@click.option("--saw", required=True, help="The one-time word you saw on this lane, or none.")
def report_cmd(lane: str, saw: str) -> None:
    """Say what reached you on a lane. The word is compared by hash; none is recorded as did-not-arrive."""
    result = arrival_control.report(lane, saw)
    click.echo(f"{lane} lane: {result}")


@arrival_control_group.command("status")
def status_cmd() -> None:
    """Show each lane's state. printed-unreported means the word printed and was never reported."""
    now = time.time()
    for lane, row in arrival_control.status().items():
        printed = row["printed_at"]
        age = f", printed {int(now - printed)}s ago" if printed else ""
        click.echo(f"{lane:7s} {row['state']}{age}")
