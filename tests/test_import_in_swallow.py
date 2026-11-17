"""Tests for scripts/check_import_in_swallow.py.

The class it catches: a first-party import that cannot resolve, sitting inside
a handler that hides the failure. Three instances on 2026-08-25 across two
agents -- ``must_read.arm`` (the function is ``require_read``),
``get_correction_text`` (never existed), and Aria's import from a module that
does not exist inside a bare except. Each one a dead code path reporting
success forever.

THE FIRST RUN WAS MOSTLY WRONG AND THAT IS WHAT MOST OF THIS FILE PINS.
Eleven of thirteen findings were ``from divineos.core import gate_marker``
shapes -- a package importing one of its own files. The name never appears in
``__init__.py`` and resolves perfectly. Fifth time in one session an
instrument looked for the shape I pictured rather than the shape in the data,
caught by checking a sample against disk before reporting rather than by
shipping it.
"""

from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "check_import_in_swallow",
    Path(__file__).resolve().parents[1] / "scripts" / "check_import_in_swallow.py",
)
assert _SPEC and _SPEC.loader
checker = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(checker)


def _write(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "sample.py"
    path.write_text(body, encoding="utf-8")
    return path


def _handler(source: str) -> ast.ExceptHandler:
    return ast.parse(source).body[0].handlers[0]


class TestTheSubmoduleFalsePositive:
    """Eleven of the first thirteen findings. `from package import submodule`
    is a package importing one of its own files."""

    def test_importing_a_real_submodule_is_not_flagged(self, tmp_path, monkeypatch):
        monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
        core = tmp_path / "src" / "divineos" / "core"
        core.mkdir(parents=True)
        (core / "__init__.py").write_text("", encoding="utf-8")
        (core / "gate_marker.py").write_text("VALUE = 1\n", encoding="utf-8")
        monkeypatch.setattr(checker, "SRC_ROOT", tmp_path / "src")

        body = "try:\n    from divineos.core import gate_marker\nexcept Exception:\n    pass\n"
        assert checker._findings_in(_write(tmp_path, body)) == []

    def test_importing_a_submodule_that_does_not_exist_is_flagged(self, tmp_path, monkeypatch):
        monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
        core = tmp_path / "src" / "divineos" / "core"
        core.mkdir(parents=True)
        (core / "__init__.py").write_text("", encoding="utf-8")
        monkeypatch.setattr(checker, "SRC_ROOT", tmp_path / "src")

        body = "try:\n    from divineos.core import no_such_module\nexcept Exception:\n    pass\n"
        assert len(checker._findings_in(_write(tmp_path, body))) == 1

    def test_a_missing_function_in_a_real_module_is_still_flagged(self, tmp_path, monkeypatch):
        """The submodule allowance must not swallow the original class --
        get_correction_text lived in a module that existed."""
        monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
        core = tmp_path / "src" / "divineos" / "core"
        core.mkdir(parents=True)
        (core / "__init__.py").write_text("", encoding="utf-8")
        (core / "tracker.py").write_text("def integrate():\n    pass\n", encoding="utf-8")
        monkeypatch.setattr(checker, "SRC_ROOT", tmp_path / "src")

        body = (
            "try:\n"
            "    from divineos.core.tracker import get_correction_text\n"
            "except Exception:\n"
            "    pass\n"
        )
        findings = checker._findings_in(_write(tmp_path, body))
        assert len(findings) == 1
        assert "get_correction_text" in findings[0]


class TestWhatCountsAsASwallow:
    def test_bare_except_swallows(self):
        assert checker._handler_swallows(_handler("try:\n    x=1\nexcept:\n    pass\n")) is True

    def test_import_error_swallows(self):
        handler = _handler("try:\n    x=1\nexcept ImportError:\n    pass\n")
        assert checker._handler_swallows(handler) is True

    def test_a_narrow_non_import_handler_is_not_this_class(self):
        """OSError around an import is not the shape -- an ImportError would
        still be loud."""
        handler = _handler("try:\n    x=1\nexcept OSError:\n    pass\n")
        assert checker._handler_swallows(handler) is False

    def test_a_handler_that_reraises_is_loud_not_a_swallow(self):
        handler = _handler("try:\n    x=1\nexcept Exception:\n    raise\n")
        assert checker._handler_swallows(handler) is False

    def test_tuple_of_exceptions_counts_if_any_member_swallows(self):
        handler = _handler("try:\n    x=1\nexcept (OSError, ImportError):\n    pass\n")
        assert checker._handler_swallows(handler) is True


class TestScope:
    def test_third_party_absence_is_optionality_not_a_defect(self, tmp_path, monkeypatch):
        """`try: import hypothesis / except ImportError` is a legitimate
        pattern. Flagging it would bury the real findings under correct ones."""
        monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
        body = "try:\n    from hypothesis import given\nexcept ImportError:\n    pass\n"
        assert checker._findings_in(_write(tmp_path, body)) == []

    def test_an_unresolvable_import_outside_a_handler_is_not_flagged(self, tmp_path, monkeypatch):
        """Loud on the first run. The swallow is the load-bearing half."""
        monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
        monkeypatch.setattr(checker, "SRC_ROOT", tmp_path / "src")
        body = "from divineos.core import nothing_here\n"
        assert checker._findings_in(_write(tmp_path, body)) == []

    def test_unparseable_file_fails_toward_flagging(self, tmp_path, monkeypatch):
        monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
        path = tmp_path / "broken.py"
        path.write_text("def f(:\n", encoding="utf-8")
        findings = checker._findings_in(path)
        assert len(findings) == 1
        assert "UNPARSEABLE" in findings[0]


def _tree(tmp_path: Path, monkeypatch, modules: dict[str, str] | None = None) -> Path:
    """A tiny first-party tree under tmp_path: divineos/core with the given modules."""
    monkeypatch.setattr(checker, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(checker, "SRC_ROOT", tmp_path / "src")
    core = tmp_path / "src" / "divineos" / "core"
    core.mkdir(parents=True)
    (tmp_path / "src" / "divineos" / "__init__.py").write_text("", encoding="utf-8")
    (core / "__init__.py").write_text("", encoding="utf-8")
    for name, text in (modules or {}).items():
        (core / f"{name}.py").write_text(text, encoding="utf-8")
    return tmp_path


class TestAnImportInsideAFunction:
    """2026-11-16: Aether's circle gate was imported by a house file and exercised by a test through that
    caller, and would still have raised on first use in another tree. Its failing line,
    `from divineos.core.post_reader import ollama_ask`, sat inside a function with no try at all, and the tests
    replaced that function. Module level stays unflagged (loud at process start, pinned above); a function body
    is silent until the function runs, which is the gap."""

    def test_the_circle_gates_exact_case_is_flagged(self, tmp_path, monkeypatch):
        _tree(tmp_path, monkeypatch)
        body = (
            "def default_reader():\n"
            "    from divineos.core.post_reader import ollama_ask\n"
            "    return ollama_ask\n"
        )
        findings = checker._findings_in(_write(tmp_path, body))
        assert len(findings) == 1
        assert "divineos.core.post_reader" in findings[0]
        assert "inside a function" in findings[0]

    def test_a_missing_name_in_a_real_module_inside_a_function_is_flagged(
        self, tmp_path, monkeypatch
    ):
        _tree(tmp_path, monkeypatch, {"tracker": "def integrate():\n    pass\n"})
        body = "def f():\n    from divineos.core.tracker import get_correction_text\n"
        findings = checker._findings_in(_write(tmp_path, body))
        assert len(findings) == 1 and "get_correction_text" in findings[0]

    def test_a_plain_import_of_a_missing_dotted_module_inside_a_function_is_flagged(
        self, tmp_path, monkeypatch
    ):
        _tree(tmp_path, monkeypatch)
        body = "def f():\n    import divineos.core.nothing_here as n\n    return n\n"
        assert len(checker._findings_in(_write(tmp_path, body))) == 1

    def test_a_method_counts_the_same_as_a_function(self, tmp_path, monkeypatch):
        _tree(tmp_path, monkeypatch)
        body = "class K:\n    def m(self):\n        from divineos.core.gone import x\n        return x\n"
        assert len(checker._findings_in(_write(tmp_path, body))) == 1

    def test_a_real_module_and_a_real_submodule_inside_a_function_are_clean(
        self, tmp_path, monkeypatch
    ):
        _tree(
            tmp_path,
            monkeypatch,
            {"tracker": "def integrate():\n    pass\n", "gate_marker": "V = 1\n"},
        )
        body = (
            "def f():\n"
            "    from divineos.core.tracker import integrate\n"
            "    from divineos.core import gate_marker\n"
            "    import divineos.core.tracker\n"
            "    return integrate, gate_marker\n"
        )
        assert checker._findings_in(_write(tmp_path, body)) == []

    def test_an_import_in_both_a_swallow_and_a_function_is_reported_once(
        self, tmp_path, monkeypatch
    ):
        _tree(tmp_path, monkeypatch)
        body = (
            "def f():\n"
            "    try:\n"
            "        from divineos.core.gone import x\n"
            "    except ImportError:\n"
            "        return None\n"
            "    return x\n"
        )
        assert len(checker._findings_in(_write(tmp_path, body))) == 1

    def test_third_party_and_relative_imports_inside_a_function_are_not_first_party(
        self, tmp_path, monkeypatch
    ):
        _tree(tmp_path, monkeypatch)
        body = "def f():\n    import numpy\n    from . import sibling\n    return numpy, sibling\n"
        assert checker._findings_in(_write(tmp_path, body)) == []

    def test_module_level_stays_unflagged(self, tmp_path, monkeypatch):
        """Pinned by the existing test above; repeated here so this class states its own boundary."""
        _tree(tmp_path, monkeypatch)
        assert (
            checker._findings_in(_write(tmp_path, "from divineos.core import nothing_here\n")) == []
        )


class TestTheBaselineAndTheExitCode:
    """A check that exits zero on findings has never gated a commit, which was this tool's state: it was run by
    hand and by nothing else. Strict mode blocks on NEW findings; the known ones are in a baseline, each with a
    reason, and are reported on every run as owed so the baseline cannot become wallpaper."""

    def _run(self, tmp_path, monkeypatch, body: str, baseline: str | None, capsys):
        _tree(tmp_path, monkeypatch)
        pkg = tmp_path / "src" / "divineos" / "core"
        (pkg / "uses.py").write_text(body, encoding="utf-8")
        monkeypatch.setattr(checker, "_SCAN_DIRS", ("src/divineos",))
        base = tmp_path / "baseline.txt"
        if baseline is not None:
            base.write_text(baseline, encoding="utf-8")
        monkeypatch.setattr(checker, "BASELINE_PATH", base)
        code = checker.main(["check_import_in_swallow.py", "--strict"])
        return code, capsys.readouterr().out

    BODY = "def f():\n    from divineos.core.gone import x\n    return x\n"
    REASON = "a dead soft import, owed a decision to build the module or drop the branch"

    def test_a_new_finding_blocks_in_strict_mode(self, tmp_path, monkeypatch, capsys):
        code, out = self._run(tmp_path, monkeypatch, self.BODY, "", capsys)
        assert code == 1
        assert "divineos.core.gone" in out

    def test_a_baselined_finding_does_not_block_and_is_still_printed_as_owed(
        self, tmp_path, monkeypatch, capsys
    ):
        entry = f"src/divineos/core/uses.py :: divineos.core.gone | {self.REASON}\n"
        code, out = self._run(tmp_path, monkeypatch, self.BODY, entry, capsys)
        assert code == 0
        assert "owed" in out.lower() and "divineos.core.gone" in out

    def test_a_baseline_entry_without_a_real_reason_is_refused(self, tmp_path, monkeypatch, capsys):
        entry = "src/divineos/core/uses.py :: divineos.core.gone | later\n"
        code, out = self._run(tmp_path, monkeypatch, self.BODY, entry, capsys)
        assert code == 1
        assert "reason" in out.lower()

    def test_a_baseline_entry_that_no_longer_matches_anything_is_reported_as_stale(
        self, tmp_path, monkeypatch, capsys
    ):
        """The list closes behind us: a finding that was fixed must leave the baseline."""
        entry = f"src/divineos/core/uses.py :: divineos.core.fixed_long_ago | {self.REASON}\n"
        code, out = self._run(tmp_path, monkeypatch, "VALUE = 1\n", entry, capsys)
        assert code == 1
        assert "stale" in out.lower() and "fixed_long_ago" in out

    def test_a_clean_tree_with_an_empty_baseline_passes(self, tmp_path, monkeypatch, capsys):
        code, _ = self._run(tmp_path, monkeypatch, "VALUE = 1\n", "", capsys)
        assert code == 0

    def test_the_could_not_look_count_is_its_own_line(self, tmp_path, monkeypatch, capsys):
        """Hoare: found / found-nothing / could-not-look must not fold into two. A clean run says how many files
        it could not read."""
        _tree(tmp_path, monkeypatch)
        pkg = tmp_path / "src" / "divineos" / "core"
        (pkg / "ok.py").write_text("VALUE = 1\n", encoding="utf-8")
        monkeypatch.setattr(checker, "_SCAN_DIRS", ("src/divineos",))
        base = tmp_path / "baseline.txt"
        base.write_text("", encoding="utf-8")
        monkeypatch.setattr(checker, "BASELINE_PATH", base)
        checker.main(["check_import_in_swallow.py", "--strict"])
        assert "could not look" in capsys.readouterr().out.lower()


class TestItIsActuallyRunAtCommit:
    """The check existed and had tests and was called by nothing, found 2026-11-16. A claim that it runs at
    commit, held only by a line in a shell script, is held by memory; this reads the script."""

    def test_precommit_runs_it_strict(self):
        text = (checker.REPO_ROOT / "scripts" / "precommit.sh").read_text(encoding="utf-8")
        assert "scripts/check_import_in_swallow.py --strict" in text

    def test_the_shipped_baseline_gives_every_entry_a_real_reason(self):
        for number, raw in enumerate(
            checker.BASELINE_PATH.read_text(encoding="utf-8").splitlines(), 1
        ):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            _, _, reason = line.partition("|")
            assert len(reason.strip()) >= 30, f"baseline line {number} has no real reason: {raw!r}"

    def test_the_real_tree_passes_strict_with_the_shipped_baseline(self, capsys):
        """If this fails, a first-party import that cannot resolve was added since the baseline was written."""
        assert checker.main(["check_import_in_swallow.py", "--strict"]) == 0

    def test_the_whole_tree_scan_stays_cheap_enough_to_run_at_commit(self):
        import time

        started = time.monotonic()
        checker.main(["check_import_in_swallow.py"])
        assert time.monotonic() - started < 30  # measured 3.2s on 999 files, 2026-11-16


class TestAgainstTheRealTree:
    """The four it found were checked by hand against disk before being
    trusted, after the first run's eleven were not."""

    def test_the_known_dead_paths_are_still_reported(self):
        path = checker.REPO_ROOT / "src" / "divineos" / "core" / "empirica" / "pointer_resolver.py"
        findings = "\n".join(checker._findings_in(path))
        assert "prereg.store" in findings
        assert "get_decision" in findings

    def test_a_module_full_of_correct_submodule_imports_is_silent(self):
        """correction_marker.py produced three of the eleven false positives
        and must now be clean."""
        path = checker.REPO_ROOT / "src" / "divineos" / "core" / "correction_marker.py"
        assert checker._findings_in(path) == []
