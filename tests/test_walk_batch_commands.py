"""The walk's ceremony runs through the house and my hands only think: `walk wear-all` and `walk apply-file`.

2026-12-14. Dad, 7:10 PM: "What good is a door that stops you and forces you to do something YOU COULD HAVE THE HOUSE DO
THROUGH FUCKING AUTOMATION?!!" Five walks that evening cost about a hundred separate commands (open, wear each lens, apply
each finding, close). The thinking was a tenth of it. These two commands are loops over the SAME `wear_lens`,
`apply_lens` and `exclude_lens` the single commands use, so every refusal rule (a delivery before an apply, four
consecutive words of the lens's own text, the lens question) runs per finding. Nothing here writes, suggests or defaults
a finding.

Walk walk-4ed55555d7f0 pinned here:
- Dijkstra: applying a file equals applying the same entries one by one, in file order.
- Dillahunty: a batch cannot become the one-pass walk I was corrected for on 2026-09-29: findings that quote nothing are
  refused for their lens, and identical findings are refused at the file.
- Hoare: an entry ends applied, refused with a reason, or unreadable; an unreadable file applies nothing; --close closes
  only when every lens is accounted for.
- Einstein: a one-lens walk, and a lens the walk did not seat, behave as the single commands do.
- Angelou: the help shows the shape of an entry with empty fields and no sample sentence, so nothing offered looks like a
  finding to copy.
- Breaker: the door's own remedy text names these commands, so the shorter road is the one the house hands me.
"""

from __future__ import annotations

import json

from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import council_walk as cw
from divineos.core import work_item_doorman as doorman


def _open(
    problem: str = "how a door should hand over its paperwork without me carrying it",
) -> tuple[str, list[str]]:
    result = cw.open_walk(problem, scope=())
    return result["walk_id"], list(result["lenses"])


def _run(*args: str):
    return CliRunner().invoke(cli, list(args), catch_exceptions=False)


def _method_and_quote(lens_text: str) -> tuple[str, str]:
    """The first method's name in square brackets, and six consecutive words from the description printed under it.

    That is exactly what the house rule asks of a finding: name ONE methodology as spelled, and quote its own words."""
    lines = lens_text.splitlines()
    for i, line in enumerate(lines):
        stripped = line.strip()
        if line.startswith("  [") and stripped.endswith("]"):
            for under in lines[i + 1 :]:
                if (
                    under.startswith("      ")
                    and not under.lstrip().startswith("-")
                    and len(under.split()) >= 8
                ):
                    return stripped[1:-1], " ".join(under.split()[:6])
    raise AssertionError("no method with a description line found in the lens text")


def _finding_for(lens: str, lens_text: str, n: int, tag: str = "") -> str:
    method, quote = _method_and_quote(lens_text)
    return (
        f"[{method}] {quote} is the part that matters for piece number {n}{tag}, "
        f"because the house can carry the ceremony and I carry the reading of {lens}."
    )


def _entries(walk_id: str, lenses: list[str], *, tag: str = "") -> list[dict]:
    """One genuinely different finding per lens, each naming a method and quoting that lens's own words."""
    out = []
    for n, lens in enumerate(lenses):
        text = cw.wear_lens(walk_id, lens)
        out.append({"lens": lens, "question": 1, "finding": _finding_for(lens, text, n, tag)})
    return out


def _file(tmp_path, entries) -> str:
    path = tmp_path / "findings.json"
    path.write_text(json.dumps(entries), encoding="utf-8")
    return str(path)


def test_wear_all_puts_every_open_lens_on_and_prints_each_method():
    walk_id, lenses = _open()
    result = _run("walk", "wear-all", walk_id)
    assert result.exit_code == 0
    for lens in lenses:
        assert lens in result.output
    assert "mine" in result.output  # the label still says the reading and thinking are mine


def test_a_file_of_findings_applies_each_one_and_closes_the_walk(tmp_path):
    walk_id, lenses = _open()
    entries = _entries(walk_id, lenses, tag=" in the closing walk")
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries), "--close")
    assert result.exit_code == 0, result.output
    assert cw.status(walk_id)["closed"] is True, result.output
    assert "came in through a file" in result.output


def test_applying_a_file_leaves_the_walk_as_applying_the_same_entries_one_by_one_would(tmp_path):
    """Dijkstra's invariant: equivalence with the single commands."""
    walk_a, lenses_a = _open("a problem about one of two equal walks, the batch way")
    entries_a = _entries(walk_a, lenses_a)
    _run("walk", "apply-file", walk_a, "--file", _file(tmp_path, entries_a))

    walk_b, lenses_b = _open("a problem about one of two equal walks, the one by one way")
    entries_b = _entries(walk_b, lenses_b)
    for entry in entries_b:
        _run(
            "walk",
            "apply",
            walk_b,
            entry["lens"],
            "--question",
            str(entry["question"]),
            "--finding",
            entry["finding"],
        )
    a, b = cw.status(walk_a), cw.status(walk_b)
    assert b["findings"] == len(lenses_b), (
        "the one-by-one control must really have applied them all"
    )
    assert (a["findings"], a["excluded"], len(a["open_lenses"])) == (
        b["findings"],
        b["excluded"],
        len(b["open_lenses"]),
    )


