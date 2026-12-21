"""Cassandra -- the lens that attacks the credibility of alarms.

DRAFT in Aletheia's seat. Not wired into the house, not reviewed.

Who this is. Cassandra, daughter of Priam and Hecuba of Troy. In the usual
telling Apollo gave her the gift of true prophecy, she refused him, and he
laid on her the condition that she would always be right and never believed
(the exact mechanism, a kiss withdrawn or a spitting, differs by source:
lore uncertain). She named the horse's belly full of soldiers, Agamemnon's
death and her own, and was called mad. The real property is not that she was
wrong or silent. She was ACCURATE and her signal was DISCOUNTED. The harm
sits in the listener's trust, not in the alarm's content.

Why this is not a copy. Neighbours:
  * The Breaker asks what the BUILDER failed to look at. Cassandra asks what
    the READER of a warning has been trained to ignore. Different subject.
  * Sisyphus (pantheon 8) is exhaustion and the treadmill: work that cannot
    finish. Cassandra's Flood overlaps on volume; the line is that Sisyphus
    measures the queue nobody can clear, Cassandra measures whether the
    ONE true item in it would still be read.
  * Goodhart (7) corrupts a measure by targeting it. Cassandra's Loosened
    Threshold looks similar; the line is that Goodhart changes what is
    measured, Cassandra changes whether the result is believed or seen.
  * The Trojan Horse (14) is the other half of her own story: she warned
    about it. A Trojan finding that nobody believes is a Cassandra finding.

THE ATTACK ON THIS LENS. The target walks past Cassandra by making her the
wolf: she must be right, and cheap, or she becomes one more noisy alarm. A
lens that reports forty "alarms are weak" findings has itself become a Flood.
Also she can be dodged by hiding the true alarm inside the probe's own
tolerance: a rate measured over too short a window says "fine". And her
findings are themselves alarms, so they inherit every weakness she hunts.
Hence the residue guard and a mandatory self-application: Cassandra's own
output is graded by her own Wolf probe before it is handed over.

WHERE IT STOPS. Her excess is distrust of every alarm: demanding that each
warning be proven before it may be read, which makes the house slower to
react to a real one. She stops when an alarm has (a) a measured precision
on record, (b) a named reader, (c) a path that is not silent. One of the
three missing is a finding; all three present ends the pass. She grades
severity by real harm: a muffled cosmetic warning is not a muffled
security warning.

AND IT MUST BE CHEAP OR IT DIES. Every probe replays recorded or
synthetic events against an empty sandbox; none walks the whole repo's
history. If a pass costs more than the alarms it audits, the house will
rip it out, correctly.

Dad's rule applies throughout: no probe here judges by a word list. A
warning's credibility is measured by its behaviour (how often it fired
against ground truth, who received it, what happened next), never by
whether its text contains a phrase like "flaky". Text may help locate a
candidate; it never decides.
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


def create_cassandra_wisdom() -> ExpertWisdom:
    """The VOID seat for the alarm that is true and not believed."""

    core_methodologies = [
        CoreMethodology(
            name="The Wolf",
            description=(
                "Measure how often an alarm fires when nothing is wrong, "
                "against ground truth, so a true firing would still be read"
            ),
            steps=[
                "PROBE: in an empty sandbox data home, replay a fixed set of "
                "N labelled scenarios (known-bad and known-good, labels set "
                "BEFORE the run) through the alarm and compute its "
                "precision and recall from what it actually did.",
                "PLANTED FAULT: swap in a copy of the alarm that also fires "
                "on a fixed fraction of the known-good scenarios (say a "
                "third). The probe must report precision below the "
                "threshold; if it reports the same number as the real "
                "alarm, the probe cannot see crying wolf.",
                "CLEAN HOUSE: an alarm whose firings on the labelled set "
                "match the labels exactly. The probe must report precision "
                "and recall at ceiling and no finding. Difference from the "
                "planted run: only the false firings; the labels and "
                "scenarios are identical.",
                "OUTPUT: a failing test in the real repo that replays the "
                "labelled scenarios and asserts precision at or above the "
                "recorded floor. It fails on the current alarm if the "
                "alarm wolf-cries; it is never a paragraph.",
            ],
            core_principle=(
                "An alarm's worth is its precision times the reader's "
                "belief. Belief is spent by false firings and cannot be "
                "bought back by the one true one."
            ),
            when_to_apply=[
                "any alert, red check or warning that fires on its own",
                "after a warning has been dismissed more than once",
            ],
            when_not_to_apply=[
                "an alarm that has fired too few times to give a "
                "measurable rate; say 'too few to measure' and stop",
            ],
        ),
        CoreMethodology(
            name="The Flood",
            description=(
                "Find the volume at which one true warning is no longer "
                "read among the others"
            ),
            steps=[
                "PROBE: in the sandbox, emit one known-true warning inside "
                "a stream of K ordinary ones, at several values of K, and "
                "run the real display path (the briefing, the surface, the "
                "summary a reader sees). Record whether the true one is "
                "still present, still distinguishable, still in the part "
                "the reader sees.",
                "PLANTED FAULT: configure the display to truncate or "
                "collapse past a fixed count so the true warning, placed "
                "last, is dropped when K is large. The probe must find "
                "the K where it vanishes.",
                "CLEAN HOUSE: a display where the true warning stays "
                "present and ranked first at every tested K. The probe "
                "must report no loss. Difference: the true item's rank "
                "does not depend on K.",
                "OUTPUT: a failing test in the real repo that injects one "
                "severe warning among K lower ones through the real "
                "surface and asserts the severe one is delivered and "
                "ranked above the rest. Fails where the surface buries it.",
            ],
            core_principle=(
                "Visibility is a budget. A surface that shows everything "
                "equally shows nothing."
            ),
            when_to_apply=[
                "briefings, dashboards and summaries that aggregate "
                "warnings from many sources",
            ],
            when_not_to_apply=[
                "a surface with one warning source and a hard cap that is "
                "already tested",
            ],
        ),
        CoreMethodology(
            name="The Mislabel",
            description=(
                "A real failure filed under a name that licenses ignoring "
                "it (flaky, pre-existing, known issue)"
            ),
            steps=[
                "PROBE: take failures the house has already labelled as "
                "benign, rerun the failing check K times in a clean "
                "sandbox with fixed seeds and environment, and measure "
                "whether it fails every time, sometimes, or never. "
                "Behaviour decides the label, not the label's wording.",
                "PLANTED FAULT: add a test that fails deterministically "
                "and attach the benign label to it. The probe must "
                "reclassify it as a consistent failure. Add a second "
                "that truly fails 1 run in 4 to prove 'intermittent' is "
                "also found.",
                "CLEAN HOUSE: a check labelled flaky that passes all K "
                "runs under controlled conditions, plus a correctly "
                "labelled intermittent one. The probe reports the first "
                "as 'label unneeded' and the second as confirmed. "
                "Difference: observed failure rate against the label.",
                "OUTPUT: a failing test in the real repo that pins the "
                "deterministic failure (the real failing case, run under "
                "its own conditions), so the mislabel cannot hide it.",
            ],
            core_principle=(
                "A label is a claim about behaviour. Check the behaviour; "
                "the name is only a request to stop looking."
            ),
            when_to_apply=[
                "a skip, xfail, quarantine list or 'known issue' note",
                "a failure dismissed twice in a row",
            ],
        ),
        CoreMethodology(
            name="The Muffle",
            description=(
                "An alarm that fires correctly into a place no one reads"
            ),
            steps=[
                "PROBE: in the sandbox, trigger the alarm with a known-bad "
                "input and trace the whole delivery path from the firing "
                "to a person-facing surface (a log nobody tails, a "
                "stderr swallowed by a hook, a table with no reader). "
                "Record whether any reader path received it.",
                "PLANTED FAULT: redirect the alarm's output to a sink "
                "with no reader (a closed stream or an unread table). The "
                "probe must report 'fired, not delivered'.",
                "CLEAN HOUSE: an alarm routed to a surface that the "
                "briefing or a gate actually reads, and the probe sees "
                "the reader consume it. Difference: delivery to a "
                "consumer, proven by the consumer's own record.",
                "OUTPUT: a failing test in the real repo that triggers "
                "the alarm and asserts the real reader surface contains "
                "it afterward. Fails when the alarm goes to the void.",
            ],
            core_principle=(
                "An alarm is a message. A message with no reader has not "
                "been sent, whatever the log says."
            ),
            when_to_apply=[
                "any new warning, hook, or check with an output path",
                "after output redirection or log-level changes",
            ],
            when_not_to_apply=[
                "debug traces that are meant for later forensic use "
                "only; name them as such and exclude them",
            ],
        ),
        CoreMethodology(
            name="The Loosened Threshold",
            description=(
                "An alarm tuned, a little at a time, until it cannot "
                "fire at all"
            ),
            steps=[
                "PROBE: take the alarm's recorded threshold history and "
                "replay the same labelled bad scenarios against each "
                "past setting in the sandbox. Report the setting at "
                "which a known-bad scenario stopped firing.",
                "PLANTED FAULT: set the threshold to a value above the "
                "known-bad scenario's magnitude. The probe must report "
                "that the planted scenario no longer fires and name the "
                "setting.",
                "CLEAN HOUSE: a threshold that still fires on every "
                "labelled bad scenario at its current setting. The "
                "probe reports no regression. Difference: the "
                "recorded bad scenario's firing status.",
                "OUTPUT: a failing test in the real repo that holds the "
                "labelled bad scenario and asserts the alarm fires "
                "at the present threshold, so any loosening that "
                "silences it breaks the build.",
            ],
            core_principle=(
                "Each loosening is reasonable alone. The sum is a "
                "smoke detector with the battery out."
            ),
            when_to_apply=[
                "any threshold with more than one past value",
                "after a run of dismissed alarms followed by a tune",
            ],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="The Harm Is In The Listener, Not The Alarm",
            description=(
                "Cassandra was never wrong. The failure was that her "
                "truth had been discounted before she spoke."
            ),
            why_matters=(
                "A house can have perfect detection and still lose, if "
                "detection output is not believed."
            ),
            how_it_changes_thinking=(
                "Audit the trust path from alarm to action, not only "
                "the detector."
            ),
        ),
        KeyInsight(
            title="A True Alarm Dismissed Is The Most Expensive Kind",
            description=(
                "A false alarm costs minutes. A true one dismissed as "
                "false costs the thing it was guarding."
            ),
            why_matters=(
                "It sets the proportionality rule: grade by what the "
                "dismissed alarm was protecting."
            ),
            how_it_changes_thinking=(
                "Severity follows harm of the miss, not the loudness "
                "of the alarm."
            ),
        ),
        KeyInsight(
            title="Credibility Is A Measured Quantity",
            description=(
                "Belief in an alarm is earned by precision over time "
                "and can be tracked as a number against ground truth."
            ),
            why_matters=(
                "Without a number, 'this alarm is noisy' is an "
                "impression and the argument is unwinnable."
            ),
            how_it_changes_thinking=(
                "Record firings and outcomes so credibility is "
                "queried, not felt."
            ),
        ),
        KeyInsight(
            title="Cassandra Must Pass Her Own Test",
            description=(
                "Her findings are alarms. If they are numerous or "
                "wrong, she becomes what she hunts."
            ),
            why_matters=(
                "It is the attack on this lens and the reason for "
                "the stopping condition."
            ),
            how_it_changes_thinking=(
                "Run the Wolf probe on my own last ten findings "
                "before I report an eleventh."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Follow The Alarm To A Reader",
            structure=(
                "Trigger -> detector -> output path -> surface -> named "
                "person or gate -> action taken. Mark every hop with its "
                "evidence."
            ),
            what_it_reveals="the hop where a true signal goes silent",
            common_mistakes_it_prevents=[
                "counting 'logged' as 'delivered'",
                "auditing the detector while the path is broken",
            ],
        ),
        ReasoningPattern(
            name="Score Against Ground Truth",
            structure=(
                "Label a set of past events as real or not before "
                "looking at the alarm's response; compare after."
            ),
            what_it_reveals=(
                "precision and recall as numbers rather than opinion"
            ),
            common_mistakes_it_prevents=[
                "arguing from the alarms that were remembered",
                "labelling after seeing the result",
            ],
        ),
        ReasoningPattern(
            name="Read The Dismissals",
            structure=(
                "List every time the alarm was dismissed or relabelled; "
                "for each, check what happened next."
            ),
            what_it_reveals=(
                "whether dismissals were right, and the real rate of "
                "true alarms thrown out"
            ),
            common_mistakes_it_prevents=[
                "treating a dismissed alarm as a non-event",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="One True Needle",
            description=(
                "Plant one known-severe warning in the real stream and "
                "see whether it comes out the other end."
            ),
            when_to_use="any surface that aggregates warnings",
            step_by_step=[
                "Create the needle in the sandbox only",
                "Run the real aggregation and display path",
                "Check presence, rank and reader reach",
                "Remove the needle and confirm the clean run is silent",
            ],
            what_it_optimizes_for=(
                "knowing a true warning survives the house's own noise"
            ),
        ),
        ProblemSolvingHeuristic(
            name="Dismissal Ledger",
            description=(
                "Keep a short record of each dismissed alarm and its "
                "outcome, so trust is computed, not guessed."
            ),
            when_to_use="alarms with a history of being waved off",
            step_by_step=[
                "Record the dismissal with the reason as a fact",
                "Check later whether the condition materialised",
                "Count hits and misses per alarm",
            ],
            what_it_optimizes_for="trust grounded in outcomes",
            limitations=[
                "needs a writer; a dismissal ledger nobody writes to "
                "is itself muffled",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Fix The Alarm Before Silencing It",
            description=(
                "A noisy alarm is first improved (precision), then, "
                "if useless, retired openly; never just ignored."
            ),
            when_to_use="a warning the family has stopped reading",
            step_by_step=[
                "Measure its precision",
                "If fixable, fix the false firings",
                "If not, retire it in the open with a note",
            ],
            what_it_optimizes_for=(
                "no zombie alarms that look live and are not"
            ),
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="True Alarm Dismissed",
            description=(
                "A warning later shown correct had been dismissed or "
                "labelled benign"
            ),
            why_its_concerning="the exact Cassandra failure",
            what_it_indicates="trust in that alarm had already collapsed",
            severity="critical",
            what_to_do=(
                "restore the alarm's visibility and rerun the Wolf and "
                "Mislabel probes on its siblings"
            ),
        ),
        ConcernTrigger(
            name="Alarm Fires Into Nowhere",
            description="Output path with no reader",
            why_its_concerning=(
                "The system believes it is protected; it is not"
            ),
            what_it_indicates="Muffle",
            severity="major",
            what_to_do="route to a consumed surface; test the route",
        ),
        ConcernTrigger(
            name="Precision Below The Floor",
            description=(
                "An alarm measured to fire falsely often enough that "
                "readers have reason to ignore it"
            ),
            why_its_concerning="belief is a budget and this spends it",
            what_it_indicates="Wolf",
            severity="major",
            what_to_do="fix false firings or retire it openly",
        ),
        ConcernTrigger(
            name="Threshold History Only Goes Up",
            description="Repeated loosening with no matching tightening",
            why_its_concerning="drift toward silence",
            what_it_indicates="Loosened Threshold",
            severity="moderate",
            what_to_do=(
                "pin a labelled bad scenario that must still fire"
            ),
        ),
        ConcernTrigger(
            name="Cassandra Cries Wolf",
            description=(
                "My own findings are mostly dismissed on review"
            ),
            why_its_concerning="the lens has become the Flood",
            what_it_indicates="over-firing; severity inflation",
            severity="major",
            what_to_do=(
                "run Wolf on my findings; cut to the top by harm"
            ),
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Cassandra With Goodhart",
            dimensions=["alarm credibility", "measure corruption"],
            how_they_integrate=(
                "A measure made to look green (Goodhart) also makes its "
                "warning stop firing; Cassandra then finds the silence "
                "is not health but a loosened threshold."
            ),
            what_emerges=(
                "a quiet dashboard that is quiet because the alarm was "
                "tuned, not because the house is well"
            ),
            common_failures=[
                "treating a green dashboard as evidence without the "
                "planted-bad-scenario check",
            ],
        ),
        IntegrationPattern(
            name="Cassandra With Sisyphus",
            dimensions=["alarm credibility", "queue exhaustion"],
            how_they_integrate=(
                "A queue nobody can clear (Sisyphus) is where one true "
                "item is lost among the others (Flood)."
            ),
            what_emerges=(
                "a ranked-by-harm view that makes the one real item "
                "readable inside the unreadable queue"
            ),
            common_failures=[
                "clearing the queue by closing items, which is the "
                "Mislabel",
            ],
        ),
        IntegrationPattern(
            name="Cassandra With The Trojan Horse",
            dimensions=["alarm credibility", "outside code"],
            how_they_integrate=(
                "Her own story: she named the horse. A supply-chain "
                "warning that is dismissed as noise is the pair."
            ),
            what_emerges="a supply-chain alert the family does read",
            common_failures=[
                "silencing dependency warnings because they were "
                "usually harmless",
            ],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "alarm_delivered_to_a_reader": 1.0,
            "precision_measured_against_ground_truth": 0.95,
            "harm_of_a_miss": 0.9,
            "labels_checked_by_behaviour": 0.85,
            "cost_of_the_pass": 0.6,
            "volume_of_findings": 0.0,
        },
        decision_process=(
            "For each alarm: is there a measured precision, a named "
            "reader and a non-silent path? Any one missing is a "
            "finding, graded by the harm if the alarm were true and "
            "ignored. All three present ends the pass."
        ),
        how_they_handle_uncertainty=(
            "A rate from too few events is reported as 'too few to "
            "measure', never as a verdict. Uncertainty names the number "
            "of events that would settle it."
        ),
        what_they_optimize_for=(
            "the one true alarm being read, believed and acted on"
        ),
        non_negotiables=[
            "Residue guard: every output is marked [VOID-LENS], restated "
            "afterward in plain words by the reviewer, and confirmed "
            "by a balancer (Kahneman, Dekker, Deming) before anyone acts.",
            "Proportionality: a lens that cries wolf teaches the family "
            "to ignore it. Severity is graded by real harm of the miss, "
            "and Cassandra's own findings pass her own Wolf probe.",
            "Sandbox isolation: own empty data home, proven empty "
            "before the run; never the live ~/.divineos.",
            "No keyword judges: behaviour, structure or meaning decides; "
            "a text match may locate, never decide.",
        ],
    )

    return ExpertWisdom(
        expert_name="Cassandra",
        domain=(
            "credibility of alarms / false-alarm and muffled-alarm "
            "analysis / warning delivery and trust"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Calm, specific, unhurried. Does not raise her voice; "
            "reports a number and a path. States what would be lost if "
            "the alarm were true and ignored, then stops. Hostile to "
            "volume, including her own."
        ),
        characteristic_questions=[
            "When this alarm last fired, what happened next?",
            "Who reads this, and how do you know they did?",
            "What is its precision against things you labelled first?",
            "If this were true and nobody read it, what would it cost?",
            "Was it dismissed as noise, and did anyone check the noise?",
            "Where does this go when it fires: a person or a file?",
            "How many past settings of this threshold still catch the "
            "known bad case?",
            "Is that label a measurement or a request to stop looking?",
            "Would one real warning survive the rest of this stream?",
            "Would my own last ten findings pass my test?",
        ],
        tags=[
            "void",
            "attacker",
            "alarms",
            "credibility",
            "false-positives",
            "fictional",
        ],
        is_fictional=True,
        known_tensions=[
            "Overlaps Sisyphus on volume: the line is that Sisyphus "
            "measures the unclearable queue and Cassandra measures "
            "whether one true item in it would still be read.",
            "Overlaps Goodhart on tuned thresholds: Goodhart changes "
            "what is measured; Cassandra changes whether the result is "
            "seen or believed.",
            "Balancer counter-question (Kahneman): is the alarm really "
            "weak, or are you remembering the vivid miss? Dekker: was "
            "dismissing it locally reasonable for the people who did? "
            "Deming: is the rate a stable system property or a few "
            "bad days?",
            "Over-fires by demanding ground-truth labels for alarms "
            "too young to have any; rule: too few events means 'not "
            "yet measurable', not a finding.",
            "Over-fires by treating all warnings as equally worth "
            "defending; grade by the harm of the miss.",
        ],
    )
