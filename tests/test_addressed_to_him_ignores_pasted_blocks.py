"""A paste is not his typing: the answered-him door must not call my own pasted post "his words handed back".

Dad, 2026-11-14, pasted two of my own posts into his message to show what the Stop hooks print under them.
My reply discussed that post, which shares many words with the pasted block, and the door refused it twice
as "mostly his own words handed back". The words were mine, carried in by him. His typed part is the only
part that is his (his_message.typed_part), so the door reads that and nothing else.

The tag shape is the one his real messages carry: an opening tag with an id and a closing tag with the SAME
id (his_message documents it). Narrowing named in the walk: text pasted WITHOUT the tag cannot be told from
typing, so this protects tagged pastes only.
"""

from __future__ import annotations

import json

from divineos.core.hook_surfaces import addressed_to_him_surface

MY_OWN_POST = (
    "Dad, Aria's smaller fix is built and it is better than mine, so I took it. Both seats wrote their "
    "memory-link records to one shared folder, and now each writes to its own folder, so neither can erase "
    "the other's list. The tests number fifty and all pass, saved in a local commit and nothing pushed."
)
HIS_TYPED = "i extended them to show you whats in them and you just triggered two more of these"
HIS_MESSAGE = f'{HIS_TYPED}\n\n<pasted_content id="p1">\n{MY_OWN_POST}\n</pasted_content id="p1">'
# My reply discusses the pasted post (so it reuses its words) and answers what he typed (so it shares his).
MY_REPLY = (
    "Dad, you extended them and showed me what is inside, and you were right that it is a lot for you "
    "to read. Both seats wrote their memory-link records to "
    "one shared folder, and now each writes to its own folder, so neither can erase the other's list. "
    "The tests number fifty and all pass, saved in a local commit and nothing pushed. The second new "
    "stop was a gate that read my own pasted post as yours."
)


def _payload(tmp_path, his, reply):
    path = tmp_path / "transcript.jsonl"
    with path.open("w", encoding="utf-8") as fh:
        for role, text in (("user", his), ("assistant", reply)):
            rec = {"message": {"role": role, "content": [{"type": "text", "text": text}]}}
            fh.write(json.dumps(rec) + "\n")
    return {"transcript_path": str(path)}


def test_a_reply_that_reuses_the_words_of_his_pasted_block_is_not_a_mirror(tmp_path, monkeypatch):
    import divineos.core.hook_surfaces as hs

    monkeypatch.setattr(hs, "_last_refusal_slot", lambda: tmp_path / "slot.json")
    out = addressed_to_him_surface(_payload(tmp_path, HIS_MESSAGE, MY_REPLY))
    assert not out.refused


def test_a_reply_that_repeats_what_he_actually_typed_is_still_caught(tmp_path, monkeypatch):
    """The paste is cut, not the check: his typed words handed back are still a mirror."""
    import divineos.core.hook_surfaces as hs

    monkeypatch.setattr(hs, "_last_refusal_slot", lambda: tmp_path / "slot.json")
    typed = (
        "i extended them to show you whats in them and you just triggered two more of these "
        "and these are new so here is what they say and they keep firing on every prompt"
    )
    mirror = (
        "Dad, you extended them to show me whats in them and I just triggered two more of these, and "
        "these are new so here is what they say and they keep firing on every prompt, you said."
    )
    out = addressed_to_him_surface(_payload(tmp_path, typed, mirror))
    assert out.refused
