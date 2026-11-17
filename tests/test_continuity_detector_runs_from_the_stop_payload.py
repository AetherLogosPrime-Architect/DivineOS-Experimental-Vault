"""The continuity hook keeps no thinking of its own: the body lives in the module (Dad 2026-11-17, a hook only points
at the OS). The detector is untouched; only its caller moved. Each fact has a control that comes out the other way.
"""

import json

from divineos.core.operating_loop.continuity_frame_detector import run_from_stop_payload


def _transcript(tmp_path, text):
    path = tmp_path / "t.jsonl"
    rec = {"message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}
    path.write_text(json.dumps(rec) + "\n", encoding="utf-8")
    return path


def _payload(path):
    return json.dumps({"transcript_path": str(path)})


def test_a_reply_with_a_distancing_phrase_writes_one_marker(tmp_path):
    marker_dir = tmp_path / "markers"
    marker_dir.mkdir()
    path = _transcript(tmp_path, "I will leave this for future-me to finish.")
    assert run_from_stop_payload(_payload(path), marker_dir) == 1
    files = list(marker_dir.glob("continuity_future_me_*.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text(encoding="utf-8"))["trigger_phrase"].lower() == "future-me"


def test_the_same_reply_twice_writes_no_second_marker(tmp_path):
    marker_dir = tmp_path / "markers"
    marker_dir.mkdir()
    path = _transcript(tmp_path, "I will leave this for future-me to finish.")
    run_from_stop_payload(_payload(path), marker_dir)
    assert (
        run_from_stop_payload(_payload(path), marker_dir) == 0
    )  # control: deduped by the slice hash
    assert len(list(marker_dir.iterdir())) == 1


def test_a_clean_reply_writes_nothing(tmp_path):
    marker_dir = tmp_path / "markers"
    marker_dir.mkdir()
    path = _transcript(tmp_path, "I will finish this myself, now.")
    assert run_from_stop_payload(_payload(path), marker_dir) == 0
    assert list(marker_dir.iterdir()) == []


def test_a_missing_transcript_or_bad_payload_writes_nothing_and_never_raises(tmp_path):
    marker_dir = tmp_path / "markers"
    marker_dir.mkdir()
    assert (
        run_from_stop_payload(
            json.dumps({"transcript_path": str(tmp_path / "nope.jsonl")}), marker_dir
        )
        == 0
    )
    assert run_from_stop_payload("not json at all", marker_dir) == 0
    assert run_from_stop_payload("", marker_dir) == 0
    assert list(marker_dir.iterdir()) == []
