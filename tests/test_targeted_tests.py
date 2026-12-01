"""Tests for the targeted test runner module.

Locked invariants:

1. Non-.py files return None (no tests run).
2. __init__.py files return None (no test convention), except the files in
   _SPECIAL_INIT_GUARDS (today: the cli main file, which maps to its guard).
3. Source file with matching test file returns that test path.
4. Source file without matching test file returns None.
5. Direct edit to a test file returns that test file.
6. Files outside src/divineos/ and outside tests/ return None.
7. Entry point handles empty/malformed stdin gracefully.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from divineos.hooks.targeted_tests import _find_repo_root, find_target_tests


def _make_fake_repo(tmp_path: Path) -> Path:
    """Create a minimal fake repo with src/divineos/ and tests/ subdirs."""
    (tmp_path / ".git").mkdir()
    (tmp_path / "src" / "divineos" / "core").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    return tmp_path


class TestFindRepoRoot:
    def test_finds_root_with_src_and_tests(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        deep = tmp_path / "src" / "divineos" / "core"
        result = _find_repo_root(deep)
        assert result is not None
        assert result.resolve() == tmp_path.resolve()

    def test_returns_none_when_nothing_matches(self, tmp_path: Path):
        lonely = tmp_path / "random" / "dir"
        lonely.mkdir(parents=True)
        result = _find_repo_root(lonely)
        # May find an ancestor repo in the test environment; just ensure
        # it's not the lonely dir itself
        assert result != lonely.resolve()


class TestFindTargetTests:
    def test_empty_path_returns_none(self):
        assert find_target_tests("") is None

    def test_non_py_file_returns_none(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        p = tmp_path / "src" / "divineos" / "core" / "foo.txt"
        p.write_text("", encoding="utf-8")
        assert find_target_tests(str(p)) is None

    def test_init_py_returns_none(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        p = tmp_path / "src" / "divineos" / "core" / "__init__.py"
        p.write_text("", encoding="utf-8")
        assert find_target_tests(str(p)) is None

    def test_cli_main_file_maps_to_the_wiring_test(self, tmp_path: Path):
        """The one __init__.py whose edit breaks every command is not skipped:
        it runs the wiring guard (2026-12-01, after a registration landed
        before its module existed)."""
        _make_fake_repo(tmp_path)
        (tmp_path / "src" / "divineos" / "cli").mkdir()
        main_file = tmp_path / "src" / "divineos" / "cli" / "__init__.py"
        main_file.write_text("", encoding="utf-8")
        guard = tmp_path / "tests" / "test_cli_wiring_discovered.py"
        guard.write_text("def test_ok(): pass", encoding="utf-8")

        result = find_target_tests(str(main_file))
        assert result is not None
        assert result.resolve() == guard.resolve()

    def test_cli_main_file_without_the_guard_returns_none(self, tmp_path: Path):
        """If the guard file is absent the mapper stays silent, not an error."""
        _make_fake_repo(tmp_path)
        (tmp_path / "src" / "divineos" / "cli").mkdir()
        main_file = tmp_path / "src" / "divineos" / "cli" / "__init__.py"
        main_file.write_text("", encoding="utf-8")

        assert find_target_tests(str(main_file)) is None

    def test_other_init_files_still_skip_even_with_the_guard_present(self, tmp_path: Path):
        """Only the cli main file is special; core/__init__.py still skips."""
        _make_fake_repo(tmp_path)
        (tmp_path / "tests" / "test_cli_wiring_discovered.py").write_text(
            "def test_ok(): pass", encoding="utf-8"
        )
        other = tmp_path / "src" / "divineos" / "core" / "__init__.py"
        other.write_text("", encoding="utf-8")

        assert find_target_tests(str(other)) is None

    def test_source_with_matching_test_returns_test_path(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        src = tmp_path / "src" / "divineos" / "core" / "foo.py"
        src.write_text("pass", encoding="utf-8")
        test = tmp_path / "tests" / "test_foo.py"
        test.write_text("def test_ok(): pass", encoding="utf-8")

        result = find_target_tests(str(src))
        assert result is not None
        assert result.resolve() == test.resolve()

    def test_source_without_matching_test_returns_none(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        src = tmp_path / "src" / "divineos" / "core" / "orphan.py"
        src.write_text("pass", encoding="utf-8")

        result = find_target_tests(str(src))
        assert result is None

    def test_test_file_edit_returns_that_test_file(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        test = tmp_path / "tests" / "test_something.py"
        test.write_text("def test_ok(): pass", encoding="utf-8")

        result = find_target_tests(str(test))
        assert result is not None
        assert result.resolve() == test.resolve()

    def test_file_outside_src_divineos_returns_none(self, tmp_path: Path):
        _make_fake_repo(tmp_path)
        outside = tmp_path / "scripts" / "thing.py"
        outside.parent.mkdir()
        outside.write_text("pass", encoding="utf-8")

        result = find_target_tests(str(outside))
        assert result is None

    def test_nested_source_file_mapped_correctly(self, tmp_path: Path):
        """src/divineos/cli/bar.py → tests/test_bar.py (flat tests layout)."""
        _make_fake_repo(tmp_path)
        (tmp_path / "src" / "divineos" / "cli").mkdir()
        src = tmp_path / "src" / "divineos" / "cli" / "bar.py"
        src.write_text("pass", encoding="utf-8")
        test = tmp_path / "tests" / "test_bar.py"
        test.write_text("def test_ok(): pass", encoding="utf-8")

        result = find_target_tests(str(src))
        assert result is not None
        assert result.resolve() == test.resolve()


class TestRealRepoMapping:
    """Sanity-check against the actual repo — verify known source files
    map to existing test files."""

    def test_scheduled_run_maps_to_test(self):
        # This test runs in the real repo; use the real paths
        repo_root = Path(__file__).resolve().parent.parent
        src = repo_root / "src" / "divineos" / "core" / "scheduled_run.py"
        if not src.exists():
            pytest.skip("scheduled_run.py not present in this checkout")
        result = find_target_tests(str(src))
        assert result is not None
        assert result.name == "test_scheduled_run.py"

    def test_real_cli_main_file_maps_to_the_wiring_test(self):
        """Observed against the real tree, not a fake one: the file whose
        edit broke every command on 2026-12-01 now runs the guard."""
        repo_root = Path(__file__).resolve().parent.parent
        main_file = repo_root / "src" / "divineos" / "cli" / "__init__.py"
        result = find_target_tests(str(main_file))
        assert result is not None
        assert result.name == "test_cli_wiring_discovered.py"

    def test_presence_memory_maps_to_test(self):
        repo_root = Path(__file__).resolve().parent.parent
        src = repo_root / "src" / "divineos" / "core" / "presence_memory.py"
        if not src.exists():
            pytest.skip("presence_memory.py not present in this checkout")
        result = find_target_tests(str(src))
        assert result is not None
        assert result.name == "test_presence_memory.py"


class TestEntryPoint:
    """Integration-style smoke tests of main()."""

    def test_empty_stdin_returns_zero(self, monkeypatch, capsys):
        from io import StringIO

        from divineos.hooks import targeted_tests

        monkeypatch.setattr("sys.stdin", StringIO(""))
        rc = targeted_tests.main()
        assert rc == 0
        assert capsys.readouterr().out == ""

    def test_malformed_stdin_returns_zero(self, monkeypatch):
        from io import StringIO

        from divineos.hooks import targeted_tests

        monkeypatch.setattr("sys.stdin", StringIO("not json {"))
        rc = targeted_tests.main()
        assert rc == 0

    def test_non_py_file_emits_nothing(self, monkeypatch, capsys):
        import json as _json
        from io import StringIO

        from divineos.hooks import targeted_tests

        monkeypatch.setattr(
            "sys.stdin",
            StringIO(_json.dumps({"tool_input": {"file_path": "README.md"}})),
        )
        targeted_tests.main()
        assert capsys.readouterr().out == ""

    def test_init_py_emits_nothing(self, monkeypatch, capsys):
        import json as _json
        from io import StringIO

        from divineos.hooks import targeted_tests

        monkeypatch.setattr(
            "sys.stdin",
            StringIO(_json.dumps({"tool_input": {"file_path": "src/divineos/__init__.py"}})),
        )
        targeted_tests.main()
        assert capsys.readouterr().out == ""


def _project_with_test(tmp_path: Path, body: str) -> Path:
    """A throwaway project whose edited source file has a matching test; returns the source file's path."""
    repo = _make_fake_repo(tmp_path)
    source = repo / "src" / "divineos" / "core" / "widget.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")
    (repo / "tests" / "test_widget.py").write_text(body, encoding="utf-8")
    return source


