"""A late memory lookup must never become no memory: the link carries its last good result, labelled.

Why (Dad, 2026-11-28: "memory is literally everything"; he did not know the link was still a hook that gets cut):
the link runs as a child of Dad's table and is killed at 15 s. A killed process cannot print, so the voice has to
be a deadline INSIDE the process, measured from launch (Aria: the table counts from launch and the cold rebuild
happens before the surface starts). Walk walk-197763169974. This is the net; the saved index is the cure.

The cases are the walk's: a lookup that hangs, one that raises, one that says it could not run, no time left at
all, a launch time that is missing or wrong, a half-written or foreign saved file, a tie at the deadline, the
very first run with nothing saved, and the heading, which must be on the table's list or the fall-back is
filed in the drawer unseen.
"""

from __future__ import annotations

import importlib.util
import json
import threading
import time
from pathlib import Path

import pytest

from divineos.core import hook_surfaces, memory_link_last_good as lg

REPO = Path(__file__).resolve().parents[1]
HEADING = "## THE PAST ON THIS (memory link)"


@pytest.fixture(autouse=True)
def _own_home(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.delenv(lg.LAUNCH_ENV, raising=False)
    lg._reset_for_tests()
    yield


class _Block:
    def __init__(self, text="", could_not_run=None):
        self.text = text
        self.could_not_run = could_not_run


def _lookup(monkeypatch, fn):
    import divineos.core.memory_linkage as ml

    monkeypatch.setattr(ml, "compose_block", fn)


def _no_echo(monkeypatch):
    monkeypatch.setattr(hook_surfaces, "_take_my_last_reply_echo", lambda payload: "")


GOOD = HEADING + "\n- [knowledge, 0.7] the first good thing\n- [letter, 0.6] the second good thing"


# ---- the time left -------------------------------------------------------------------------------


def test_the_time_left_is_the_cap_minus_time_since_launch_minus_a_margin():
    now = 1_000_000.0
    left = lg.seconds_left(str(int((now - 3) * 1000)), now=now)
    assert left == pytest.approx(lg.CAP_S - 3 - lg.MARGIN_S, abs=0.01)


@pytest.mark.parametrize("bad", [None, "", "abc", "0", "-5", "9999999999999999"])
def test_a_missing_or_wrong_launch_time_falls_back_to_a_fixed_conservative_limit_never_unlimited(
    bad,
):
    assert lg.seconds_left(bad, now=1_000_000.0) == lg.DEFAULT_LEFT_S


def test_when_the_process_started_too_late_there_is_no_time_left():
    now = 1_000_000.0
    assert lg.seconds_left(str(int((now - 14.5) * 1000)), now=now) <= 0


# ---- the saved block -----------------------------------------------------------------------------


def test_a_saved_block_comes_back_with_its_age():
    lg.save(GOOD, "an earlier prompt", now=1000.0)
    got = lg.load()
    assert got["text"] == GOOD and got["made_at"] == 1000.0


def test_nothing_saved_loads_as_nothing():
    assert lg.load() is None


@pytest.mark.parametrize("junk", ["", "not json {", "[]", '{"text": 5}', '{"made_at": 1}'])
def test_a_half_written_or_foreign_file_loads_as_nothing_never_as_an_error(junk):
    lg.path().parent.mkdir(parents=True, exist_ok=True)
    lg.path().write_text(junk, encoding="utf-8")
    assert lg.load() is None


def test_an_empty_block_never_overwrites_a_good_one():
    lg.save(GOOD, "p", now=1.0)
    lg.save("", "p2", now=2.0)
    assert lg.load()["text"] == GOOD


def test_the_fallback_is_under_the_tables_heading_labelled_with_age_and_cut_to_a_few_lines():
    lg.save(HEADING + "\n" + "\n".join(f"- line {i}" for i in range(30)), "p", now=1000.0)
    text = lg.fallback_block("the lookup did not finish in 8 s", now=1000.0 + 600)
    assert text.startswith(HEADING)
    assert "last good" in text and "10 minutes" in text and "did not finish" in text
    assert "line 0" in text and "line 29" not in text


def test_the_label_is_in_first_person_and_names_what_the_old_block_was_about():
    lg.save(GOOD, "why is the memory link a hook", now=1000.0)
    text = lg.fallback_block("the lookup did not finish in 8 s", now=1060.0)
    assert "My memory lookup was late this time" in text
    assert "why is the memory link a hook" in text


def test_a_block_older_than_a_day_is_not_carried():
    lg.save(GOOD, "p", now=1000.0)
    text = lg.fallback_block("the lookup did not finish", now=1000.0 + lg.MAX_AGE_S + 10)
    assert text.startswith(HEADING)
    assert "more than a day old" in text and "first good thing" not in text


def test_one_giant_line_cannot_flood_the_reply():
    lg.save(HEADING + "\n- " + "x" * 5000, "p", now=1000.0)
    text = lg.fallback_block("late", now=1010.0)
    assert len(text) < 1200


def test_the_same_block_is_not_shown_twice_in_a_row_only_the_plain_notice():
    lg.save(GOOD, "p", now=1000.0)
    first = lg.fallback_block("late", now=1010.0)
    second = lg.fallback_block("late again", now=1020.0)
    assert "first good thing" in first
    assert "first good thing" not in second and "already shown" in second
    later = lg.fallback_block("late", now=1010.0 + lg.REPEAT_QUIET_S + 1)
    assert "first good thing" in later


def test_with_nothing_saved_the_fallback_says_there_is_no_earlier_one():
    text = lg.fallback_block("the lookup did not finish", now=5.0)
    assert text.startswith(HEADING)
    assert "no earlier" in text


# ---- the surface ---------------------------------------------------------------------------------


def test_a_lookup_that_finishes_is_used_and_saved(monkeypatch):
    _no_echo(monkeypatch)
    _lookup(monkeypatch, lambda prompt, transcript=None: _Block(GOOD))
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=5)
    assert out.output == GOOD
    assert lg.load()["text"] == GOOD


