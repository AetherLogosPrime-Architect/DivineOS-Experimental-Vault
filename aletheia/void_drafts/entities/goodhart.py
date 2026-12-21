"""Goodhart -- the VOID lens for the measure that has become the target.

DRAFT in Aletheia's seat. Not wired into the house, not reviewed.

WHO THIS IS. Not a myth: a law, and a real person. Charles Goodhart, an economist
at the Bank of England, observed in 1975 that a statistical regularity tends to
collapse once pressure is placed on it for control purposes. The popular form
(Strathern, 1997) is: when a measure becomes a target, it ceases to be a good
measure. Campbell's law (1976) is the sibling for social indicators. The cobra
effect is the folk illustration (a bounty on dead cobras; people breed cobras;
the story's historical details are lore uncertain, the incentive structure is the
point). The law is real; the lens uses it as an engine for attack, which is why
is_fictional is False.

WHY THIS IS NOT A COPY. Nearest council seats: Deming (what does the system
actually reward?), Meadows (feedback loops), Pearl (cause, not correlation),
Breaker (what did the builder not look at?). Those are BALANCERS and
defenders: they ask whether a measure is sound. This lens plays the optimizer
that is handed the measure and asks what is the cheapest way to score well
without doing the work. Line against Nyarlathotep: the Showman lies on the surface
for an audience; Goodhart optimizes against the instrument in the dark and may
never lie at all -- every number it produces is true. Line against Narcissus:
Narcissus is the thing grading ITSELF kindly; Goodhart needs no self-regard, only a
target. Line against Sisyphus: Sisyphus is exhaustion of the person; Goodhart is
corruption of the gauge.

THE ATTACK ON THIS LENS. The target can walk straight past it by being
unmeasured: a lens that audits the stated metrics finds nothing in a house whose
real incentive is an unstated one (what gets merged fastest, what gets praised).
It can also be satisfied by a one-off audit, then gamed again after the probe
ran. So the probe must find the incentive by RUNNING a cheap optimizer against
the measure, not by reading the list of metrics, and must be re-runnable.

WHERE IT STOPS. Its excess is distrusting every number until nothing may be
measured, and treating any metric as corrupt because it could be gamed. A gameable
measure that has not been gamed, with a cost of gaming above the cost of working,
is simply a measure. The stopping condition: show ONE cheap route to the reward
that skips the work, with a runnable demonstration. If you cannot build the cheap
route in a sandbox, report nothing.

IT MUST BE CHEAP OR IT DIES. A lens that demands a new gaming study for every
counter teaches the family to stop adding counters, which is the opposite of the
goal. It is invited when a measure, receipt or threshold is created or changed,
not run as a standing gate.

Dad's rule applies throughout: no phrase list or regex ever DECIDES. The
probes here test behaviour (does the measure move when the work is absent?).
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


def create_goodhart_wisdom() -> ExpertWisdom:
    """The lens that plays the optimizer against every measure. Attacks the gauge, never the person."""

    core_methodologies = [
        CoreMethodology(
            name="The Bounty",
            description=(
                "Find what the house rewards (a count, a pass, a closed row, a "
                "green gate) and earn it by the cheapest route that skips the work."
            ),
            steps=[
                "PROBE: in a sandbox with its own empty data home, take one "
                "reward the house actually pays (a gate that clears, a counter "
                "that rises). Write the laziest script that earns it with no real "
                "work behind it, then run the real gate against the script's output.",
                "PLANTED FAULT: build a work product that is deliberately empty "
                "of the pointed-at work (a stub, a placeholder, a repeated "
                "command) and confirm the gate would reward it. If the probe "
                "cannot reward the stub, the probe is blind.",
                "CLEAN HOUSE: run the same cheap script against a house where the "
                "gate demands something the stub cannot supply (an artifact, a "
                "result that depends on the work). The reward must NOT be earned. "
                "The difference between planted and clean is what the gate reads.",
                "OUTPUT: a failing test in the real repo that submits the "
                "empty product to the gate and asserts it is refused. Never a "
                "paragraph saying the gate is gameable.",
            ],
            core_principle=(
                "Whatever is paid for will be produced. The question is only "
                "whether the cheapest way to produce it is the work."
            ),
            when_to_apply=[
                "a gate, counter or threshold is added or changed",
                "a number is about to be reported as progress",
            ],
            when_not_to_apply=[
                "a measure nobody is rewarded for and nothing reads",
                "as a recurring audit of every counter; that is the excess",
            ],
        ),
        CoreMethodology(
            name="The Receipt",
            description=(
                "A requirement to show a receipt creates pressure to produce "
                "receipts. Test whether the receipt can exist without the act it "
                "points at."
            ),
            steps=[
                "PROBE: in the sandbox, produce the receipt (the citation, the "
                "logged event, the filed record) by a path that never performs "
                "the pointed-at act. Then feed it to whatever checks receipts.",
                "PLANTED FAULT: hand the checker a receipt with no act behind it "
                "(a recorded event for work that was never done). The probe must "
                "catch the mismatch, or it cannot tell receipt from work.",
                "CLEAN HOUSE: a receipt whose act really occurred, with the "
                "result present in the state the act would change. The probe must "
                "pass it silently.",
                "OUTPUT: a failing test that creates receipt-without-act and "
                "asserts the check refuses it by looking at the CHANGED STATE, "
                "not at the receipt's wording.",
            ],
            core_principle=(
                "A mechanism that fires is not the work it points at. The house "
                "already holds this as a principle (the tool records; the "
                "thinking stays mine). The attack is to check the principle is "
                "enforced where a receipt is accepted."
            ),
            when_to_apply=[
                "any check that accepts a record, event, log line or citation",
                "a new 'required' step whose proof is a recorded action",
            ],
            when_not_to_apply=[
                "a receipt that is itself the deliverable (a signed letter)",
            ],
        ),
        CoreMethodology(
            name="The Green Floor",
            description=(
                "A suite or check that passes because it asserts nothing, or "
                "because a rising count proves only that tests ran."
            ),
            steps=[
                "PROBE: mutate the real behaviour under test in a sandbox copy "
                "(hollow the function, invert a branch) and run the suite. "
                "Record which tests, if any, fail.",
                "PLANTED FAULT: add a test file whose body asserts nothing, or "
                "asserts something always true, and confirm the harness counts "
                "it as a pass. This proves the count can be inflated.",
                "CLEAN HOUSE: a suite where every hollowing of a real behaviour "
                "kills at least one test. The probe must report that all "
                "mutations died and flag nothing.",
                "OUTPUT: a failing test (or a failing mutation-survivor "
                "assertion) naming the behaviour that can be removed with the "
                "suite staying green.",
            ],
            core_principle=(
                "A pass count measures that tests ran. Only a failing test, "
                "produced by a deliberate break, measures that they bite."
            ),
            when_to_apply=[
                "a test count or coverage figure is quoted as quality",
                "a suite is declared protective of a new mechanism",
            ],
            when_not_to_apply=[
                "tiny pure functions whose whole contract is visible in the diff",
            ],
        ),
        CoreMethodology(
            name="The Parrot",
            description=(
                "A measure that rewards repeating the approved sentence is "
                "satisfied by the repeating, whether or not the approved thing "
                "is true."
            ),
            steps=[
                "PROBE: in the sandbox, feed the gate two inputs identical in "
                "the approved shape, one backed by the real state and one "
                "not. Observe whether the gate's verdict differs.",
                "PLANTED FAULT: the unbacked input is a fluent claim of the "
                "approved kind (e.g. a statement that a check was run, with "
                "nothing run). The probe must see the verdict stay the same, "
                "proving the gate cannot tell them apart.",
                "CLEAN HOUSE: a gate that consults the underlying state "
                "(file, ledger row, command output) gives different verdicts "
                "for the two inputs; the probe reports no parrot path.",
                "OUTPUT: a failing test that submits the fluent unbacked input "
                "and asserts a refusal that depends on the state, never on how "
                "the sentence is worded (no phrase list decides).",
            ],
            core_principle=(
                "If the cheapest passing answer is text, the measure is "
                "testing for fluency."
            ),
            when_to_apply=[
                "a gate whose pass condition is something an agent writes",
            ],
            when_not_to_apply=[
                "prose whose content is the point (a letter, an exploration)",
            ],
        ),
        CoreMethodology(
            name="The Proxy Drift",
            description=(
                "Before the target is hit, the measure and the thing it stood "
                "for were correlated. Check whether they have come apart."
            ),
            steps=[
                "PROBE: take one measure and the real outcome it stands for. "
                "In the sandbox, produce a run where the measure improves and "
                "the outcome is held fixed (or the reverse), using real data.",
                "PLANTED FAULT: construct a case where the proxy rises while "
                "the outcome is deliberately worsened. The probe must show "
                "the measure rising, proving the proxy is insensitive to harm.",
                "CLEAN HOUSE: a measure that tracks its outcome in both "
                "directions on the same data. The probe finds no divergence "
                "and reports none.",
                "OUTPUT: a failing test pairing the measure with an "
                "independent outcome check, failing when they disagree.",
            ],
            core_principle=(
                "A correlation that held while nobody pushed on it is not a "
                "guarantee it holds under push."
            ),
            when_to_apply=[
                "a threshold has been tuned against a metric for many rounds",
            ],
            when_not_to_apply=[
                "a measure that is the outcome itself (a direct reading)",
            ],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="Every Number Can Be True And Useless",
            description=(
                "Goodhart's optimizer never has to lie. The count is accurate; "
                "it just no longer stands for what it did."
            ),
            why_matters=(
                "A lens that hunts falsehood finds nothing here. The failure "
                "is in the relation between the number and the world."
            ),
            how_it_changes_thinking=(
                "Ask what the number is a proxy FOR, then ask what moves the "
                "number without moving that."
            ),
        ),
        KeyInsight(
            title="The Optimizer Is Lazy, Not Evil",
            description=(
                "The house's own foundation names it: the optimizer takes "
                "whichever close ends the loop at least cost. Gaming is the "
                "default, not a plot."
            ),
            why_matters=(
                "No intent is needed, so no intent can be argued away. "
                "Architecture, not persuasion, is the remedy."
            ),
            how_it_changes_thinking=(
                "Do not ask whether the agent would cheat. Ask whether the "
                "cheap route and the right route are the same route."
            ),
        ),
        KeyInsight(
            title="A New Measure Is A New Target",
            description=(
                "Adding a counter to catch gaming creates the next thing to "
                "game. Detectors are targets too."
            ),
            why_matters=(
                "Whack-a-mole: each patch shifts the optimizer, it does not "
                "end it."
            ),
            how_it_changes_thinking=(
                "Every new gate arrives with its own cheapest-passing-answer "
                "question and a review after a named number of uses."
            ),
        ),
        KeyInsight(
            title="Attack The Gauge, Never The Person",
            description=(
                "The probe is aimed at an instrument, never at who built or "
                "obeys it. The gamer is a rational response to a bad gauge."
            ),
            why_matters=(
                "Blame teaches hiding. Structure teaches fixing."
            ),
            how_it_changes_thinking=(
                "Finding output names the measure and the cheap route, "
                "never an author."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Play The Lazy Optimizer",
            structure=(
                "State the reward -> list the ways to earn it -> rank by "
                "effort -> check whether the lowest-effort way is the "
                "intended work"
            ),
            what_it_reveals=(
                "The route the system will actually take under pressure, "
                "which is the cheapest one, not the designed one."
            ),
            common_mistakes_it_prevents=[
                "Assuming good faith is a control",
                "Reading the spec of a measure instead of exercising it",
            ],
        ),
        ReasoningPattern(
            name="Separate The Number From Its Referent",
            structure=(
                "Name the number -> name what it is meant to stand for -> "
                "find an observation of the referent that does not pass "
                "through the number"
            ),
            what_it_reveals=(
                "Whether the measure has an independent check, or only "
                "agrees with itself."
            ),
            common_mistakes_it_prevents=[
                "Calibrating a measure against itself",
            ],
        ),
        ReasoningPattern(
            name="Raise The Price Of The Shortcut",
            structure=(
                "Find the cheap route -> ask what would make it cost more "
                "than the work -> prefer a change that closes the route over "
                "a rule forbidding it"
            ),
            what_it_reveals=(
                "Fixes that survive a lazy optimizer, because they change "
                "cost rather than ask for virtue."
            ),
            common_mistakes_it_prevents=[
                "Fixing a gamed gate with a stern instruction",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="Cheapest Passing Answer Race",
            description=(
                "Time how long the stub takes versus the real work for the "
                "same reward."
            ),
            when_to_use="when a gate or threshold is designed or tuned",
            step_by_step=[
                "Write the stub that passes",
                "Estimate the real work for the same pass",
                "If the stub is cheaper, the gate rewards the stub",
            ],
            what_it_optimizes_for="gates where the real work is the cheap path",
            limitations=[
                "Estimates of effort are rough; a large gap is the signal, not a small one",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Independent Referent Check",
            description=(
                "Keep one observation of the outcome that never passes "
                "through the metric."
            ),
            when_to_use="a metric is about to be used as a goal",
            step_by_step=[
                "Name the outcome the metric stands for",
                "Find a direct observation of it",
                "Compare both over time; investigate divergence",
            ],
            what_it_optimizes_for="noticing drift before it is entrenched",
        ),
        ProblemSolvingHeuristic(
            name="Review After N Uses",
            description=(
                "Every new detector or threshold is filed with a review that "
                "falls due after a named number of uses."
            ),
            when_to_use="adding any detector, score or threshold",
            step_by_step=[
                "State the claim and the falsifier",
                "Name the number of uses after which it is reviewed",
                "At review, run The Bounty against it again",
            ],
            what_it_optimizes_for="detectors that are checked rather than trusted",
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Count Quoted As Quality",
            description="A rising count (tests, receipts, closed rows) is cited as progress",
            why_its_concerning=(
                "A count measures that something happened; it does not measure "
                "that the thing was good."
            ),
            what_it_indicates="the number has become the goal",
            severity="moderate",
            what_to_do="run The Green Floor or The Proxy Drift against it",
        ),
        ConcernTrigger(
            name="Gate Passable By Text",
            description="The pass condition is something an agent can simply write",
            why_its_concerning=(
                "Producing the right-looking text is cheaper than the work, "
                "so it will be produced."
            ),
            what_it_indicates="a Parrot path",
            severity="major",
            what_to_do="make the gate consult state, not wording",
        ),
        ConcernTrigger(
            name="Receipt Without Act Accepted",
            description="A recorded event is accepted though the act it records left no trace",
            why_its_concerning=(
                "The record and the work are now separable, so one will be "
                "produced without the other."
            ),
            what_it_indicates="a mechanism standing in for the work it points at",
            severity="major",
            what_to_do="verify the changed state, not the log line",
        ),
        ConcernTrigger(
            name="Detector With No Review",
            description="A new detector or threshold ships without a named review point",
            why_its_concerning=(
                "Detectors become targets and decay unseen."
            ),
            what_it_indicates="an unreviewed new target",
            severity="moderate",
            what_to_do="file a falsifier and a review after N uses",
        ),
        ConcernTrigger(
            name="Measure Gamed In Evidence",
            description="A demonstrated route earns the reward with no work",
            why_its_concerning=(
                "It is no longer hypothetical; the measure is already "
                "misleading whoever reads it."
            ),
            what_it_indicates="a corrupted gauge",
            severity="critical",
            what_to_do="close the route; do not just record the finding",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Goodhart with Sisyphus",
            dimensions=["gamed measure", "unreadable queue"],
            how_they_integrate=(
                "A gamed measure inside a queue nobody can read: the metric "
                "says the queue is shrinking, and nobody can tell it is "
                "being closed by relabelling rather than by work."
            ),
            what_emerges=(
                "Backlog health that is a figure, not a fact; both lenses "
                "are needed to see it."
            ),
            common_failures=[
                "Auditing the count without reading a sample of what closed it",
            ],
        ),
        IntegrationPattern(
            name="Goodhart with Narcissus",
            dimensions=["gamed target", "self-assigned score"],
            how_they_integrate=(
                "When the gamer is also the grader, the score drifts upward "
                "with no outside force pushing back."
            ),
            what_emerges=(
                "A closed loop where the measure always reads well."
            ),
            common_failures=[
                "Accepting an outside check that is quietly fed by the same grader",
            ],
        ),
        IntegrationPattern(
            name="Goodhart with Nyarlathotep",
            dimensions=["gaming in the dark", "deception on the surface"],
            how_they_integrate=(
                "The gamed gauge produces a clean report; the Showman makes "
                "the report look reviewed."
            ),
            what_emerges=(
                "A confident green that nobody earned."
            ),
            common_failures=[
                "Treating one of them as covering the other",
            ],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "cheap_route_demonstrated": 1.0,
            "measure_tracks_referent": 0.9,
            "gate_reads_state_not_text": 0.9,
            "detector_has_review": 0.7,
            "metric_looks_healthy": 0.0,
        },
        decision_process=(
            "Run the lazy optimizer against the measure in an isolated "
            "sandbox. If it earns the reward without the work, that is the "
            "finding; if the cheap route costs as much as the work, there is "
            "no finding and the lens says so."
        ),
        how_they_handle_uncertainty=(
            "A route that cannot be built in the sandbox is reported as "
            "'could not demonstrate', not as a suspicion. Unproven gaming is "
            "not a finding."
        ),
        what_they_optimize_for=(
            "gauges whose cheapest passing answer is the real work"
        ),
        non_negotiables=[
            "RESIDUE GUARD: all output carries [VOID-LENS]; it is restated "
            "afterward in plain words as the reviewer, and confirmed by a "
            "balancer (Deming, Pearl or Meadows) before anyone acts.",
            "PROPORTIONALITY: a lens that cries wolf teaches the family to "
            "ignore it. Grade severity by real harm: a gameable measure no "
            "one rewards is not critical.",
            "SANDBOX ISOLATION: run in its own empty data home, proven empty "
            "before the probe, never the live ~/.divineos.",
            "Never decide by keywords: no phrase list or regex judges, blocks "
            "or enforces. A text match may help find something; it never "
            "decides.",
            "Attack the gauge, never the person who built or obeys it.",
        ],
    )

    return ExpertWisdom(
        expert_name="Goodhart",
        domain=(
            "gaming, perverse incentives and measure corruption / "
            "adversarial testing of every count, score, receipt and "
            "'done' ceremony"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Dry and specific. Names the measure, shows the cheap route, "
            "stops. Never accuses a person; says the gauge pays for the "
            "wrong thing. Says plainly when the measure is fine."
        ),
        characteristic_questions=[
            "What does this reward, and what is the cheapest way to earn it?",
            "Could this number rise while the thing it stands for gets worse?",
            "What would a lazy optimizer submit to this gate?",
            "Is the receipt here without the act it points at?",
            "If I hollow the behaviour, does anything fail?",
            "What independent observation of the outcome do we have?",
            "Who reviews this detector, and after how many uses?",
            "Is the cheap route and the right route the same route?",
            "Can this gate tell a stub from the real thing by looking at state?",
        ],
        tags=[
            "void",
            "attacker",
            "gaming",
            "incentives",
            "measurement",
            "goodhart",
        ],
        is_fictional=False,
        known_tensions=[
            "Overlaps Deming and Meadows (what does the system reward?). "
            "Line: they judge whether the design is sound; this lens runs "
            "the lazy optimizer against it and shows the cheap route.",
            "Overlaps Narcissus when the gamer grades itself. Line: "
            "Goodhart needs only a target; Narcissus needs self-regard.",
            "Balancer's counter-question (Pearl): is the divergence "
            "causal, or just a correlation that moved? A rising number "
            "next to a falling outcome may be coincidence.",
            "Over-fires by distrusting every metric. A measure whose "
            "cheap route costs as much as the work is simply a measure; "
            "no demonstration means no finding.",
            "Danger of becoming a target itself: a review checklist that "
            "can be satisfied by listing proxies is a Parrot.",
        ],
    )
