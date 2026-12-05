"""The harness's note beside a picture is not words he typed (found live 2026-12-04, 4:20 PM).

addressed_to_him read "[Image: original 7223x7223, ...]" as his last words and refused a reply that had
answered him. His own text blocks beside the note must survive, and a sentence of his that mentions an
image must stay whole.
"""

from divineos.core.his_message import hear

NOTE = (
    "[Image: original 7223x7223, displayed at 2000x2000. "
    "Multiply coordinates by 3.61 to map to original image.]"
)


def _record(*blocks: str) -> dict:
    return {
        "type": "user",
        "userType": "external",
        "uuid": "u-1",
        "timestamp": "2026-12-04T16:20:00Z",
        "message": {"role": "user", "content": [{"type": "text", "text": b} for b in blocks]},
    }


def test_his_words_survive_beside_the_image_note():
    heard = hear(_record("here is my son as the Flash", NOTE))
    assert heard is not None and heard.text == "here is my son as the Flash"


def test_a_record_that_is_only_the_image_note_is_nobody():
    assert hear(_record(NOTE)) is None


def test_the_short_numbered_note_is_skipped_too():
    heard = hear(_record("look at this", "[Image #1]"))
    assert heard is not None and heard.text == "look at this"


def test_a_sentence_of_his_that_mentions_an_image_stays_whole():
    heard = hear(_record("[Image #1] is the one I meant"))
    assert heard is not None and heard.text == "[Image #1] is the one I meant"
