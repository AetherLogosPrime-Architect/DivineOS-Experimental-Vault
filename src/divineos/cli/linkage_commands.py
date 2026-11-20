"""CLI: divineos linkage -- the memory link's vector drawer.

    divineos linkage warm     fill the drawer for every item the link can surface
    divineos linkage status   how full the drawer is, and whether the link can run

The memory link reads item vectors from the drawer and never computes them at
reply time (core/vector_drawer.py). When it reports items with no stored vector,
this is the command it names.
"""

from __future__ import annotations

import click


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
        # Nonzero means a row on his grief shelf has no stored vector, so the moment lane checks
        # it for the same words but cannot check it for nearness until `linkage warm` is run.
        click.echo(
            f"grief-shelf rows with no stored vector (nearness not checked at load): "
            f"{state.get('held_unvectored', 0)}"
        )
        # Rows his shelf kept out of the two lanes that read his whole log and his open list (Dad,
        # 2026-11-19). A quiet lane must never read as an empty one: if the shelf is not empty and
        # both numbers are zero, the check is not matching anything.
        click.echo(
            f"rows kept out for his shelf: corrections lane "
            f"{state.get('corrections_skipped_for_shelf', 0)}, worklist lane "
            f"{state.get('worklist_skipped_for_shelf', 0)}"
        )
        # The second line's pain signal: nonzero means somebody tried to mark something that reads
        # as loss. Never the words, only the count (walk-5fa33c17ed13).
        click.echo(
            f"moment marks refused by the grief guard: {memory_linkage_retriever.second_line_refusals()}"
        )

    @linkage_group.command("mark-moment")
    @click.argument("moment_id")
    def mark_moment_cmd(moment_id: str) -> None:
        """Let the memory link bring a saved moment back (runs the grief guards once, here)."""
        from divineos.core import memory_linkage_retriever

        out = memory_linkage_retriever.mark_moment(moment_id)
        if not out.ok:
            raise click.ClickException(f"not marked: {out.reason}")
        click.secho(f"[+] {moment_id} marked", fg="green")

    @linkage_group.command("unmark-moment")
    @click.argument("moment_id")
    def unmark_moment_cmd(moment_id: str) -> None:
        """Stop the memory link bringing a moment back, at once."""
        from divineos.core import memory_linkage_retriever

        if not memory_linkage_retriever.unmark_moment(moment_id):
            raise click.ClickException(f"no such moment: {moment_id}")
        click.secho(f"[+] {moment_id} unmarked", fg="green")

    @linkage_group.group("moment-links")
    def moment_links_group() -> None:
        """Link a saved moment to the lessons of his it belongs to (per seat)."""

    def _seat() -> str:
        from pathlib import Path

        from divineos.core import his_lessons_shelf

        return his_lessons_shelf.seat(Path.cwd())

    @moment_links_group.command("propose")
    @click.argument("moment_id")
    def propose_cmd(moment_id: str) -> None:
        """Lessons of his this moment is near (top three at the shelf's floor), to confirm or drop."""
        from divineos.core import moment_links

        if not moment_links.is_marked(moment_id):
            click.echo(
                "this moment is not marked for the memory link (or does not exist), so nothing "
                f"was read or proposed. To bring it in on purpose: divineos linkage mark-moment {moment_id}"
            )
            return
        out = moment_links.propose(moment_id, _seat())
        if not out.proposed:
            click.echo(
                "no lesson of his reaches the shelf's floor for this moment: stored unlinked."
            )
        for p in out.proposed:
            click.echo(f"{p.link_id}  {p.score:.2f}  [{p.lesson.kind}] {p.lesson.words[:140]}")
        for s in out.skipped:
            click.echo(f"  skipped ({s.reason}) {s.score:.2f}  {s.line[:100]}")
        if out.proposed:
            click.echo("confirm or drop each: moment-links confirm <id> / decline <id>")

    @moment_links_group.command("confirm")
    @click.argument("link_id")
    def confirm_cmd(link_id: str) -> None:
        """Make a proposed link live: only a confirmed link is ever read."""
        from divineos.core import moment_links

        moment_links.confirm(link_id)
        click.echo(f"[+] {link_id} confirmed")

    @moment_links_group.command("decline")
    @click.argument("link_id")
    def decline_cmd(link_id: str) -> None:
        """Drop a proposed link; it is kept, and never offered again."""
        from divineos.core import moment_links

        moment_links.decline(link_id)
        click.echo(f"[+] {link_id} declined")

    @moment_links_group.command("orphans")
    def orphans_cmd() -> None:
        """Confirmed links whose lesson no longer resolves."""
        from divineos.core import moment_links

        n = moment_links.orphan_count(_seat())
        click.echo(
            f"{n} confirmed link(s) resolve to no lesson" + (" -- look at these" if n else "")
        )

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

    @linkage_group.command("score")
    @click.argument("casefile", type=click.Path(exists=True, dir_okay=False))
    def score_cmd(casefile: str) -> None:
        """Score the link on a file of sentences, each paired with the lesson that should arrive.

        Read-only, like ``why``. A lesson counts only if it ARRIVES (is among the few the
        live link shows), not if it merely clears the bar. A failed look is counted apart
        and fails the run; it is never read as a miss. Counts arrival only, never whether
        my next sentence changed. Format and sealing: docs/link_scoreboard/.
        """
        import json
        import time
        from pathlib import Path

        from divineos.core import link_scoreboard, memory_linkage_retriever

        path = Path(casefile)
        cases = json.loads(path.read_text(encoding="utf-8"))
        started = time.perf_counter()
        try:
            report = link_scoreboard.run_live(cases)
        except link_scoreboard.ScoreboardCaseError as exc:
            raise click.ClickException(f"the case file cannot grade anything: {exc}") from exc
        except RuntimeError as exc:
            raise click.ClickException(str(exc)) from exc
        seconds = round(time.perf_counter() - started, 1)
        file_hash = link_scoreboard.case_file_hash(cases)
        cold = int(memory_linkage_retriever.lane_state().get("missing", 0) or 0)
        contents = {
            item.id: item.content
            for items in memory_linkage_retriever._EMBEDDING_CACHE.values()
            for item in items
        }
        by_sentence = {c["sentence"]: c for c in cases}

        rate = report.hit_rate
        # First line: one plain sentence a layperson follows. The numbers sit underneath.
        click.echo(
            f"Of {report.positives} sentences I would really say, {report.hits} brought back "
            f"the right lesson; {report.false_arrivals} of {report.negatives} ordinary sentences "
            "brought back a lesson they should not have."
        )
        click.echo("This counts whether the lesson ARRIVES, not whether my next sentence changed.")
        if path.name.startswith("tuning"):
            click.echo(
                "This is the tuning set: tuned on, not graded on. Never quote it as a result."
            )
        if cold:
            click.echo(
                f"WARNING: {cold} item(s) have no stored vector, so a miss below may be a cold drawer "
                "and not the matching. Run `divineos linkage warm` and score again."
            )
        labels = {
            "hit": "ARRIVED                    ",
            "miss": "DID NOT ARRIVE            ",
            "clean": "nothing came back (right) ",
            "false-arrival": "ARRIVED WHERE IT SHOULD NOT",
            "could-not-look": "COULD NOT LOOK            ",
        }
        for d in report.details:
            tail = ""
            if d["state"] == "hit":
                wanted = [w.lower() for w in by_sentence[d["sentence"]]["expect"]]
                first = next(
                    (
                        i
                        for i in d["shown"]
                        if any(w in (contents.get(i) or "").lower() for w in wanted)
                    ),
                    None,
                )
                tail = f"  <- {(contents.get(first) or '')[:60]}" if first else ""
            elif d.get("passed_not_shown"):
                tail = "  (cleared the bar but was not among those shown)"
            if d.get("verbatim_in_store"):
                tail += "  [stored word for word: remembered, not matched]"
            click.echo(f"  {labels[d['state']]} {d['sentence'][:64]}{tail}")
        shown = (
            "n/a" if rate is None else f"{report.hits}/{report.hits + report.misses} = {rate:.0%}"
        )
        click.echo(
            f"arrived {shown}; false arrivals {report.false_arrivals}/{report.negatives}; "
            f"could not look {report.could_not_look}; {seconds}s; case file {file_hash[:12]}"
        )
        # Written so before and after stay comparable. Reader: the review of prereg-ee9031af6ad5
        # (owed: the sleep cycle runs this and reads the last two rows without anyone remembering).
        log = Path.home() / ".divineos" / "link_scoreboard_runs.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "t": time.time(),
            "file": path.name,
            "hash": file_hash,
            "arrived": report.hits,
            "positives": report.positives,
            "false_arrivals": report.false_arrivals,
            "negatives": report.negatives,
            "could_not_look": report.could_not_look,
            "seconds": seconds,
            "items_without_vectors": cold,
        }
        with log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        if not report.ok:
            raise click.ClickException(
                "some sentences could not be looked at, so this is not a result"
            )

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
        from pathlib import Path

        from divineos.core import link_scoreboard, memory_linkage_retriever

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
            interval = link_scoreboard.wilson(hits, report.entries)
            return "n/a" if interval is None else f"{interval[0]:.0%} to {interval[1]:.0%}"

        click.echo(
            f"Of {report.entries} long lessons, a sentence from the start brought the lesson back "
            f"{report.head_hits} times ({pct(report.head_rate)}), and a sentence from past the point "
            f"the matcher stops reading brought it back {report.tail_hits} times ({pct(report.tail_rate)})."
        )
        click.echo(
            "Nobody wrote these sentences: they were taken from the lessons themselves, in their own words."
        )
        click.echo(
            f"Give or take, with this many questions: start {span(report.head_hits)}, "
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
        log = Path.home() / ".divineos" / "link_scoreboard_runs.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "t": time.time(),
            "kind": "tail-probe",
            "entries": report.entries,
            "head_hits": report.head_hits,
            "tail_hits": report.tail_hits,
            "skipped": report.skipped,
            "could_not_look": report.could_not_look,
            "seconds": seconds,
            "items_without_vectors": cold,
        }
        with log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row) + "\n")
        if not report.ok:
            raise click.ClickException(
                "some lessons could not be looked at, so this is not a result"
            )
