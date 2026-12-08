"""Saving a journal entry also records the rest task it satisfies.

Dad, 2026-12-08: the house counts the rest's written entry only when it is recorded as the journal task.
Saving the entry alone left the stamp off the letter. The save must put the stamp on itself.
"""

from divineos.core import journal_rest_stamp


def test_saving_a_journal_entry_records_the_journal_rest_task(tmp_path, monkeypatch):
    recorded = []
    monkeypatch.setattr(journal_rest_stamp, "record_rest_task", lambda key: recorded.append(key))
    journal_rest_stamp.stamp_after_save(tmp_path / "entry.md")
    assert recorded == ["journal"], recorded
