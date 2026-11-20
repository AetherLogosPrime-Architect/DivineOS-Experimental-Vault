"""change-card: how the recent history of the files a change touches reads. Report only; decides nothing."""

from __future__ import annotations

from pathlib import Path

import click

from divineos.cli._helpers import _safe_echo


def register(cli: click.Group) -> None:
    @cli.command("change-card")
    @click.argument("paths", nargs=-1, required=True)
    @click.option("--ref", default="origin/main", show_default=True, help="the history to read")
    @click.option(
        "--repo", default=".", type=click.Path(exists=True, file_okay=False, path_type=Path)
    )
    def change_card_cmd(paths: tuple[str, ...], ref: str, repo: Path) -> None:
        """Show the history card for these repo-relative files (merged work only, not wired into any gate)."""
        from divineos.core import change_card as cc

        try:
            card = cc.card_for(list(paths), repo, ref=ref)
        except cc.CardError as exc:
            raise click.ClickException(f"the history could not be read: {exc}") from exc
        _safe_echo(cc.render(card))
