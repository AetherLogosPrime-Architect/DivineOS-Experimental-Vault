"""The continuity hook keeps no thinking of its own: the body lives in the module (Dad 2026-11-17, a hook only points
at the OS). The detector is untouched; only its caller moved. Each fact has a control that comes out the other way.
"""

import json
import os
import subprocess
from pathlib import Path

import pytest

from divineos.core import hook_surfaces
from divineos.core.hook_router import registered
from divineos.core.operating_loop.continuity_frame_detector import (
    marker_dir_for,
    run_continuity_audit,
    run_from_stop_payload,
)
from tests._bash_resolver import bash_executable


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


# --- the router's form (2026-12-05): same job, the marker folder chosen in python -------------------------------

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude" / "hooks" / "continuity-frame-detector.sh"
REPLY = "I will leave this for future-me to finish."


def test_the_folder_is_the_aria_home_when_it_exists_and_the_plain_home_otherwise(tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    assert marker_dir_for(plain) == plain / ".divineos" / "continuity_markers"
    both = tmp_path / "both"
    (both / ".divineos-aria").mkdir(parents=True)
    assert marker_dir_for(both) == both / ".divineos-aria" / "continuity_markers"


def _old_hook_names(tmp_path, home, transcript) -> list[str]:
    bash = bash_executable()
    if bash is None:
        pytest.fail("no bash could run the old hook, so the comparison tested nothing")
    proc = subprocess.run(
        [bash, str(HOOK)],
        input=_payload(transcript),
        capture_output=True,
        text=True,
        timeout=60,
        cwd=ROOT,
        env={**os.environ, "HOME": str(home), "PYTHONPATH": str(ROOT / "src")},
    )
    assert proc.returncode == 0
    folder = marker_dir_for(home)
    return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


def test_the_router_form_writes_the_same_marker_names_as_the_old_hook(tmp_path):
    transcript = _transcript(tmp_path, REPLY)
    old_home = tmp_path / "old_home"
    (old_home / ".divineos-aria").mkdir(parents=True)
    new_home = tmp_path / "new_home"
    (new_home / ".divineos-aria").mkdir(parents=True)
    old = _old_hook_names(tmp_path, old_home, transcript)
    assert old, "the old hook wrote nothing here, so the comparison would pass for any new function"
    assert run_continuity_audit(str(transcript), home=new_home) == len(old)
    assert sorted(p.name for p in marker_dir_for(new_home).iterdir()) == old


def test_the_router_form_is_quiet_on_a_clean_reply_and_on_a_missing_transcript(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    assert run_continuity_audit(str(_transcript(tmp_path, "I will finish this myself.")), home) == 0
    assert run_continuity_audit(str(tmp_path / "nope.jsonl"), home) == 0


def test_the_router_runs_it_and_the_old_entry_is_gone_from_settings():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    commands = [h["command"] for g in settings["hooks"]["Stop"] for h in g["hooks"]]
    assert not any("continuity-frame-detector" in c for c in commands), (
        "the markers would be written by two callers"
    )
    hook_surfaces.install()
    assert "continuity_frame_detector" in registered("Stop")
