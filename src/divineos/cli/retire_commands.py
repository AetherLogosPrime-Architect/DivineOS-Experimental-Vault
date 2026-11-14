"""CLI: divineos retire-corrections [--dry-run] [--restore ARCHIVE].

Moves closed correction rows (INTEGRATED, MISFILED) out of the live store into a verified archive with a
whole-store snapshot and a receipt, in one order or not at all. The work is in core/retire_rows.py; this only
reads the paths and says in plain words what happened. Design: docs/drafts/retire_closed_rows_with_a_receipt_and_a_pointer_draft_2026-11-11.md
"""

from __future__ import annotations

import time
from pathlib import Path

import click

from divineos.core import retire_rows
from divineos.core.andrew_correction_tracker import _db_path
from divineos.core.paths import divineos_home

_REPO = Path(__file__).resolve().parents[3]
_ARCHIVES = _REPO / "docs" / "archives"
_RECEIPTS = _ARCHIVES / "RETIREMENTS.md"
_SNAPSHOTS = Path.home() / ".divineos-shared" / "workbench"


def _seat() -> str:
    """Which seat's store this is, from the data home's name: the shared default is Aether's."""
    name = divineos_home().name.removeprefix(".divineos").lstrip("-")
    return name or "aether"


def register(cli: click.Group) -> None:
    @cli.command("retire-corrections")
    @click.option("--dry-run", is_flag=True, help="Say what would move and change nothing.")
    @click.option(
        "--restore",
        "restore_from",
        type=click.Path(exists=True, dir_okay=False, path_type=Path),
        help="Put the rows of an archive file back into the store.",
    )
    @click.option(
        "--skip",
        "skip",
        default="",
        help="Comma-separated ids to keep in the store (closes that were read and do not hold).",
    )
    def retire_corrections(dry_run: bool, restore_from: Path | None, skip: str) -> None:
        """Move closed corrections to the attic, with a snapshot and a receipt (or bring them back)."""
        db = _db_path()
        try:
            skip_ids = {int(p) for p in skip.replace(" ", "").split(",") if p}
        except ValueError as exc:
            raise click.ClickException(f"--skip wants ids separated by commas: {exc}") from exc
        try:
            if restore_from is not None:
                n = retire_rows.restore(db, restore_from)
                click.echo(f"[+] Put {n} rows back into the store from {restore_from.name}.")
                click.echo(
                    "    Mark its line in docs/archives/RETIREMENTS.md closed by hand: the receipt does not know."
                )
                return
            out = retire_rows.retire(
                db,
                seat=_seat(),
                archive_dir=_ARCHIVES,
                receipts_path=_RECEIPTS,
                snapshot_dir=_SNAPSHOTS,
                stamp=time.strftime("%Y-%m-%d"),
                dry_run=dry_run,
                repo_root=_REPO,
                skip_ids=skip_ids,
            )
        except retire_rows.RetireError as exc:
            raise click.ClickException(str(exc)) from exc
        if out.get("skipped"):
            click.echo(f"    Kept in the store on purpose (skipped): {out['skipped']}")
        if out.get("skip_not_closed"):
            click.echo(
                f"    NOTE: these --skip ids are not closed rows, so there was nothing to skip: {out['skip_not_closed']}"
            )
        if dry_run or out["retired"] == 0:
            click.echo(
                f"[*] {out['would_retire']} closed corrections would move. Nothing was changed."
            )
            dead = out.get("dead_pointers") or {}
            if dead:
                click.echo(
                    f"    {len(dead)} of them point at a file that no longer exists, so that close was never really checked:"
                )
                top = retire_rows.concentrated_on(dead)
                if top:
                    click.echo(
                        f"    NOTE: {top[1]} of those cite one file, {top[0]}. When a count is mostly one file, "
                        "suspect the check and look at that file first."
                    )
                for row_id, paths in sorted(dead.items()):
                    click.echo(f"      #{row_id}: {', '.join(paths)}")
            return
        click.echo(f"[+] Moved {out['retired']} closed corrections to {out['archive']}")
        click.echo(f"    Whole store, as it was, kept at {out['snapshot']}")
        click.echo(
            "    One receipt line added to docs/archives/RETIREMENTS.md; it stays open until the shelf is dealt with."
        )
        click.echo(
            f"    To bring them back: divineos retire-corrections --restore {out['archive']}"
        )
