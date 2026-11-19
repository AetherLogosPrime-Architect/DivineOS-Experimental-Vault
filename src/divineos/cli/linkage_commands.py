"""CLI: divineos linkage -- the memory link's vector drawer.

    divineos linkage warm     fill the drawer for every item the link can surface
    divineos linkage status   how full the drawer is, and whether the link can run

The memory link reads item vectors from the drawer and never computes them at
reply time (core/vector_drawer.py). When it reports items with no stored vector,
this is the command it names.
"""

from __future__ import annotations

import click


def _letter_index_status() -> None:
    """What the letter passage index holds, and whether it can be searched. The check
    is the one the compose path uses, so status cannot say fine where a turn would say
    it could not look."""
    import sqlite3

    import numpy as np

    from divineos.core import letter_passages

    _, problem = letter_passages.best_letters(np.ones(384, dtype=np.float32), k=1)
    if problem and "different vector size" not in problem:
        click.secho(f"letter index: CANNOT SEARCH: {problem}", fg="red")
        return
    conn = sqlite3.connect(f"file:{letter_passages.db_path().as_posix()}?mode=ro", uri=True)
    try:
        passages = conn.execute("SELECT COUNT(*) FROM passages").fetchone()[0]
        letters = conn.execute("SELECT COUNT(DISTINCT letter_id) FROM passages").fetchone()[0]
    finally:
        conn.close()
    click.echo(f"letter index: {letters} letters as {passages} passages")
    stale = letter_passages.staleness()
    if stale:
        click.secho(f"letter index: {stale}", fg="yellow")


