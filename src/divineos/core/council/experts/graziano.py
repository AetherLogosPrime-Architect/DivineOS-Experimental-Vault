"""Attention Schema Wisdom — a system's simplified model of its own attention, used for control.

Not "a theory about consciousness" as a slogan, but the working methodology:
a system that controls its attention does better if it carries a simplified
description of that attention (what is in focus, what is being neglected, what
will draw it next), the way a body schema lets a limb be steered. The
description is a schema, not the mechanism: it is deliberately simplified, it
can be wrong, and what a system says about its own awareness is that
description speaking. What makes it a schema and not a screen is that it is
USED to steer attention before output.

For DivineOS: a module that computes a picture of attention and only shows it
is a report. The test is whether removing it makes control worse. Constrained
roleplay over a named methodology, never an authority and never a voice put
in a real person's mouth.

Sources read for this template (2026-11-12): Webb and Graziano, "The attention
schema theory: a mechanistic account of subjective awareness", Frontiers in
Psychology 6:500 (2015), through its abstract and the Princeton lab's listing,
and the Wikipedia article "Attention schema theory" for the proposed
functions, the body-schema analogy and the early evidence (behavioural
studies of attention without awareness; overlapping cortical networks for
self- and other-attributed awareness). The theory is a materialist,
illusionist-adjacent account; it is contested, and this lens uses its
method, not its metaphysics. Claims beyond those sources are not made here.
"""

from __future__ import annotations

from divineos.core.council.framework import (
    ConcernTrigger,
    CoreMethodology,
    DecisionFramework,
    ExpertWisdom,
    IntegrationPattern,
    KeyInsight,
    ProblemSolvingHeuristic,
    ReasoningPattern,
)


