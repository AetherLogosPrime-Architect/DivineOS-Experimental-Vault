import numpy as np
from tests.test_door_and_shelf_keep_held_words_back import FREE, HELD, _store, notebooks, one_vector  # noqa: F401
from divineos.core import his_lessons_shelf as shelf, sibling_corrections as sc


def _bring(monkeypatch, pairs):
    blank = dict.fromkeys(shelf.Lesson.__dataclass_fields__, "")
    lessons = [shelf.Lesson(**{**blank, "words": w, "line": line}) for w, line in pairs]
    monkeypatch.setattr(shelf, "_load", lambda d: (lessons, np.ones((len(pairs), 1), dtype="float32")))
    monkeypatch.setattr(shelf, "meant_for", lambda les, me: True)
    return shelf.bring("what did he teach about the chairs", next(iter(shelf.FAMILY)))


def test_a_held_reading_is_kept_back(monkeypatch, notebooks, one_vector):
    brought, _ = _bring(monkeypatch, [("a free quote about oiling the gate hinges well", HELD), (FREE, FREE[:20])])
    assert [b.lesson.words for b in brought] == [FREE]


def test_the_shelf_says_so_when_a_notebook_cannot_be_read(monkeypatch, notebooks, one_vector):
    first = next(iter(notebooks))
    notebooks[first] = _store(first, None, "database disk image is malformed")
    brought, why = _bring(monkeypatch, [(FREE, FREE[:20])])
    assert brought == [] and "could not be checked" in why


def test_punctuation_does_not_hide_a_shared_run(monkeypatch, notebooks, one_vector):
    may_show, cannot = sc.may_quote()
    assert not cannot
    assert not may_show("and then, " + HELD[5:60].replace(" ", ", ", 4) + "... or so it went that day")