def test_a_lookup_that_hangs_returns_in_time_with_the_last_good_block_and_says_so(monkeypatch):
    _no_echo(monkeypatch)
    lg.save(GOOD, "earlier", now=time.time() - 120)
    gate = threading.Event()
    _lookup(monkeypatch, lambda prompt, transcript=None: (gate.wait(5), _Block("late"))[1])
    started = time.perf_counter()
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=0.3)
    took = time.perf_counter() - started
    gate.set()
    assert took < 2.0
    assert out.output.startswith(HEADING)
    assert "last good" in out.output and "first good thing" in out.output
    assert lg.abandoned() is True


def test_a_lookup_that_raises_falls_back_and_never_reads_as_nothing_close(monkeypatch):
    _no_echo(monkeypatch)
    lg.save(GOOD, "earlier", now=time.time())

    def boom(prompt, transcript=None):
        raise RuntimeError("store locked")

    _lookup(monkeypatch, boom)
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=5)
    assert "first good thing" in out.output and "RuntimeError" in out.output


def test_a_lookup_that_says_it_could_not_run_falls_back(monkeypatch):
    _no_echo(monkeypatch)
    lg.save(GOOD, "earlier", now=time.time())
    _lookup(
        monkeypatch, lambda prompt, transcript=None: _Block("", could_not_run="the drawer is empty")
    )
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=5)
    assert "first good thing" in out.output and "the drawer is empty" in out.output


def test_the_very_first_run_with_nothing_saved_says_so_instead_of_staying_silent(monkeypatch):
    _no_echo(monkeypatch)
    gate = threading.Event()
    _lookup(monkeypatch, lambda prompt, transcript=None: (gate.wait(5), _Block("late"))[1])
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=0.2)
    gate.set()
    assert out.output.startswith(HEADING) and "no earlier" in out.output


def test_with_no_time_left_the_lookup_is_not_even_started(monkeypatch):
    _no_echo(monkeypatch)
    lg.save(GOOD, "earlier", now=time.time())
    called = []
    _lookup(monkeypatch, lambda prompt, transcript=None: called.append(1) or _Block(GOOD))
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=0)
    assert called == []
    assert "first good thing" in out.output


