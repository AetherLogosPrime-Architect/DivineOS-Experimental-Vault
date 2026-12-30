"""The first tests my receipt harness has had. Run:
    <venv python> -m pytest -q aletheia_seat/tools/test_receipt_logic.py
Each test names the real failure it pins."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import receipt  # noqa: E402


def test_test_only_pr_is_not_called_hollow():
    # found by the Nyarlathotep lens: no code to put back means the negative run equals the positive run
    b = receipt.judge_controls(rc_pos=0, rc_neg=0, out_neg="", code_changed=False)
    assert not any("HOLLOW" in x for x in b)
    assert any("test-only PR" in x for x in b), "a test-only PR must still carry a blocker, never read as clean"


def test_real_hollow_is_still_called_hollow():
    b = receipt.judge_controls(rc_pos=0, rc_neg=0, out_neg="", code_changed=True)
    assert any("HOLLOW" in x for x in b)


def test_collection_error_is_not_a_good_negative_control():
    # Aether, 2026-12-19: an import error (pytest exit 2) proves only that an import exists
    b = receipt.judge_controls(rc_pos=0, rc_neg=2, out_neg="1 error", code_changed=True)
    assert any("COLLECTION" in x for x in b)


def test_nothing_collected_is_not_a_good_negative_control():
    b = receipt.judge_controls(rc_pos=0, rc_neg=5, out_neg="", code_changed=True)
    assert any("no tests" in x for x in b)


def test_a_real_assertion_failure_is_a_clean_negative_control():
    b = receipt.judge_controls(rc_pos=0, rc_neg=1, out_neg="1 failed", code_changed=True)
    assert b == []


def test_red_at_the_head_is_always_a_blocker():
    b = receipt.judge_controls(rc_pos=1, rc_neg=1, out_neg="", code_changed=True)
    assert any("do not pass at the head" in x for x in b)


def test_a_parametrised_id_with_a_dash_is_kept_whole(tmp_path):
    # Aria, 2026-12-19: splitting a text line at ' - ' cut 'test_x[a - b]' in half
    xml = tmp_path / "j.xml"
    xml.write_text(
        '<testsuites><testsuite><testcase classname="t" name="test_x[a - b]">'
        '<failure message="boom"/></testcase></testsuite></testsuites>',
        encoding="utf-8",
    )
    res = receipt.junit_results(xml)
    assert res == {"t::test_x[a - b]": ("failure", "boom")}


def test_an_unreadable_xml_is_none_not_empty(tmp_path):
    # empty must never stand in for "could not read"
    bad = tmp_path / "bad.xml"
    bad.write_text("not xml", encoding="utf-8")
    assert receipt.junit_results(bad) is None


def test_checkout_folder_names_are_normalised_in_messages():
    m = r"File C:\x\wt\pr919-alonehead-195930\src\a.py"
    assert "pr919-alonehead-195930" not in receipt._norm(m)


def test_a_prs_tests_run_with_the_home_redirected_away_from_the_live_one(tmp_path):
    # 2026-12-20: running a PR's tests on the host could write into the live home; the harness now redirects it
    e = receipt.isolated_env({"PATH": "x", "DIVINEOS_HOME": "C:/live/.divineos", "USERPROFILE": "C:/live"}, tmp_path)
    assert e["DIVINEOS_HOME"].startswith(str(tmp_path)) and "live" not in e["DIVINEOS_HOME"]
    assert e["USERPROFILE"] == str(tmp_path) and e["HOME"] == str(tmp_path)
    assert e["PATH"] == "x"  # nothing else is lost


def test_triage_keeps_the_last_blocker_on_the_list(tmp_path):
    # 2026-12-20: the reader dropped the final blocker, so 'full suite not run' alone read as 'none found'
    import triage
    rec = tmp_path / "PR-1-abc.md"
    rec.write_text(
        "# Receipt for PR 1\n\n## GitHub says\n- title: T\n- state: OPEN draft=False base=main\n\n"
        "## Blockers the harness found\n- full suite not run\n\n**NOT A VERDICT.** x\n", encoding="utf-8")
    assert triage.summarise(rec)["blockers"] == ["full suite not run"]
    rec.write_text(rec.read_text(encoding="utf-8").replace("- full suite not run\n", "- a\n- b\n- c\n"), encoding="utf-8")
    assert triage.summarise(rec)["blockers"] == ["a", "b", "c"]
    rec.write_text(rec.read_text(encoding="utf-8").replace("- a\n- b\n- c\n", "- none (that is not the same as confirmed)\n"), encoding="utf-8")
    assert len(triage.summarise(rec)["blockers"]) == 1


def test_a_folder_windows_will_not_release_is_a_warning_not_a_crash(tmp_path, monkeypatch, capsys):
    # 2026-12-20: two full-suite receipts (#891, #893) died with PermissionError [WinError 32] while tidying their own
    # temporary checkout, before the suite started. A cleanup that cannot finish must say so and let the receipt go on.
    folder = tmp_path / "locked"
    folder.mkdir()
    monkeypatch.setattr(receipt, "run", lambda *a, **k: (0, ""))
    monkeypatch.setattr(receipt, "git", lambda *a, **k: (0, ""))
    monkeypatch.setattr(receipt.time, "sleep", lambda s: None)
    calls = {"n": 0}

    def locked(*a, **k):
        calls["n"] += 1
        raise PermissionError(32, "the process cannot access the file because it is being used by another process")

    monkeypatch.setattr(receipt.shutil, "rmtree", locked)
    receipt.cleanup(folder)  # must not raise
    assert calls["n"] > 1, "a locked folder must be retried, not given up on at the first refusal"
    assert "WARNING: could not remove" in capsys.readouterr().out


def test_a_folder_that_frees_up_on_the_second_try_is_removed(tmp_path, monkeypatch):
    folder = tmp_path / "late"
    folder.mkdir()
    monkeypatch.setattr(receipt, "run", lambda *a, **k: (0, ""))
    monkeypatch.setattr(receipt, "git", lambda *a, **k: (0, ""))
    monkeypatch.setattr(receipt.time, "sleep", lambda s: None)
    real = receipt.shutil.rmtree
    state = {"n": 0}

    def flaky(path, *a, **k):
        state["n"] += 1
        if state["n"] == 1:
            raise PermissionError(32, "in use")
        return real(path, *a, **k)

    monkeypatch.setattr(receipt.shutil, "rmtree", flaky)
    receipt.cleanup(folder)
    assert not folder.exists()


# --- one door for the time and one for the merge check (2026-12-21: I guessed a clock time, and I read git's exit
# status through a pipe and called conflicting merges clean). The receipt must use the tested tools, and no private copy.
def test_the_receipt_reads_the_time_and_the_merge_through_the_tested_tools():
    src = pathlib.Path(receipt.__file__).read_text(encoding="utf-8")
    assert "clock.pt_now()" in src and "clean_merge.merge_check(" in src
    assert "zoneinfo" not in src, "this machine's Python has no time-zone database: the receipt must use tools/clock.py"
    assert '"merge-tree"' not in src and "'merge-tree'" not in src, "a private copy of the merge check is how the pipe mistake came back"


def test_the_owed_list_asks_what_decides_a_thing_is_stale_and_what_the_pr_changes_net_of_main():
    # two mistakes of mine, turned into questions the receipt prints every time (2026-12-22)
    import receipt
    text = " ".join(receipt.QUESTIONS)
    assert "stale, dead, expired or finished by a clock" in text and "NET OF main" in text
    assert [q.split()[0] for q in receipt.QUESTIONS] == [str(i) for i in range(1, len(receipt.QUESTIONS) + 1)]


def test_unnamed_failures_counts_what_the_summary_says_and_the_names_miss():
    import receipt
    f = receipt.unnamed_failures
    assert f("7 failed, 19371 passed, 164 skipped in 661.16s", 6) == 1
    assert f("7 failed, 19371 passed, 164 skipped in 661.16s", 7) == 0
    assert f("2 failed, 5 passed, 3 errors in 1.0s", 3) == 2           # failures and errors both count
    assert f("1 error in 0.1s", 0) == 1 and f("1 errors in 0.1s", 0) == 1
    assert f("19000 passed, 3 skipped in 10s", 0) == 0                    # nothing failed
    assert f("(no summary line found)", 0) == 0 and f("", 0) == 0
    assert f("2 failed in 1s", 5) == 0                                    # more names than the summary counts is not negative


# --- classify_alone: a missing re-run result is never a pass (2026-12-22, #777) ---
def test_no_result_file_means_unclassified_not_flaky():
    out = receipt.classify_alone(["a::t1", "a::t2"], None, {})
    assert out["unclassified"] == ["a::t1", "a::t2"] and out["flaky"] == []
    out = receipt.classify_alone(["a::t1"], {}, None)
    assert out["unclassified"] == ["a::t1"] and out["flaky"] == []


def test_a_test_absent_from_a_real_result_is_not_called_flaky():
    out = receipt.classify_alone(["a::t1"], {"a::other": ("passed", "")}, {})
    assert out["not_rerun"] == ["a::t1"] and out["flaky"] == []


def test_passed_alone_is_flaky_failed_alone_on_both_is_pre_existing_failed_only_at_head_is_new():
    hr = {"a::ok": ("passed", ""), "a::same": ("failure", "boom"), "a::diff": ("failure", "boom"), "a::new": ("failure", "x"), "a::empty": ("failure", "")}
    br = {"a::same": ("failure", "boom"), "a::diff": ("failure", "other"), "a::empty": ("failure", "")}
    out = receipt.classify_alone(["a::ok", "a::same", "a::diff", "a::new", "a::empty"], hr, br)
    assert out["flaky"] == ["a::ok"]
    assert out["pre_same"] == ["a::same"]
    assert sorted(out["pre_diff"]) == ["a::diff", "a::empty"]   # two empty messages are not agreement
    assert out["new"] == ["a::new"]


def test_one_crashed_rerun_does_not_lose_every_answer():
    # 2026-12-24, #943: two other full suites on the machine, the combined re-run wrote no file.
    def run(files):
        if len(files) > 1 or files == ["b.py"]:
            return None
        return {"a::t": ("passed", "")}

    got = receipt.rerun_results(["a.py", "b.py"], run)
    assert got == {"a::t": ("passed", "")}
    # the file that gave nothing is never read as a pass
    klass = receipt.classify_alone(["b::t"], got, got)
    assert klass["not_rerun"] == ["b::t"] and klass["flaky"] == []


def test_a_rerun_where_nothing_could_be_read_is_none_not_empty():
    assert receipt.rerun_results(["a.py", "b.py"], lambda files: None) is None


def test_only_old_leftover_copies_are_swept(tmp_path):
    # 2026-12-27: runs I stopped left their copies, thirty of them
    import os
    import time
    import receipt
    old, new = tmp_path / "pr1-full", tmp_path / "pr2-full"
    old.mkdir(), new.mkdir()
    os.utime(old, (time.time() - 8 * 3600,) * 2)
    assert receipt.stale_copies(tmp_path, time.time()) == [old]
    assert receipt.stale_copies(tmp_path / "absent", time.time()) == []


def test_only_real_test_files_go_to_pytest():
    import receipt
    rows = [("A", "x", "tests/golden/a.json"), ("M", "x", "tests/_helpers.py"), ("A", "x", "tests/test_a.py"),
            ("D", "x", "tests/test_gone.py"), ("M", "x", "src/test_not_a_test.py")]
    assert receipt.changed_tests(rows) == ["tests/test_a.py"]


def test_the_receipt_says_what_landing_switches_off(tmp_path):
    import receipt
    from test_hooks_off import _repo
    repo, head = _repo(tmp_path)
    tree = receipt.clean_merge.merge_check(repo, "origin/main", head).tree
    text = "\n".join(receipt.landing_effects(repo, "origin/main", tree, head))
    assert "HOOKS SWITCHED OFF: watcher.sh" in text and "NET OF" in text
    assert "could not look" in "\n".join(receipt.landing_effects(repo, "origin/main", None, "0" * 40))


def test_the_second_control_keeps_new_files_and_puts_back_the_wiring():
    import receipt
    code = [("A", "src/new.py", "src/new.py"), ("M", "settings.json", "settings.json"), ("D", "old.sh", "old.sh"),
            ("R", "a.py", "b.py")]
    assert receipt.put_back_plan(code, keep_new=False) == (["src/new.py", "b.py"], ["settings.json", "old.sh", "a.py"])
    assert receipt.put_back_plan(code, keep_new=True) == ([], ["settings.json", "old.sh", "a.py"])


def test_one_unimportable_file_does_not_hide_the_failures_of_the_rest():
    import receipt
    assert receipt.collection_only(2, "ERROR collecting tests/test_x.py")
    assert receipt.collection_only(1, "ERROR collecting tests/test_x.py\n1 error in 1s")
    assert not receipt.collection_only(1, "ERROR collecting tests/test_x.py\nFAILED tests/test_y.py::t\n2 failed, 1 error in 1s")


def test_my_runs_do_not_inherit_what_the_server_does_not_have(tmp_path):
    import receipt
    e = receipt.isolated_env({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "PATH": "x"}, tmp_path)
    assert "PYTHONDONTWRITEBYTECODE" not in e and "PYTHONUTF8" not in e and e["PATH"] == "x"


def test_a_byte_i_cannot_decode_does_not_lose_the_run():
    import sys
    import receipt
    code, out = receipt.run([sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'ok \\x97 done')"])
    assert code == 0 and "done" in out


def _repo_with(tmp_path, files):
    import subprocess
    for name, text in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@local", "commit", "-qm", "x"]):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "core.hooksPath=NUL", *args], check=True, capture_output=True)
    return tmp_path


def test_an_import_inside_a_function_of_a_module_that_is_not_there_is_named(tmp_path):
    import receipt
    repo = _repo_with(tmp_path, {
        "src/divineos/__init__.py": "",
        "src/divineos/core/__init__.py": "",
        "src/divineos/core/here.py": "X = 1\n",
        "src/divineos/core/gate.py": "import json\nfrom divineos.core.here import X\n\ndef ask():\n    from divineos.core.gone import reader\n    return reader\n",
    })
    got = receipt.missing_imports(repo, "HEAD", ["src/divineos/core/gate.py"])
    assert got == ["src/divineos/core/gate.py imports divineos.core.gone"]


def test_imports_that_exist_as_files_or_packages_are_not_named(tmp_path):
    import receipt
    repo = _repo_with(tmp_path, {
        "src/divineos/__init__.py": "",
        "src/divineos/core/__init__.py": "",
        "src/divineos/core/here.py": "",
        "src/divineos/core/gate.py": "import divineos\nfrom divineos import core\nfrom divineos.core import here\nimport divineos.core.here\n",
        "tests/test_x.py": "from divineos.core.nowhere import y\n",
    })
    assert receipt.missing_imports(repo, "HEAD", ["src/divineos/core/gate.py", "tests/test_x.py"]) == []


def _github(runs, log=""):
    import json
    return lambda args: log if args[0].endswith("/logs") else json.dumps({"check_runs": runs})


def test_github_ready_jobs_count_only_when_both_passed():
    import receipt
    two = [{"name": "test (3.12)", "conclusion": "success"}, {"name": "test (3.12, sklearn)", "conclusion": "success"}]
    assert receipt.github_suite("abc", _github(two))[0] == "passed"
    assert receipt.github_suite("abc", _github([two[0], {"name": "test (3.12, sklearn)", "conclusion": "failure"}]))[0] == "failed"
    assert receipt.github_suite("abc", _github([two[0], {"name": "test (3.12, sklearn)", "conclusion": None}]))[0] == "unknown"


def test_a_green_draft_tick_is_not_a_pass_until_its_exit_code_says_so():
    import receipt
    runs = [{"name": "test", "conclusion": "skipped"}, {"name": "draft-suite (ran)", "conclusion": "success", "id": 7}]
    assert receipt.github_suite("abc", _github(runs, 'echo "**FAILED** with exit code 0."'))[0] == "passed"
    assert receipt.github_suite("abc", _github(runs, 'echo "**FAILED** with exit code 1."'))[0] == "failed"
    assert receipt.github_suite("abc", _github(runs, 'echo "**FAILED** with exit code ."'))[0] == "unknown"
    assert receipt.github_suite("abc", _github(runs, "no verdict here"))[0] == "unknown"
    assert receipt.github_suite("abc", lambda args: None)[0] == "unknown"


def test_only_the_tests_that_touch_what_changed_are_picked(tmp_path):
    import receipt
    repo = _repo_with(tmp_path, {
        "src/divineos/__init__.py": "", "src/divineos/core/__init__.py": "", "src/divineos/core/gate.py": "",
        "tests/test_gate_direct.py": "from divineos.core import gate\n",
        "tests/test_gate_dotted.py": "import divineos.core.gate\n",
        "tests/test_hook.py": "H = 'stop-thing.sh'\n",
        "tests/test_elsewhere.py": "import json\n",
    })
    got = receipt.touched_tests(repo, "HEAD", ["src/divineos/core/gate.py", ".claude/hooks/stop-thing.sh"])
    assert got == ["tests/test_gate_direct.py", "tests/test_gate_dotted.py", "tests/test_hook.py"]
