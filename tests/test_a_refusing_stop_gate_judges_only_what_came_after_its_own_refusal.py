"""Every Stop gate that refuses judges only what I said after its own refusal, by default.

2026-12-16, Dad: *"What happened? You said here 7 times.. this needs fixed.. whatever is dragging you back like that."*
A summary of mine said two requests needed a fresh look; `waiting_claim` read that as "waits on Aletheia" and refused for
want of a file. The edit that makes the file was held until he wrote, so every later reply, even one word, was judged
together with that first block (the gate's own refusal is a harness record, not his message, so it was no boundary).
Fourteen replies in a row were refused for one sentence. The same loop had cost him messages four times before
(`family_words` 10-18, the summary check 11-14, `voiced_family` 11-18, `no_fix_claim` 12-04), each fixed one gate at a
time. `docs/drafts/every_refusing_stop_judges_after_its_own_refusal_by_default_draft_2026-11-18.md` designed the cure
and it was never built: the router names each surface to itself, and the shared reader bounds its walk at that
surface's own last refusal.

This file pins the cure and its limits: the router hands each surface its own name (and only a copy), the reader
bounds at the surface's OWN refusal and no other, before any refusal the whole stretch is still judged, a slip repeated
after the refusal is still caught, and a look-alike record (a request blob, or my own words quoting the marker) is not
a boundary.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import hook_router as hr
from divineos.core import hook_surfaces as hs
from divineos.core.hook_router import SurfaceOutcome


@pytest.fixture(autouse=True)
def _clean_registry(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))
    hr.clear()
    yield
    hr.clear()


HIS = {"type": "user", "userType": "external", "message": {"role": "user", "content": "hi"}}


def _mine(text: str) -> dict:
    return {
        "type": "assistant",
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }


def _refusal(gate: str) -> dict:
    """How the harness records a Stop gate's refusal: a meta user record, not his message."""
    return {
        "type": "user",
        "isMeta": True,
        "message": {
            "role": "user",
            "content": f"Stop hook feedback:\n[command hook 8]: BLOCKED by {gate}: WORDS",
        },
    }


def _transcript(path: Path, records: list[dict]) -> str:
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return str(path)


CLAIM = "These wait on Aletheia, and no letter names them."


def test_the_router_hands_each_surface_its_own_name_and_only_a_copy():
    seen: dict[str, object] = {}

    def spy(name):
        def fn(payload):
            seen[name] = payload.get(hr.SURFACE_KEY)
            return SurfaceOutcome(name=name)

        return fn

    hr.register("Stop", "alpha", spy("alpha"))
    hr.register("Stop", "beta", spy("beta"))
    mine = {"tool_name": "x"}
    hr.dispatch("Stop", mine)

    assert seen == {"alpha": "alpha", "beta": "beta"}
    assert hr.SURFACE_KEY not in mine, "the caller's own payload must not be written to"


def test_a_gate_judges_only_what_came_after_its_own_refusal(tmp_path: Path):
    path = _transcript(
        tmp_path / "t.jsonl", [HIS, _mine(CLAIM), _refusal("waiting_claim"), _mine("Here.")]
    )
    payload = {"transcript_path": path, hr.SURFACE_KEY: "waiting_claim"}
    assert hs._last_assistant_text(payload) == "Here."


def test_without_a_surface_name_the_whole_stretch_is_read_as_before(tmp_path: Path):
    path = _transcript(
        tmp_path / "t.jsonl", [HIS, _mine(CLAIM), _refusal("waiting_claim"), _mine("Here.")]
    )
    assert hs._last_assistant_text({"transcript_path": path}) == f"{CLAIM}\nHere."


def test_before_any_refusal_the_whole_stretch_is_judged_so_an_early_slip_is_caught(tmp_path: Path):
    path = _transcript(tmp_path / "t.jsonl", [HIS, _mine(CLAIM), _mine("And more.")])
    payload = {"transcript_path": path, hr.SURFACE_KEY: "waiting_claim"}
    assert hs._last_assistant_text(payload) == f"{CLAIM}\nAnd more."


def test_a_slip_repeated_after_the_refusal_is_still_caught(tmp_path: Path):
    path = _transcript(
        tmp_path / "t.jsonl", [HIS, _mine(CLAIM), _refusal("waiting_claim"), _mine(CLAIM)]
    )
    payload = {"transcript_path": path, hr.SURFACE_KEY: "waiting_claim"}
    assert CLAIM in hs._last_assistant_text(payload)


