"""The tail probe states its rates through the house's one honesty ruler, with the interval and the coverage.

WHY THIS EXISTS. `core/sample_honesty.py` (Wilson interval plus how much of the population the sample covered)
was built after a "60 percent real" claim rested on 10 of 3,603, and nothing called it. Meanwhile the probe
(`linkage probe-tail`) carried its own private `wilson()` doing the same arithmetic, so the same ruler existed
twice and the better one was unplugged. 2026-11-19: the probe asks `sample_quality(...).honest_summary()` and the
private copy is gone, so there is ONE ruler and a number cannot leave the probe without its interval and its
coverage (how many of the candidates were actually probed).

WHAT IS PINNED:
  * the printed line carries the interval and "sample N of M" for both rates, from the real command path;
  * a probe of zero long lessons prints n/a and does not crash the ruler (it refuses a sample of zero);
  * the scoreboard module no longer defines its own interval (one ruler, not two).
The live probe on the real store is run separately as the use, and leaves its own row in the run log.
"""

from __future__ import annotations

from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import link_scoreboard
from divineos.core.link_scoreboard import ProbeReport


def _run(monkeypatch, report: ProbeReport) -> str:
    monkeypatch.setattr(link_scoreboard, "run_probe_live", lambda: report)
    result = CliRunner().invoke(cli, ["linkage", "probe-tail"])
    assert result.exit_code == 0, result.output
    return result.output


def test_the_printed_rates_carry_their_interval_and_their_coverage(monkeypatch) -> None:
    out = _run(
        monkeypatch,
        ProbeReport(
            entries=40, head_hits=37, tail_hits=7, skipped=60, could_not_look=0, long_total=50
        ),
    )
    # 40 probed of 50 lessons long enough to have a tail: coverage is stated, not implied, and the 60 skipped
    # entries (mostly short ones) are NOT part of the population
    assert "sample 40 of 50" in out
    assert "80.0% coverage" in out
    assert "95% CI" in out
    # both rates appear with their point estimates: 37/40 = 92.5%, 7/40 = 17.5%
    assert "92.5% point estimate" in out
    assert "17.5% point estimate" in out


def test_the_population_counts_only_lessons_long_enough_to_have_a_tail() -> None:
    # Through the real run_probe, not a hand-built report: two long lessons, three short ones.
    long_text = (
        "This is a sentence long enough to be used as a probe sentence here. " * 30
    ).strip()
    short_text = "A short lesson with nothing past the cutoff."
    entries = [
        ("knowledge-a", long_text),
        ("knowledge-b", long_text),
        ("knowledge-c", short_text),
        ("knowledge-d", short_text),
        ("knowledge-e", short_text),
    ]
    report = link_scoreboard.run_probe(entries, lambda sentence: [])
    assert report.long_total == 2
    assert report.skipped == 3  # the three short ones: skipped, and NOT in the population


def test_a_probe_of_nothing_prints_not_available_and_does_not_crash(monkeypatch) -> None:
    out = _run(monkeypatch, ProbeReport(entries=0, head_hits=0, tail_hits=0, skipped=5))
    assert "n/a" in out


def test_the_scoreboard_no_longer_carries_a_private_interval() -> None:
    assert not hasattr(link_scoreboard, "wilson")