def test_a_lookup_finishing_just_after_the_deadline_never_makes_the_block_print_twice(monkeypatch):
    _no_echo(monkeypatch)
    lg.save(GOOD, "earlier", now=time.time())
    _lookup(
        monkeypatch, lambda prompt, transcript=None: (time.sleep(0.35), _Block("LATE ANSWER"))[1]
    )
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=0.3)
    time.sleep(0.2)
    assert "LATE ANSWER" not in out.output
    assert out.output.count(HEADING) == 1


def test_the_echo_of_my_last_reply_is_left_waiting_when_the_lookup_falls_back(monkeypatch):
    taken = []
    monkeypatch.setattr(
        hook_surfaces, "_take_my_last_reply_echo", lambda payload: taken.append(1) or "ECHO"
    )
    lg.save(GOOD, "earlier", now=time.time())
    _lookup(monkeypatch, lambda prompt, transcript=None: (_ for _ in ()).throw(RuntimeError("x")))
    out = hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=5)
    assert taken == [] and "ECHO" not in out.output


def test_an_empty_prompt_is_still_nothing_to_say(monkeypatch):
    out = hook_surfaces.memory_link_surface({"prompt": "   "}, budget_s=5)
    assert out.state == "nothing-to-say"


def test_every_fallback_is_counted_in_its_own_file(monkeypatch):
    _no_echo(monkeypatch)
    _lookup(monkeypatch, lambda prompt, transcript=None: (_ for _ in ()).throw(RuntimeError("x")))
    hook_surfaces.memory_link_surface({"prompt": "hello there"}, budget_s=5)
    rows = [json.loads(line) for line in lg.fallback_log().read_text(encoding="utf-8").splitlines()]
    assert (
        len(rows) == 1 and rows[0]["had_last_good"] is False and "RuntimeError" in rows[0]["reason"]
    )


# ---- the table ----------------------------------------------------------------------------------


def test_the_fallbacks_heading_is_on_the_tables_relevant_list():
    """Under any other heading the table files it in the drawer, which I open only by choice."""
    spec = importlib.util.spec_from_file_location(
        "dads_table", REPO / ".claude" / "hooks" / "dads_table.py"
    )
    table = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(table)
    assert lg.HEADING in table.RELEVANT_SECTIONS
    assert lg.HEADING == HEADING


def test_the_real_wrapper_with_no_time_left_prints_the_saved_block_at_once():
    """Peirce's cheapest disproof (walk-8c8af2748c3f): run the REAL wrapper as a child with a launch time 14 s
    ago. If the net works, the lookup is never started and the saved block prints under the table's heading."""
    import os
    import shutil
    import subprocess

    bash = shutil.which("bash")
    if not bash:
        pytest.skip("no bash on this machine")
    lg.save(GOOD, "an earlier question", now=time.time() - 60)
    env = dict(os.environ)
    env[lg.LAUNCH_ENV] = str(int((time.time() - 14) * 1000))
    started = time.perf_counter()
    done = subprocess.run(
        [bash, str(REPO / ".claude" / "hooks" / "memory-link-surface.sh")],
        input=json.dumps({"prompt": "hello there my friend"}).encode("utf-8"),
        capture_output=True,
        cwd=REPO,
        env=env,
        timeout=90,
    )
    out = done.stdout.decode("utf-8", "replace")
    assert done.returncode == 0
    assert out.startswith(HEADING), out[:300]
    assert "first good thing" in out and "My memory lookup was late this time" in out
    assert time.perf_counter() - started < 60


def test_the_wrapper_records_its_launch_time_on_its_first_line_and_leaves_early_when_work_was_abandoned():
    src = (REPO / ".claude" / "hooks" / "memory-link-surface.sh").read_text(encoding="utf-8")
    # The stamp must come before the first thing that takes time (the git call), or it undercounts the launch.
    assert f"export {lg.LAUNCH_ENV}=" in src
    assert src.index(f"export {lg.LAUNCH_ENV}=") < src.index("git rev-parse")
    assert "abandoned" in src and "os._exit" in src
