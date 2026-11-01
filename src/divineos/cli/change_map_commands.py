"""CLI: divineos change-map -- ask the saved Change Map "do we already have it?".

divineos change-map find "interactive website"   which changes touch these words
divineos change-map show 512                     one change, as the map describes it
"""

from __future__ import annotations

import click


def register(cli: click.Group) -> None:
    @cli.group("change-map", invoke_without_command=True)
    @click.pass_context
    def change_map_group(ctx: click.Context) -> None:
        """Ask the saved Change Map: do we already have it?"""
        if ctx.invoked_subcommand is None:
            click.echo(ctx.get_help())

    @change_map_group.command("find")
    @click.argument("question", nargs=-1, required=True)
    def find_cmd(question: tuple[str, ...]) -> None:
        """Which changes touch these words, best match first."""
        from divineos.core import change_map_find

        try:
            hits, as_of = change_map_find.find(" ".join(question))
        except FileNotFoundError:
            raise click.ClickException(
                f"no saved Change Map at {change_map_find.data_path()}; it has not been saved here"
            )
        click.echo(
            f"[map taken {as_of}; older changes are set in stone, newer ones may be missing]"
        )
        if not hits:
            click.echo("no change in the map matches those words (a lexical scan: try other words)")
            return
        if hits[0][0] < 2:
            click.echo(
                "only weak matches below (one word in a description each): "
                "most likely we do not have it, but read them before building"
            )
        for score, pr, words in hits:
            click.echo(f"#{pr['n']} [{pr.get('s', '?')}] {pr.get('t', '')}")
            click.echo(f"    what it did: {pr.get('did', '')}")
            click.echo(f"    matched: {', '.join(words)}")

    @change_map_group.command("show")
    @click.argument("number", type=int)
    def show_cmd(number: int) -> None:
        """One change by its number."""
        from divineos.core import change_map_find

        try:
            pr, as_of = change_map_find.show(number)
        except FileNotFoundError:
            raise click.ClickException(f"no saved Change Map at {change_map_find.data_path()}")
        click.echo(f"[map taken {as_of}]")
        if pr is None:
            click.echo(f"#{number} is not in the map (it may be newer than the map)")
            return
        click.echo(f"#{pr['n']} [{pr.get('s', '?')}] {pr.get('t', '')}")
        click.echo(f"    what it is: {pr.get('is', '')}")
        click.echo(f"    what it did: {pr.get('did', '')}")
