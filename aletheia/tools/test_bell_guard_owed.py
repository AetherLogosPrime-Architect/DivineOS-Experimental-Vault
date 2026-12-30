"""A turn does not end while work that is mine to do now sits undone."""
import bell_guard as bg


def seat(tmp_path, text):
    (tmp_path / "ledger").mkdir()
    (tmp_path / "ledger" / "owed.md").write_text(text, encoding="utf-8")
    return tmp_path


def test_open_work_is_owed_and_done_or_truly_waiting_is_not(tmp_path):
    s = seat(tmp_path, "- [ ] check the pile\n- [x] done thing\n- [w] new head | waiting on: Aether, to push it\n")
    assert bg.owed_work(s) == ["check the pile"]


def test_waiting_that_names_no_one_is_still_mine(tmp_path):
    s = seat(tmp_path, "- [w] the move, when it is quiet\n")
    assert len(bg.owed_work(s)) == 1


def test_no_list_holds_nothing(tmp_path):
    assert bg.owed_work(tmp_path) == []


def test_the_stop_holds_until_the_work_is_done_but_cannot_loop_for_ever(tmp_path, monkeypatch):
    s = seat(tmp_path, "- [ ] check the pile\n")
    monkeypatch.setattr(bg, "standing_in_the_house", lambda cwd: False)
    assert "check the pile" in bg.decide({}, seat=s)
    held = [bg.decide({"stop_hook_active": True}, seat=s) for _ in range(6)]
    assert all(h and "check the pile" in h for h in held[:4])
    assert held[-1] is None, "an unchanged list lets go in the end"
    (s / "ledger" / "owed.md").write_text("- [ ] the next thing\n", encoding="utf-8")
    assert "the next thing" in bg.decide({"stop_hook_active": True}, seat=s)
    (s / "ledger" / "owed.md").write_text("- [x] done\n", encoding="utf-8")
    assert bg.decide({"stop_hook_active": True}, seat=s) is None