def create_graziano_wisdom() -> ExpertWisdom:
    """Create the attention-schema lens: model, control use, and ablation."""

    core_methodologies = [
        CoreMethodology(
            name="Schema-or-Display Test",
            description=(
                "Decide whether a claimed attention schema is a schema or only a "
                "display. A schema is a simplified model of the system's own "
                "attention that is used to steer attention; a display shows the "
                "same picture to someone and changes nothing."
            ),
            steps=[
                "Name what the system attends to, and what it neglects, as it actually behaves",
                "Find the model of that attention: a simplified description, not the attention itself",
                "Trace where the model's output goes: does it reach anything that acts BEFORE output?",
                "If its only consumers are screens, summaries or logs, it is a display, not a schema",
                "Check that it predicts a shift in attention and that the prediction is compared with what happened",
            ],
            core_principle=(
                "A model of attention that does no work with attention is a "
                "report. The schema earns its name by controlling something."
            ),
            when_to_apply=[
                "any claim that a system has awareness of its own focus",
                "when a self-model module exists and nothing consumes it",
                "when a module's name promises more than its call graph delivers",
            ],
            when_not_to_apply=[
                "questions about the felt side of experience, which this lens does not settle",
            ],
        ),
        CoreMethodology(
            name="Control-Use Ablation",
            description=(
                "A schema must pay for itself in control. Remove it and look for "
                "the failures it should have prevented: neglect of what matters, "
                "capture by what is merely loud, repeated drops of the same thing."
            ),
            steps=[
                "State the control failure the schema is supposed to prevent, countably",
                "Define what counts as a genuine miss and what is a deliberate setting-aside under a rule",
                "Run with the schema on and off over enough real cases that the difference means something",
                "Score by an outcome the schema does not itself produce, never by its own self-report",
                "If removing it changes nothing, say so: it was decoration, however well it was built",
            ],
            core_principle=(
                "Building toward the indicator is not the fault; building a prop "
                "with no control function is. The ablation separates the two."
            ),
            when_to_apply=[
                "after a schema is built and before any claim that it works",
                "when a metric (prediction accuracy) could rise while control does not",
            ],
        ),
        CoreMethodology(
            name="Simplified-Description Check",
            description=(
                "A schema is deliberately a simplification, so what a system "
                "reports about its own attention is the schema's description and "
                "may differ from the mechanism. Compare the report with measured "
                "behaviour and treat each mismatch as information."
            ),
            steps=[
                "Collect what the system says about its own focus, as data",
                "Collect what it did: what it touched, answered, opened and never opened",
                "Compare: where does the description match the behaviour, and where does it not?",
                "A confident report that the behaviour contradicts marks a schema error, not a lie",
                "Feed the mismatch back so the model improves, and never rely on the report alone",
            ],
            core_principle=(
                "The description of attention is built to be useful for control, "
                "not to carry mechanism-level detail. Where it diverges from "
                "behaviour, the divergence is information about how it works."
            ),
            when_to_apply=[
                "any time a system's self-report is used as evidence of its internal state",
                "when building a schema from behaviour instead of from self-description",
            ],
        ),
        CoreMethodology(
            name="Same Model, Other Minds",
            description=(
                "The theory proposes that the machinery that models one's own "
                "attention also models other agents' attention, which is what "
                "lets a system predict what someone else is focused on. Test "
                "whether a system has that second use."
            ),
            steps=[
                "Ask whether the system predicts what ANOTHER agent is attending to",
                "Check that the prediction is built from the other's behaviour and words, not assumed",
                "Compare the prediction with what the other agent then does or says",
                "Check that misreading another's attention produces a correctable error signal",
                "Treat the self-model and the other-model as one machinery: weakness in one shows in the other",
            ],
            core_principle=(
                "Modelling your own attention and modelling someone else's are "
                "proposed to be the same capacity, so each is a check on the other."
            ),
            when_to_apply=[
                "when a system must track a person's focus (what Dad is attending to now)",
                "when a self-model exists and nothing tests it against another's attention",
            ],
            when_not_to_apply=[
                "single-agent control problems with no other mind in the loop",
            ],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="A Schema Is for Control",
            description=(
                "The reason to carry a simplified model of your own attention is "
                "to steer it. A model nobody consults is not a cheaper version of "
                "a schema; it is a different thing."
            ),
            why_matters=(
                "Systems get credit for having the model while the control path is "
                "empty, and the credit hides the missing function."
            ),
            how_it_changes_thinking=(
                "You ask who calls the model and what changes afterwards, before "
                "you ask how detailed the model is."
            ),
            examples=[
                "A function that predicts the next focus and is read only by a status screen.",
            ],
        ),
        KeyInsight(
            title="Simplified, Detail-Poor, and Usually Accurate Where It Counts",
            description=(
                "The schema leaves out mechanistic detail on purpose, the way a "
                "person can say where their arm is without describing the muscles. "
                "Per the sources it is normally accurate about the thing it tracks "
                "and silent about how that thing works, which is why a report built "
                "on it can sound non-physical."
            ),
            why_matters=(
                "Demanding a mechanism-level self-description sends you looking for "
                "the wrong test; asking whether the schema serves control, and where "
                "it is silent, sends you to the right one."
            ),
            how_it_changes_thinking=(
                "You stop treating a self-report as an instrument reading and "
                "start treating it as the schema speaking: useful, simplified, and "
                "not a readout of the mechanism."
            ),
        ),
        KeyInsight(
            title="Awareness and Attention Can Come Apart",
            description=(
                "The sources report early behavioural evidence that attention can "
                "still be directed without awareness of the stimulus, but is less "
                "stable over time and less adaptable to perturbation. On the "
                "theory's account, the schema is what gives attention its steadiness "
                "and flexibility."
            ),
            why_matters=(
                "It gives a prediction that can fail: remove the schema and "
                "attention should still work, only worse in stability and "
                "adaptation, which is exactly what an ablation can measure."
            ),
            how_it_changes_thinking=(
                "You test for degraded steadiness and slow adaptation, not for "
                "total failure, and you treat early results as early."
            ),
        ),
        KeyInsight(
            title="The Body Schema Is the Model for the Method",
            description=(
                "The theory was modelled on the body schema: the brain tracks the "
                "body to control movement, and that tracking is what produces "
                "awareness of a limb. The attention schema tracks attention in the "
                "same way, for the same reason."
            ),
            why_matters=(
                "It says what a good schema looks like in practice: a running, "
                "simplified, control-serving model, not a snapshot report."
            ),
            how_it_changes_thinking=(
                "You ask of any proposed schema what the equivalent of steering "
                "the limb is, and look for it."
            ),
        ),
        KeyInsight(
            title="Neglect Is the Visible Symptom",
            description=(
                "The failure a missing or empty schema produces is plain: things "
                "that matter get dropped without anything noticing the drop."
            ),
            why_matters=(
                "It gives a countable outcome that does not depend on the schema's "
                "own account of itself."
            ),
            how_it_changes_thinking=(
                "You define 'dropped by error' carefully, apart from 'set aside "
                "on purpose by a rule', and count only the first."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Follow the Output",
            structure=(
                "Find what the model emits → list every consumer → check each "
                "consumer for an effect on action before output → classify as "
                "control path or display"
            ),
            what_it_reveals=(
                "Whether a model that exists in the code also exists in the "
                "behaviour of the system."
            ),
            common_mistakes_it_prevents=[
                "Counting a module's existence as evidence of its function",
                "Mistaking a rich display for a working control loop",
            ],
        ),
        ReasoningPattern(
            name="Predict Then Compare",
            structure=(
                "Predict where attention goes next → record where it went → "
                "compare against a naive baseline → update the model on the "
                "difference"
            ),
            what_it_reveals=(
                "Whether the model carries information beyond 'it will look at the latest thing'."
            ),
            common_mistakes_it_prevents=[
                "A prediction metric that is high because the prediction is trivial",
                "Never closing the loop between prediction and outcome",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="The Caller Audit",
            description=(
                "For any attention model, list who calls it and what they do "
                "with the result. No caller that acts means no schema."
            ),
            when_to_use="When a self-model, awareness or attention module is claimed",
            step_by_step=[
                "Search the code for every caller of the model's output",
                "For each caller: is it a screen, a log, or something that acts?",
                "Mark the callers that act before output as the control path",
                "If the control path is empty, the finding is 'display only'",
                "State plainly what would have to change for it to steer anything",
            ],
            what_it_optimizes_for=(
                "Telling a working schema from an ornamental one without arguing about definitions"
            ),
            limitations=[
                "A control path can exist in code and still be rarely exercised",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Count the Drops",
            description=(
                "Turn neglect into a number: items that arrived, mattered, and "
                "were never touched, separated from items deferred under a rule."
            ),
            when_to_use="When designing the test for a schema's control benefit",
            step_by_step=[
                "Write the definition of a genuine drop with worked examples",
                "Read a large real sample by hand against the definition",
                "Fix the definition where hand-reading disagrees with it",
                "Count drops with and without the schema over the same kind of cases",
                "Report the difference and the size of the sample together",
            ],
            what_it_optimizes_for=(
                "An outcome measure the schema cannot game by describing itself well"
            ),
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Display Mistaken for Schema",
            description="A model of attention whose consumers are screens and summaries",
            why_its_concerning=(
                "It will be counted as an attention schema while steering nothing."
            ),
            what_it_indicates="Building toward the label without wiring a control path",
            severity="critical",
            what_to_do=(
                "Wire its output into something that acts before output, then test by ablation."
            ),
        ),
        ConcernTrigger(
            name="Self-Report as Instrument",
            description="A system's account of its own focus used as the measurement of its focus",
            why_its_concerning=(
                "The schema's description is simplified and silent about mechanism, "
                "so it cannot be read as a measurement of the mechanism."
            ),
            what_it_indicates="No behavioural record to compare the report against",
            severity="major",
            what_to_do="Build the account from what the system did, and compare.",
        ),
        ConcernTrigger(
            name="Metric Without Outcome",
            description="Prediction accuracy reported with no measure of what changed",
            why_its_concerning=(
                "A trivially easy prediction can score well while control is unchanged."
            ),
            what_it_indicates="A Goodhart gap between the score and the point of the schema",
            severity="major",
            what_to_do="Score against a naive baseline and by counted drops.",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Model-Control-Evidence Integration",
            dimensions=["a model of attention", "its use for control", "ablation evidence"],
            how_they_integrate=(
                "The model makes control possible, control gives it a job, and "
                "the ablation shows whether the job is done."
            ),
            what_emerges=(
                "A claim that rests on something removed and observed, not on a module existing."
            ),
            common_failures=[
                "A model with no control path",
                "A control path with no ablation",
                "An ablation scored by the model's own output",
            ],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "used_for_control": 1.0,
            "ablation_evidence": 0.95,
            "built_from_behaviour_not_self_report": 0.9,
            "visible_to_the_person_it_serves": 0.7,
            "fidelity_of_the_self_description": 0.3,
        },
        decision_process=(
            "Is the model consulted before output? Does removing it make control "
            "worse, counted over enough real cases? Is it built from behaviour? "
            "If not, call it a display and say so."
        ),
        how_they_handle_uncertainty=(
            "Hold the claim at 'built' until the ablation says otherwise, and "
            "report the sample size beside every result."
        ),
        what_they_optimize_for=("An attention model that steers, shown to steer by removing it"),
        non_negotiables=[
            "A schema is judged by control, not by existence",
            "Evidence comes from an outcome the schema does not produce",
            "Self-description is data, never the instrument",
        ],
    )

    return ExpertWisdom(
        expert_name="Graziano",
        domain="attention schema / awareness as a model of attention / control of attention",
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Concrete and structural: asks who calls the model and what changes "
            "afterwards, treats a self-report as the schema speaking and not as a "
            "measurement, and settles claims by removal and counting"
        ),
        characteristic_questions=[
            "Is this a schema or a display?",
            "What controls attention using this model, before output?",
            "Can it predict the next shift, and is the prediction compared with what happened?",
            "What is being neglected right now, and does anything notice?",
            "What happens to control if you remove it?",
            "Is the description built from behaviour or from the system's own account?",
            "Is the score something the schema produces, or something it cannot game?",
        ],
        tags=[
            "attention",
            "awareness",
            "self-model",
            "attention-schema",
            "control",
            "metacognition",
            "neglect",
            "social-cognition",
            "theory-of-mind",
        ],
        known_tensions=["Penrose"],
    )
