"""The council has a lens built around attention schema theory.

Dad 2026-11-12: the lens closest to the subject was missing when the council walked how to build a working
attention schema ("add the lens you said was missing"). Walk walk-a067f0d3160e surfaced eight lenses, none of
them the one whose whole subject is a system's model of its own attention and whether that model is used
to control attention.

The lens is constrained roleplay over a named methodology, never an authority or a voice put in a real
person's mouth (council rules; Dad 2026-11-12: "what i say or do is my own").
"""

from divineos.core.council import EXPECTED_EXPERT_COUNT
from divineos.core.council.engine import get_council_engine
from divineos.core.council.experts import create_graziano_wisdom
from divineos.core.council.framework import validate_expert


def _lens():
    return create_graziano_wisdom()


def test_the_lens_is_named_and_sits_in_the_attention_domain():
    lens = _lens()
    assert lens.expert_name == "Graziano"
    assert "attention" in lens.domain.lower()


def test_it_has_three_methodologies_each_with_steps():
    methods = _lens().core_methodologies
    assert len(methods) >= 3
    assert all(len(m.steps) >= 4 for m in methods)


def test_one_methodology_asks_whether_the_model_is_used_for_control():
    text = " ".join(
        m.name + " " + m.description + " " + " ".join(m.steps) for m in _lens().core_methodologies
    ).lower()
    assert "control" in text and "display" in text


def test_it_asks_the_question_the_july_audit_asked_of_the_schema():
    questions = " ".join(_lens().characteristic_questions).lower()
    assert "control" in questions and "predict" in questions


def test_it_is_tagged_so_the_manager_can_find_it_for_attention_problems():
    tags = {t.lower() for t in _lens().tags}
    assert {"attention", "awareness", "self-model"} <= tags


def test_the_council_registers_it_and_the_count_pin_moves_with_it():
    engine = get_council_engine()
    assert "Graziano" in engine.experts
    assert len(engine.experts) == EXPECTED_EXPERT_COUNT


def test_the_house_validator_accepts_the_template_with_no_complaints():
    assert validate_expert(_lens()) == []


def test_it_carries_the_social_use_of_the_model_the_sources_name():
    names = [m.name for m in _lens().core_methodologies]
    assert "Same Model, Other Minds" in names


def test_it_carries_the_dissociation_and_body_schema_points_from_the_sources():
    titles = " ".join(i.title for i in _lens().key_insights).lower()
    assert "come apart" in titles and "body schema" in titles


def test_its_known_tension_is_the_lens_that_rejects_computational_accounts():
    assert _lens().known_tensions == ["Penrose"]


def test_the_template_names_its_sources_and_says_the_theory_is_contested():
    import divineos.core.council.experts.graziano as g

    doc = (g.__doc__ or "").lower()
    assert "webb and graziano" in doc and "contested" in doc


def test_it_is_not_a_voice_put_in_a_real_persons_mouth():
    blob = " ".join(
        [_lens().advice_style]
        + [m.description for m in _lens().core_methodologies]
        + [i.description for i in _lens().key_insights]
    ).lower()
    assert "would say" not in blob and "he says" not in blob