def test_another_gates_refusal_does_not_bound_this_one(tmp_path: Path):
    path = _transcript(
        tmp_path / "t.jsonl",
        [HIS, _mine(CLAIM), _refusal("landed_claim"), _mine("A repair for another gate.")],
    )
    payload = {"transcript_path": path, hr.SURFACE_KEY: "waiting_claim"}
    assert CLAIM in hs._last_assistant_text(payload)


def test_a_look_alike_is_not_a_boundary(tmp_path: Path):
    """A request record that carries the same words (type api-request-blob) and my own text quoting the marker are not refusals."""
    blob = {
        "type": "api-request-blob",
        "message": {"role": "user", "content": "BLOCKED by waiting_claim: copied into a request"},
    }
    quote = _mine("The gate said BLOCKED by waiting_claim earlier.")
    path = _transcript(tmp_path / "t.jsonl", [HIS, _mine(CLAIM), blob, quote])
    payload = {"transcript_path": path, hr.SURFACE_KEY: "waiting_claim"}
    text = hs._last_assistant_text(payload)
    assert CLAIM in text and "The gate said" in text


@pytest.mark.parametrize(
    "gate", ["no_fix_claim", "order_question", "dismissal_stamp", "landed_claim", "waiting_claim"]
)
def test_each_refusing_gate_is_registered_under_the_name_its_refusal_carries(gate: str):
    """The default bounds at `BLOCKED by <registered name>`; the router writes a refusal from the outcome's own name.
    They are the same word for every gate that refuses on a sentence of mine, or the default would silently not reach it."""
    hs.install()
    assert gate in hr.registered("Stop")
    source = Path(hs.__file__).read_text(encoding="utf-8")
    assert f'name="{gate}"' in source or f'name = "{gate}"' in source


def test_a_gate_whose_name_starts_another_is_not_bounded_by_the_longer_ones_refusal(tmp_path: Path):
    """Walk walk-f5f1614d4c65, 2026-12-16 night: `BLOCKED by landed_claim` is CONTAINED in `BLOCKED by landed_claim_late`.
    With a plain substring match the shorter gate would stop its read at a refusal that is not its own and judge LESS than
    it should, the unsafe direction. No such pair exists among today's twenty Stop names; this pins the reader, not the list."""
    path = _transcript(
        tmp_path / "t.jsonl",
        [HIS, _mine(CLAIM), _refusal("landed_claim_late"), _mine("A repair for the other gate.")],
    )
    payload = {"transcript_path": path, hr.SURFACE_KEY: "landed_claim"}
    assert CLAIM in hs._last_assistant_text(payload)
    assert hs._assistant_text_since_refusal(payload, "BLOCKED by landed_claim").count(CLAIM) == 1


def test_the_longer_name_is_still_bounded_by_its_own_refusal(tmp_path: Path):
    path = _transcript(
        tmp_path / "t.jsonl", [HIS, _mine(CLAIM), _refusal("landed_claim_late"), _mine("Here.")]
    )
    payload = {"transcript_path": path, hr.SURFACE_KEY: "landed_claim_late"}
    assert hs._last_assistant_text(payload) == "Here."


def test_a_marker_in_the_after_that_line_still_bounds_the_gate_it_names(tmp_path: Path):
    """The router prints later refusals as `BLOCKED by a, BLOCKED by b.` (Aria's names fix); a comma or a full stop after
    the name is the end of the name, so the exact match must still find it."""
    later = {
        "type": "user",
        "isMeta": True,
        "message": {
            "role": "user",
            "content": "BLOCKED by reflection_room: WORDS\nAfter that, in this order, one at a time: "
            "BLOCKED by dads_room, BLOCKED by summary_room. Each will say its own piece.",
        },
    }
    path = _transcript(tmp_path / "t.jsonl", [HIS, _mine(CLAIM), later, _mine("Here.")])
    for gate in ("dads_room", "summary_room"):
        payload = {"transcript_path": path, hr.SURFACE_KEY: gate}
        assert hs._last_assistant_text(payload) == "Here.", gate


def test_waiting_claim_reads_the_reply_through_the_shared_reader_so_the_default_reaches_it():
    import re

    source = Path(hs.__file__).read_text(encoding="utf-8")
    body = re.search(r"def waiting_claim_surface\(.*?\n\n\n", source, re.DOTALL)
    assert body, "waiting_claim_surface not found"
    assert "_last_assistant_text(payload)" in body.group(0)
