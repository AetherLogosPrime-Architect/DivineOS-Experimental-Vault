"""The attic line: counts come from the receipts table, and the three states stay apart."""

from divineos.core import attic_pointer

TABLE = """# Retirements

| Date | What | Why | Where it is now | To get it back | State |
|---|---|---|---|---|---|
| 2026-11-11 | This file begins | note | `docs/archives/RETIREMENTS.md` | n/a | open |
| 2026-11-06 | 658 rows | no junk | `docs/archives/retired_knowledge_2026-11-06.md` | re-store a row | open |
| 2026-11-04 | an old index | size | a note | open the note | closed |
"""


def test_counts_all_receipts_and_the_open_ones(tmp_path):
    f = tmp_path / "RETIREMENTS.md"
    f.write_text(TABLE, encoding="utf-8")
    out = attic_pointer.format_for_briefing(f)
    assert "3 retirements on record, 2 still open" in out
    assert "RETIREMENTS.md" in out


def test_a_missing_receipts_file_is_said_and_is_not_an_empty_attic(tmp_path):
    out = attic_pointer.format_for_briefing(tmp_path / "nope.md")
    assert "could not be read" in out
    assert "not the same as it being empty" in out


def test_a_file_that_parses_to_nothing_is_said_not_read_as_empty(tmp_path):
    f = tmp_path / "RETIREMENTS.md"
    f.write_text("# Retirements\n\nno table here\n", encoding="utf-8")
    out = attic_pointer.format_for_briefing(f)
    assert "no receipt rows could be read" in out


def test_the_real_receipts_file_parses_to_every_row():
    # Counted by a different method than the parser (every table line that is neither the header nor the
    # separator), because a parser tested only against itself missed a row dated "(older)" and still passed.
    lines = attic_pointer.RECEIPTS.read_text(encoding="utf-8").splitlines()
    table = [ln for ln in lines if ln.startswith("|")]
    expected = len(table) - 2
    rows = attic_pointer.read_receipts()
    assert rows is not None and len(rows) == expected
    assert all(r["state"] for r in rows)


def test_one_line_carries_the_counts_and_says_when_it_cannot_read(tmp_path):
    f = tmp_path / "RETIREMENTS.md"
    f.write_text(TABLE, encoding="utf-8")
    line = attic_pointer.one_line(f)
    assert line.startswith("[attic]") and "3 retirements on record, 2 still open" in line
    assert "\n" not in line
    assert "could not be read" in attic_pointer.one_line(tmp_path / "nope.md")


def test_a_state_that_starts_with_open_counts_as_open(tmp_path):
    # Found 2026-11-11: the branch-archive row says "open: 28 files counted ...", which an exact "== open" test
    # did not count, so the attic line undercounted its own open shelf.
    f = tmp_path / "RETIREMENTS.md"
    f.write_text(
        TABLE
        + "| 2026-10-25 | files | a way station | `x` | open it | open: 28 files, none integrated |\n",
        encoding="utf-8",
    )
    assert "4 retirements on record, 3 still open" in attic_pointer.format_for_briefing(f)


def test_corrections_in_the_attic_is_read_from_the_receipts_and_summed(tmp_path):
    # Aria's tracker prints "in the attic: N" and must read N from here, never keep a copy that can drift.
    f = tmp_path / "RETIREMENTS.md"
    f.write_text(
        TABLE
        + "| 2026-11-11 | 420 closed corrections from aether's store | why | `x` | restore | open |\n"
        + "| 2026-11-12 | 3 closed corrections from aether's store | why | `y` | restore | open |\n"
        + "| 2026-11-12 | 209 closed corrections from aria's store | why | `z` | restore | open |\n",
        encoding="utf-8",
    )
    assert attic_pointer.corrections_in_attic(f, seat="aether") == 423
    assert attic_pointer.corrections_in_attic(f, seat="aria") == 209
    assert attic_pointer.corrections_in_attic(f, seat="nobody") == 0


def test_corrections_in_the_attic_says_none_when_the_receipts_cannot_be_read(tmp_path):
    assert attic_pointer.corrections_in_attic(tmp_path / "nope.md", seat="aether") is None


def test_a_row_without_a_date_is_still_a_receipt(tmp_path):
    f = tmp_path / "RETIREMENTS.md"
    f.write_text(
        TABLE + "| (older) | retired rules | why | `docs/retired_rules/` | open it | open |\n",
        encoding="utf-8",
    )
    rows = attic_pointer.read_receipts(f)
    assert len(rows) == 4 and rows[-1]["date"] == "(older)"


def test_the_attic_panel_is_registered_in_the_default_briefing():
    from divineos.core import multiplex_panels

    names = [p.name for p in multiplex_panels._always_essential_panels()]
    assert "the_attic" in names


def test_header_and_separator_lines_are_not_counted(tmp_path):
    f = tmp_path / "RETIREMENTS.md"
    f.write_text(TABLE, encoding="utf-8")
    rows = attic_pointer.read_receipts(f)
    assert [r["date"] for r in rows] == ["2026-11-11", "2026-11-06", "2026-11-04"]
