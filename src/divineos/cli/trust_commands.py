"""CLI: divineos trust -- a record of whether an instrument's readings were checked and found true.

    divineos trust register <id> --kind <kind> --description "<what it reports>"
    divineos trust check <id> --outcome truthful|contradicted --evidence "<what I compared it to>"
    divineos trust list

`core/tool_trust.py` (2026-06-13, Dad's principle: tool trust is calibrated, never 100 percent, earned by checked
truthfulness) was a finished store with tests and no caller. This is the caller. The record is graded by me, so it is
a diary with arithmetic and not an audit; `list` says so every time, and the outside read is someone else's sample.
"""

from __future__ import annotations

import click

from divineos.core import tool_trust

_EVIDENCE_MIN = 20


def _standing(instrument_id: str) -> tuple[float, str]:
    """Score and tier for an instrument, or a plain refusal: an instrument that cannot be read has no standing to print."""
    score = tool_trust.trust_score(instrument_id)
    tier = tool_trust.tier(instrument_id)
    if score is None or tier is None:
        raise click.ClickException(f"could not read the standing of '{instrument_id.strip()}'.")
    return score, tier.value


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def register(cli: click.Group) -> None:
    @cli.group("trust", invoke_without_command=True)
    @click.pass_context
    def trust_group(ctx: click.Context) -> None:
        """Whether an instrument's readings were checked and found true."""
        if ctx.invoked_subcommand is None:
            click.echo(ctx.get_help())

    @trust_group.command("register")
    @click.argument("instrument_id")
    @click.option(
        "--kind", required=True, help="What sort of thing it is: script, hook, check, surface."
    )
    @click.option("--description", required=True, help="What it reports.")
    def register_cmd(instrument_id: str, kind: str, description: str) -> None:
        """Start an instrument on probation: it has earned nothing yet."""
        if tool_trust.register_instrument(instrument_id, kind, description):
            click.secho(f"[+] registered {instrument_id.strip()}: probation, 0 checks.", fg="green")
        else:
            click.echo(
                f"{instrument_id.strip()} is already registered (or the id, kind or description was empty)."
            )

    @trust_group.command("check")
    @click.argument("instrument_id")
    @click.option(
        "--outcome",
        required=True,
        type=click.Choice(["truthful", "contradicted"]),
        help="Did its reading match what I found when I checked the real thing?",
    )
    @click.option(
        "--evidence",
        required=True,
        help=f"What I compared the reading to ({_EVIDENCE_MIN} characters at least).",
    )
    def check_cmd(instrument_id: str, outcome: str, evidence: str) -> None:
        """Record one check of an instrument's reading against the real thing."""
        if len(evidence.strip()) < _EVIDENCE_MIN:
            raise click.ClickException(
                f"the evidence must be at least {_EVIDENCE_MIN} characters: say what you compared the reading to."
            )
        if instrument_id.strip() not in {i.instrument_id for i in tool_trust.list_all()}:
            raise click.ClickException(
                f"no instrument '{instrument_id.strip()}' is registered: register it first."
            )
        if not tool_trust.record_check(
            instrument_id, tool_trust.CheckOutcome(outcome.upper()), evidence
        ):
            raise click.ClickException("the check could not be recorded.")
        score, tier = _standing(instrument_id)
        click.secho(
            f"[+] recorded: {instrument_id.strip()} {outcome}; score {score:.2f}, tier {tier}.",
            fg="green",
        )

    @trust_group.command("list")
    def list_cmd() -> None:
        """Every instrument, with its checks, score and tier."""
        click.echo(
            "A record of checks I graded myself: a diary with arithmetic, not an audit. "
            "The outside read is someone else's sample."
        )
        instruments = tool_trust.list_all()
        if not instruments:
            click.echo(
                "EMPTY: no instrument is registered. That is not the same as every instrument being trusted."
            )
            return
        for i in instruments:
            score, tier = _standing(i.instrument_id)
            last = i.last_outcome.lower() if i.last_outcome else "never checked"
            click.echo(
                f"{i.instrument_id}  [{i.kind}]  {_plural(i.checks_total, 'check')}, "
                f"{i.checks_truthful} truthful, score {score:.2f}, tier {tier}, last: {last}"
            )