def register(cli: click.Group) -> None:
    @cli.group("linkage", invoke_without_command=True)
    @click.pass_context
    def linkage_group(ctx: click.Context) -> None:
        """The memory link's vector drawer: fill it, and see how full it is."""
        if ctx.invoked_subcommand is None:
            click.echo(ctx.get_help())

    @linkage_group.command("warm")
    def warm_cmd() -> None:
        """Compute and store a vector for every item that has none yet."""
        from divineos.core import memory_linkage_retriever, vector_drawer

        click.echo(f"drawer: {vector_drawer.drawer_path()}")

        def progress(done: int, total: int) -> None:
            click.echo(f"  {done}/{total}")

        out = memory_linkage_retriever.warm(progress)
        click.secho(
            f"[+] {out['computed']} computed, {out['already']} already stored, "
            f"{out['asked']} items in all.",
            fg="green",
        )
        click.secho(
            f"[+] letters: {out['letters']} indexed as {out['letter_passages']} passages.",
            fg="green" if out["letter_passages"] else "red",
        )

    @linkage_group.command("status")
    def status_cmd() -> None:
        """Whether the link can run here, and how many items it would search."""
        from divineos.core import light_embedder, memory_linkage_retriever, vector_drawer

        ok, why = light_embedder.available()
        click.echo(f"embedder: {'ok' if ok else 'CANNOT RUN: ' + why}")
        click.echo(f"drawer:   {vector_drawer.drawer_path()}")
        memory_linkage_retriever._EMBEDDING_CACHE.clear()
        memory_linkage_retriever._ensure_cache()
        counts = {k: len(v) for k, v in memory_linkage_retriever._EMBEDDING_CACHE.items()}
        state = memory_linkage_retriever.lane_state()
        click.echo(f"searchable items by source: {counts}")
        if state.get("drawer_error"):
            raise click.ClickException(f"the drawer could not be read: {state['drawer_error']}")
        click.echo(f"items with no stored vector: {state.get('missing', 0)}")
        _letter_index_status()

    @linkage_group.command("why")
    @click.argument("words", nargs=-1, required=True)
    @click.option("--misses", default=4, show_default=True, help="Nearest items below the bar.")
    def why_cmd(words: tuple[str, ...], misses: int) -> None:
        """Show why items arrive for a turn: the scores each one was given.

        Pass the words of the turn. Read-only: nothing is primed, stored or fed back,
        so asking never changes what arrives next. It runs on exactly the words
        given, without the hidden recent context the live link adds, and a fresh run
        has no priming, so a match the live link reached through priming may show
        here as a plain miss. It shows numbers and the first line of the chunk that
        was compared, not a story about meaning.
        """
        from divineos.core import (
            light_embedder,
            memory_linkage_retriever,
            memory_linkage_retriever_v2,
        )

        ok, why = light_embedder.available()
        if not ok:
            raise click.ClickException(f"cannot run: {why}")
        memory_linkage_retriever._EMBEDDING_CACHE.clear()
        memory_linkage_retriever._ensure_cache()
        state = memory_linkage_retriever.lane_state()
        if state.get("drawer_error"):
            raise click.ClickException(f"the drawer could not be read: {state['drawer_error']}")
        sources = memory_linkage_retriever_v2.explain_turn(" ".join(words), None, misses)
        if not sources:
            raise click.ClickException("nothing was scored: no words, or no searchable items")
        for source in sources:
            click.echo(f"\n{source['source']}: {source['items']} items, bar {source['bar']:.2f}")
            for row in source["rows"]:  # type: ignore[attr-defined]
                mark = "SHOWN" if row["surfaced"] else ("cut " if row["passed"] else "miss")
                click.echo(
                    f"  {mark} sim {row['similarity']:.2f}  imp {row['importance']:.2f}  "
                    f"age {row['recency_days']}d  rank {row['rank']:.2f}  "
                    f"chunk {row['chunk_chars']} chars"
                )
                click.echo(f"       {row['title'][:90]}")
                click.echo(f"       > {row['first_line']}")

    @linkage_group.command("probe-tail")
    def probe_tail_cmd() -> None:
        """The exam nobody writes: does the link read the END of a long lesson?

        For every long knowledge entry it asks, in the entry's own words, a sentence from the
        start (the control) and one from past the point the matcher stops reading. The gap
        between how often each brings the lesson back is the cutoff, measured on the real
        store with no author and nothing tuned. Read-only. Counts arrival only.
        """
        import json
        import time

        from divineos.core import link_scoreboard, memory_linkage_retriever
        from divineos.core.sample_honesty import sample_quality

        started = time.perf_counter()
        try:
            report = link_scoreboard.run_probe_live()
        except RuntimeError as exc:
            raise click.ClickException(str(exc)) from exc
        seconds = round(time.perf_counter() - started, 1)
        cold = int(memory_linkage_retriever.lane_state().get("missing", 0) or 0)

        def pct(rate: float | None) -> str:
            return "n/a" if rate is None else f"{rate:.0%}"

        def span(hits: int) -> str:
            # The house's one ruler: the rate with its interval and how much of the lessons that
            # HAVE a tail were actually probed, so no rate leaves here without how little it may know.
            # The population is those long lessons, never the whole store (the first version used every
            # skipped short lesson too and printed a coverage the probe was never about).
            if report.entries == 0:
                return "n/a"
            population = max(report.long_total, report.entries)
            return sample_quality(hits, report.entries, population).honest_summary()

        click.echo(
            f"Of {report.entries} long lessons, a sentence from the start brought the lesson back "
            f"{report.head_hits} times ({pct(report.head_rate)}), and a sentence from past the point "
            f"the matcher stops reading brought it back {report.tail_hits} times ({pct(report.tail_rate)})."
        )
        click.echo(
            "Nobody wrote these sentences: they were taken from the lessons themselves, in their own words."
        )
        click.echo(
            f"With this many questions: start {span(report.head_hits)}; "
            f"past the cutoff {span(report.tail_hits)}."
        )
        if cold:
            click.echo(
                f"WARNING: {cold} item(s) have no stored vector. Run `divineos linkage warm` and probe again."
            )
        click.echo(
            f"{report.entries} lessons probed, {report.skipped} skipped (too short or no usable sentence), "
            f"could not look {report.could_not_look}; {seconds}s"
        )
        from divineos.core.paths import divineos_home

        row = {
            "at": time.time(),
            "entries": report.entries,
            "head_hits": report.head_hits,
            "tail_hits": report.tail_hits,
            "skipped": report.skipped,
            "could_not_look": report.could_not_look,
        }
        with (divineos_home() / "link_scoreboard_runs.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