def test_a_finding_that_quotes_nothing_is_refused_for_its_lens_alone_and_the_rest_still_apply(
    tmp_path,
):
    walk_id, lenses = _open()
    entries = _entries(walk_id, lenses)
    entries[0]["finding"] = (
        "I think this is fine and nothing about it needs to change at all today."
    )
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries), "--close")
    st = cw.status(walk_id)
    assert st["closed"] is False, "a partial batch must never close the walk"
    assert entries[0]["lens"] in result.output
    assert st["findings"] == len(lenses) - 1
    assert "remain" in result.output


def test_nine_findings_with_no_quote_from_the_lenses_apply_nothing(tmp_path):
    """The one-pass walk: one sentence per lens, no lens read."""
    walk_id, lenses = _open()
    entries = [
        {
            "lens": lens,
            "question": 1,
            "finding": f"looks fine to me for reason number {n} and that is all",
        }
        for n, lens in enumerate(lenses)
    ]
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries))
    assert "No such command" not in result.output, (
        "the command must exist and refuse each finding itself"
    )
    assert cw.status(walk_id)["findings"] == 0
    assert result.output.count("refused") >= len(lenses)


def test_two_entries_with_identical_text_are_refused_at_the_file(tmp_path):
    walk_id, lenses = _open()
    entries = _entries(walk_id, lenses)
    entries[1]["finding"] = entries[0]["finding"]
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries))
    assert cw.status(walk_id)["findings"] == len(lenses) - 1
    assert "identical" in result.output


def test_a_lens_the_walk_did_not_seat_is_refused_for_that_entry_alone(tmp_path):
    walk_id, lenses = _open()
    entries = _entries(walk_id, lenses)
    entries.append(
        {
            "lens": "NoSuchLens",
            "question": 1,
            "finding": "this lens was never seated on the walk at all",
        }
    )
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries))
    assert cw.status(walk_id)["findings"] == len(lenses)
    assert "NoSuchLens" in result.output


def test_a_file_that_cannot_be_read_applies_nothing_and_fails_loudly(tmp_path):
    walk_id, lenses = _open()
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    result = CliRunner().invoke(cli, ["walk", "apply-file", walk_id, "--file", str(bad)])
    assert result.exit_code != 0
    assert "No such command" not in result.output, (
        "the command must exist and refuse the file itself"
    )
    assert "could not" in result.output.lower()
    assert cw.status(walk_id)["findings"] == 0


def test_a_malformed_entry_is_named_and_the_others_still_apply(tmp_path):
    walk_id, lenses = _open()
    entries = _entries(walk_id, lenses)
    entries.append({"lens": lenses[0]})  # no finding, no exclude
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries))
    assert cw.status(walk_id)["findings"] == len(lenses)
    assert "malformed" in result.output or "could not be read as an entry" in result.output


def test_an_empty_file_applies_nothing_and_says_so(tmp_path):
    walk_id, _ = _open()
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, []))
    assert "nothing" in result.output.lower()
    assert cw.status(walk_id)["findings"] == 0


def test_an_exclusion_entry_goes_through_the_same_rule_as_the_single_command(tmp_path):
    walk_id, lenses = _open()
    method, quote = _method_and_quote(cw.wear_lens(walk_id, lenses[0]))
    cw.wear_lens(walk_id, lenses[1])
    entries = [
        {
            "lens": lenses[0],
            "question": 1,
            "exclude": f"[{method}] {quote} asks about a database migration and the piece is a one-line change to a help string, so it does not apply here",
        },
        {"lens": lenses[1], "question": 1, "exclude": "not relevant here at all"},
    ]
    result = _run("walk", "apply-file", walk_id, "--file", _file(tmp_path, entries))
    assert cw.status(walk_id)["excluded"] == 1, result.output
    assert lenses[1] in result.output, (
        "a short reason is refused by the same minimum the single command has"
    )


def test_the_help_shows_the_shape_of_an_entry_and_no_sample_sentence():
    result = _run("walk", "apply-file", "--help")
    assert '"finding": ""' in result.output, "empty fields, so there is nothing to copy"
    assert "for example" not in result.output.lower()


def test_the_doors_own_remedy_text_hands_me_the_two_commands():
    text = doorman._refusal_text("wi-walk-1", ("src/a.py",), ["council walk"], opened_now=True)
    assert "wear-all" in text and "apply-file" in text