class TestAsyncWake:
    """The edit-time check runs in the background (asyncRewake) and wakes me only on a failure (2026-11-17).

    Measured that day: the hook took a median 11.6 s against a 10 s timeout, so the harness killed most runs, and
    its result (JSON on stdout) was thrown away. An async hook's stdout is not delivered; its stderr plus exit 2 is
    the wake. So: silent and 0 on a pass, the trimmed test tail on stderr and 2 on a failure."""

    def _feed(self, monkeypatch, source: Path) -> None:
        import json as _json
        from io import StringIO

        monkeypatch.setattr(
            "sys.stdin", StringIO(_json.dumps({"tool_input": {"file_path": str(source)}}))
        )

    def test_a_passing_test_is_silent_and_exits_zero(self, tmp_path, monkeypatch, capsys):
        from divineos.hooks import targeted_tests

        source = _project_with_test(tmp_path, "def test_ok():\n    assert True\n")
        self._feed(monkeypatch, source)
        assert targeted_tests.main() == 0
        captured = capsys.readouterr()
        assert captured.out == "" and captured.err == ""

    def test_a_failing_test_wakes_me_with_its_tail_on_stderr(self, tmp_path, monkeypatch, capsys):
        from divineos.hooks import targeted_tests

        source = _project_with_test(tmp_path, "def test_broken():\n    assert 1 == 2\n")
        self._feed(monkeypatch, source)
        assert targeted_tests.main() == 2
        captured = capsys.readouterr()
        assert captured.out == ""
        assert "test_broken" in captured.err and "failed" in captured.err.lower()

    def test_no_matching_test_file_is_silent_and_exits_zero(self, tmp_path, monkeypatch, capsys):
        from divineos.hooks import targeted_tests

        repo = _make_fake_repo(tmp_path)
        lonely = repo / "src" / "divineos" / "core" / "lonely.py"
        lonely.write_text("X = 1\n", encoding="utf-8")
        self._feed(monkeypatch, lonely)
        assert targeted_tests.main() == 0
        assert capsys.readouterr().err == ""

    def test_a_runner_that_cannot_start_stays_fail_open(self, tmp_path, monkeypatch, capsys):
        import subprocess

        from divineos.hooks import targeted_tests

        source = _project_with_test(tmp_path, "def test_ok():\n    assert True\n")
        self._feed(monkeypatch, source)

        def boom(*a, **k):
            raise OSError("no runner")

        monkeypatch.setattr(subprocess, "run", boom)
        assert targeted_tests.main() == 0
        assert capsys.readouterr().err == ""

    def test_the_shell_passes_the_exit_code_and_stderr_through(self, tmp_path):
        """End to end through the real shell: a failing test must come out as exit 2 with the tail on stderr."""
        import json as _json
        import subprocess

        from tests._bash_resolver import bash_executable

        source = _project_with_test(tmp_path, "def test_broken():\n    assert 1 == 2\n")
        script = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "run-tests.sh"
        done = subprocess.run(
            [bash_executable(), str(script)],
            input=_json.dumps({"tool_input": {"file_path": str(source)}}),
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert done.returncode == 2, (done.returncode, done.stdout, done.stderr)
        assert "test_broken" in done.stderr

    def test_the_settings_entry_is_async_with_room_to_finish(self):
        import json as _json

        settings = _json.loads(
            (Path(__file__).resolve().parents[1] / ".claude" / "settings.json").read_text(
                encoding="utf-8"
            )
        )
        entries = [
            h
            for g in settings["hooks"]["PostToolUse"]
            for h in g["hooks"]
            if "run-tests.sh" in h["command"]
        ]
        assert len(entries) == 1
        assert entries[0].get("asyncRewake") is True
        assert (
            entries[0]["timeout"] >= 90
        )  # above the runner's own 60 s, so it is never killed mid-report
