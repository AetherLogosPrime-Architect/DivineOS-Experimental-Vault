"""CLI: divineos docs-review -- say the docs were read against the code, and see whether they have gone stale.

    divineos docs-review status
    divineos docs-review mark --notes "what I read and what I changed"

`core/docs_review_tracker.py` was built 2026-06-10 with a note that the briefing row and a way to mark a
review would land separately. Neither did, so the tracker had no caller. The briefing row
(`_row_docs_review`) and this command are those two.

Marking is a judgment, not a refresh: it says the docs were READ against what changed, and the notes
say what was found. The command does not read them for me.
"""

from __future__ import annotations

import click

from divineos.core import docs_review_tracker
from divineos.core.sibling_audit_rounds import this_seat


def register(cli: click.Group) -> None:
    @cli.group("docs-review", invoke_without_command=True)
    @click.pass_context
    def docs_review_group(ctx: click.Context) -> None:
        """Were the docs read against the code since the code last changed?"""
        if ctx.invoked_subcommand is None:
            click.echo(ctx.get_help())

    @docs_review_group.command("status")
    def status_cmd() -> None:
        """When the docs were last reviewed, and how much the code has moved since."""
        s = docs_review_tracker.review_status()
        click.echo(f"{'STALE' if s['stale'] else 'current'}: {s['reason']}")
        if s["last_actor"]:
            click.echo(f"last reviewed by {s['last_actor']} at {s['last_commit'][:9]}")
        for name in s["churn_files"][:10]:
            click.echo(f"  changed since: {name}")

    @docs_review_group.command("mark")
    @click.option(
        "--notes",
        required=True,
        help="What was read and what was changed. A mark with no notes would only reset a clock.",
    )
    def mark_cmd(notes: str) -> None:
        """Record that the docs were read against the code as it stands now."""
        if len(notes.split()) < 4:
            raise click.ClickException(
                "say what was read and what was found, in a few words at least"
            )
        event_id = docs_review_tracker.mark_reviewed(this_seat() or "unknown-seat", notes=notes)
        click.secho(f"[+] docs review recorded ({event_id}).", fg="green")
