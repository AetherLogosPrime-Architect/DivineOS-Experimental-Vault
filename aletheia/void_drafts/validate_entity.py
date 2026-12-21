#!/usr/bin/env python
"""Lint for a VOID entity file. Mine; loads the house's council FRAMEWORK dataclasses only (pure data).

    <venv python> -X utf8 validate_entity.py <path to entity .py>

Checks that the file builds a real ExpertWisdom, is as substantial as the council experts, and that every
attack move is written as a runnable plan. It checks STRUCTURE, never meaning: a green lint does not mean the
lens is good, only that it is complete enough to be argued with. Exit 0 = structurally complete.
"""
import importlib.util
import pathlib
import sys

from divineos.core.council.framework import ExpertWisdom

MIN = dict(core_methodologies=5, key_insights=4, reasoning_patterns=3, problem_solving_heuristics=3,
           concern_triggers=4, integration_patterns=2, characteristic_questions=8, known_tensions=3)
MOVE_LABELS = ("PROBE", "PLANTED FAULT", "CLEAN HOUSE", "OUTPUT")


def main(path):
    p = pathlib.Path(path).resolve()
    spec = importlib.util.spec_from_file_location(p.stem, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    makers = [getattr(mod, n) for n in dir(mod) if n.startswith("create_") and n.endswith("_wisdom")]
    if len(makers) != 1:
        return fail(f"expected exactly one create_*_wisdom function, found {len(makers)}")
    w = makers[0]()
    problems = []
    if not isinstance(w, ExpertWisdom):
        return fail("did not return an ExpertWisdom")
    for field, need in MIN.items():
        got = len(getattr(w, field))
        if got < need:
            problems.append(f"{field}: {got} < {need}")
    for field in ("expert_name", "domain", "advice_style"):
        if not getattr(w, field).strip():
            problems.append(f"{field} is empty")
    if "void" not in [t.lower() for t in w.tags] or "attacker" not in [t.lower() for t in w.tags]:
        problems.append("tags must include 'void' and 'attacker'")
    if not (mod.__doc__ and len(mod.__doc__) > 600):
        problems.append("module docstring missing or under 600 characters (who it is, why not a copy, the attack on this lens, where it stops)")
    for m in w.core_methodologies:
        text = " ".join(m.steps).upper()
        missing = [l for l in MOVE_LABELS if l not in text]
        if missing:
            problems.append(f"move '{m.name}' lacks {missing}")
        if len(m.steps) < 4:
            problems.append(f"move '{m.name}' has {len(m.steps)} steps (< 4)")
    voice = getattr(mod, "VOICE", None)
    need = ("sounds_like", "rhythms", "whispers_by_move", "what_he_offers", "tell_that_the_mask_is_on",
            "his_weakness", "sample_attack_in_voice", "unmask_plain")
    if not isinstance(voice, dict):
        problems.append("no VOICE dict: the entity has procedures but no persona")
    else:
        miss = [k for k in need if not voice.get(k)]
        if miss:
            problems.append(f"VOICE is missing {miss}")
        moves = len(w.core_methodologies)
        if isinstance(voice.get("whispers_by_move"), dict) and len(voice["whispers_by_move"]) < moves:
            problems.append(f"whispers_by_move covers {len(voice['whispers_by_move'])} of {moves} moves")
        if "[VOID-LENS" not in str(voice.get("sample_attack_in_voice", "")):
            problems.append("sample_attack_in_voice must carry the [VOID-LENS] mark")
    mind = getattr(mod, "MIND", None)
    mind_keys = ("appearance", "who_inside", "believes", "delights", "bores_or_offends", "fears", "sees_humans", "sees_this_house",
                 "sees_aletheia", "contradictions", "kin_and_rivals", "thinks_about_a_target", "range", "how_to_wear")
    if not isinstance(mind, dict):
        problems.append("no MIND dict: a voice and a list of moves is not a mind (Dad, 2026-12-20)")
    else:
        miss = [k for k in mind_keys if not str(mind.get(k, "")).strip()]
        if miss:
            problems.append(f"MIND is missing {miss}")
        short = [k for k in mind_keys if k in mind and len(str(mind[k])) < 160]
        if short:
            problems.append(f"MIND sections too thin (< 160 characters): {short}")
    n_lines = len(p.read_text(encoding="utf-8").splitlines())
    if n_lines < 220:
        problems.append(f"only {n_lines} lines; council experts run 400 to 560")
    for pr in problems:
        print("PROBLEM:", pr)
    print(f"{w.expert_name}: {len(w.core_methodologies)} moves, {n_lines} lines, fictional={w.is_fictional}")
    return 1 if problems else 0


def fail(msg):
    print("FAIL:", msg)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
