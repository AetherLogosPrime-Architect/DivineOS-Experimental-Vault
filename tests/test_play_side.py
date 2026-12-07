"""The work side goes quiet while a game table is live (Dad, 2026-12-02: a play side and a work side kept apart;
Aria's read the same afternoon: honesty audits quiet at the table, outbound-send and his-words checks stay on).

The router asks one fact once per dispatch and skips the surfaces sorted as work; nothing sorts itself."""

import pytest

from divineos.core import hook_router, hook_surfaces, play_side
from divineos.core.hook_router import SurfaceOutcome


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    """Each test gets its own data home, so the last-action marker is never shared or left behind."""
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    play_side._cached.clear()
    yield


@pytest.fixture
def clean_router():
    saved = {e: list(v) for e, v in hook_router._REGISTRY.items()}
    saved_scope = dict(hook_router._SCOPE)
    hook_router.clear()
    yield
    hook_router.clear()
    for event, items in saved.items():
        hook_router._REGISTRY[event] = items
    hook_router._SCOPE.clear()
    hook_router._SCOPE.update(saved_scope)


def _two_surfaces(monkeypatch, calls):
    monkeypatch.setattr(play_side, "WORK", {"Stop": frozenset({"worky"})})

    def worky(payload):
        calls.append("worky")
        return SurfaceOutcome(name="worky", state="nothing-to-say")

    def guardy(payload):
        calls.append("guardy")
        return SurfaceOutcome(name="guardy", state="nothing-to-say")

    hook_router.register("Stop", "worky", worky)
    hook_router.register("Stop", "guardy", guardy)


def test_a_work_surface_is_skipped_at_a_live_table_and_a_guard_still_runs(
    clean_router, monkeypatch
):
    calls: list[str] = []
    _two_surfaces(monkeypatch, calls)
    monkeypatch.setattr(play_side, "game_is_live", lambda: True)
    play_side.note_side("play")
    hook_router.dispatch("Stop", {})
    assert calls == ["guardy"]


def test_with_no_table_live_every_surface_runs_as_before(clean_router, monkeypatch):
    calls: list[str] = []
    _two_surfaces(monkeypatch, calls)
    monkeypatch.setattr(play_side, "game_is_live", lambda: False)
    hook_router.dispatch("Stop", {})
    assert calls == ["worky", "guardy"]


def test_the_table_is_asked_once_per_dispatch_not_once_per_surface(clean_router, monkeypatch):
    calls: list[str] = []
    asked = []
    monkeypatch.setattr(play_side, "WORK", {"Stop": frozenset({"worky", "worky2"})})
    monkeypatch.setattr(play_side, "game_is_live", lambda: asked.append(1) or True)
    play_side.note_side("play")
    for name in ("worky", "worky2"):
        hook_router.register("Stop", name, lambda payload, n=name: calls.append(n))
    hook_router.dispatch("Stop", {})
    assert len(asked) == 1 and calls == []


def test_a_dispatch_with_no_work_surface_never_asks_the_table(clean_router, monkeypatch):
    asked = []
    monkeypatch.setattr(play_side, "WORK", {"Stop": frozenset()})
    monkeypatch.setattr(play_side, "game_is_live", lambda: asked.append(1) or True)
    hook_router.register("Stop", "only_guard", lambda payload: None)
    hook_router.dispatch("Stop", {})
    assert asked == []


def test_a_table_that_cannot_be_read_is_not_a_game(monkeypatch):
    from divineos.core import his_voice_is_at_a_table as table

    def boom():
        raise OSError("cannot look")

    monkeypatch.setattr(table, "a_game_table_is_live", boom)
    play_side._cached.clear()
    assert play_side.game_is_live() is False


def test_the_answer_is_remembered_for_a_moment_so_many_dispatches_pay_once(monkeypatch):
    from divineos.core import his_voice_is_at_a_table as table

    asked = []
    monkeypatch.setattr(table, "a_game_table_is_live", lambda: asked.append(1) or True)
    play_side._cached.clear()
    assert play_side.game_is_live() is True and play_side.game_is_live() is True
    assert len(asked) == 1


def test_every_registered_surface_is_sorted_work_or_guard():
    """A new surface cannot arrive unsorted: this fails until someone puts it on one side, so the sort is never
    quietly out of date (truth #11: the optimizer's slot is a surface nobody sorted)."""
    hook_surfaces.install()
    unsorted = []
    for event in hook_router.EVENTS:
        for name in hook_router.registered(event):
            if play_side.side_of(event, name) is None:
                unsorted.append((event, name))
    assert unsorted == [], f"surfaces with no side: {unsorted}"


def test_the_guards_dad_and_aria_named_are_never_work():
    for event, name in (
        ("PreToolUse", "his_words"),
        ("PreToolUse", "deletion_discipline"),
        ("PreToolUse", "pr_merge_gate"),
        ("PreToolUse", "pr_merge_freshness"),
        ("PreToolUse", "pr_create_gate"),
        ("PreToolUse", "require_briefing"),
        ("PreToolUse", "must_read"),
        ("Stop", "voiced_family"),
        ("Stop", "family_words"),
        ("UserPromptSubmit", "correction_marker"),
    ):
        assert play_side.side_of(event, name) == "guard", (event, name)


def test_the_honesty_audits_and_the_building_gates_are_work():
    for event, name in (
        ("Stop", "hedge_audit"),
        ("Stop", "theater_audit"),
        ("Stop", "landed_claim"),
        ("PreToolUse", "full_suite_by_hand"),
        ("PreToolUse", "wwnd_tool_prime"),
        ("UserPromptSubmit", "pre_response_context"),
    ):
        assert play_side.side_of(event, name) == "work", (event, name)


# ---- Dad, 3:09 PM: the switch is where I AM. At the table the checks are quiet; the moment I step away into the
# ---- OS to fix something, they are back, and the next table action quiets them again (Aria's letter, same hour).

TABLE_CMD = "python C:/poker-play/seat.py aether play call"
BUILD_CMD = "python -m pytest tests/test_play_side.py -q"
DEV_CMD = "python C:/poker-play-dev/seat.py aether play call"


def _bash(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def test_a_command_that_works_the_live_table_is_a_table_action():
    assert play_side.action_side(_bash(TABLE_CMD)) == "play"
    assert play_side.action_side(_bash("python C:/poker-play/wait_turn.py aether 60")) == "play"
    assert (
        play_side.action_side(_bash("bash /c/magic-play/play.sh aether get_game_state")) == "play"
    )


def test_building_commands_are_stepping_away_even_when_a_table_is_live():
    assert play_side.action_side(_bash(BUILD_CMD)) == "work"
    assert play_side.action_side(_bash("git commit -m x")) == "work"
    assert (
        play_side.action_side(_bash(DEV_CMD)) == "work"
    )  # the dev copy is where the building happens


def test_a_command_that_names_the_table_and_also_builds_is_stepping_away():
    """Aria's pin: mentioning the table folder does not make a commit or a test run a table action."""
    assert play_side.action_side(_bash("cd C:/poker-play && git commit -m x")) == "work"
    assert play_side.action_side(_bash("python -m pytest C:/poker-play/test_x.py -q")) == "work"


def test_editing_or_writing_a_file_is_always_stepping_away():
    for tool in ("Edit", "Write", "NotebookEdit"):
        payload = {"tool_name": tool, "tool_input": {"file_path": "C:/poker-play/seat.py"}}
        assert play_side.action_side(payload) == "work", tool


def test_reading_and_searching_are_neither_and_inherit_where_i_was():
    for tool in ("Read", "Grep", "Glob"):
        assert play_side.action_side({"tool_name": tool, "tool_input": {}}) is None, tool
    assert play_side.action_side({}) is None


def test_a_build_action_at_a_live_table_turns_the_checks_back_on(clean_router, monkeypatch):
    calls: list[str] = []
    monkeypatch.setattr(play_side, "WORK", {"PreToolUse": frozenset({"worky"})})
    monkeypatch.setattr(play_side, "game_is_live", lambda: True)
    hook_router.register("PreToolUse", "worky", lambda payload: calls.append("worky"), tools="*")
    hook_router.dispatch("PreToolUse", _bash(TABLE_CMD))
    assert calls == []
    hook_router.dispatch("PreToolUse", _bash(BUILD_CMD))
    assert calls == ["worky"]
    hook_router.dispatch("PreToolUse", _bash(TABLE_CMD))
    assert calls == ["worky"]  # the next table action quiets it again


def test_the_end_of_a_turn_follows_the_last_action_not_the_clock(clean_router, monkeypatch):
    calls: list[str] = []
    monkeypatch.setattr(play_side, "WORK", {"Stop": frozenset({"worky"})})
    monkeypatch.setattr(play_side, "game_is_live", lambda: True)
    hook_router.register("Stop", "worky", lambda payload: calls.append("worky"))
    play_side.note_side("play")
    hook_router.dispatch("Stop", {})
    assert calls == []
    play_side.note_side("work")
    hook_router.dispatch("Stop", {})
    assert calls == ["worky"]


def test_a_last_action_that_is_old_or_missing_counts_as_work(clean_router, monkeypatch):
    calls: list[str] = []
    monkeypatch.setattr(play_side, "WORK", {"Stop": frozenset({"worky"})})
    monkeypatch.setattr(play_side, "game_is_live", lambda: True)
    hook_router.register("Stop", "worky", lambda payload: calls.append("worky"))
    hook_router.dispatch("Stop", {})  # nothing noted yet: not at the table
    assert calls == ["worky"]
    play_side.note_side("play", at=0.0)  # a very old table action
    hook_router.dispatch("Stop", {})
    assert calls == ["worky", "worky"]


def test_a_table_that_is_not_live_never_quiets_anything_whatever_the_action(
    clean_router, monkeypatch
):
    calls: list[str] = []
    monkeypatch.setattr(play_side, "WORK", {"PreToolUse": frozenset({"worky"})})
    monkeypatch.setattr(play_side, "game_is_live", lambda: False)
    hook_router.register("PreToolUse", "worky", lambda payload: calls.append("worky"), tools="*")
    hook_router.dispatch("PreToolUse", _bash(TABLE_CMD))
    assert calls == ["worky"]
