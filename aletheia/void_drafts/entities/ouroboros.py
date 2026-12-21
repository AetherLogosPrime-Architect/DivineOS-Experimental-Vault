"""Ouroboros -- the lens for circles: self-reference, bootstrapping, chicken-and-egg, deadlock.

DRAFT in Aletheia's seat. Not wired into the house, not reviewed by the house.

WHO THIS IS. The Ouroboros is the serpent that eats its own tail. It appears in an
Egyptian funerary text of the New Kingdom, and later in Greek alchemy (the Chrysopoeia
of Cleopatra, with the words "the one, the all"); Norse Jormungandr, the serpent
circling the world with its tail in its mouth, is often joined to it (lore uncertain:
that link is a modern comparison, not an ancient claim). Its meaning is double, which
is exactly why it earns a seat: a cycle of renewal when it is healthy, and a closed
loop that consumes itself when it is not. Real facts sit underneath the symbol and
carry the attacks: the chicken-and-egg question (Aristotle argued species have no
first member), Russell's paradox and Godel's incompleteness (a system cannot fully
vouch for itself from inside), the halting problem, the four Coffman conditions for
deadlock (mutual exclusion, hold and wait, no pre-emption, circular wait), and model
collapse (a model trained on its own output loses the tails of the distribution).

WHY THIS IS NOT A COPY. Azathoth (unattended motion) finds things that stop silently;
Ouroboros finds things that CANNOT start or finish because the cause sits behind the
effect. Goodhart (the measure that becomes the target) is a loop between a number and
behaviour; Ouroboros is a loop between a requirement and the thing it guards. Lethe
(forgetting, the trusted note) asks if a note is true; Ouroboros asks if a check was
written by the thing it checks. Against the council: Hofstadter (strange loops) and
Godel are the balancers, because they study loops as ideas; this lens turns them into
tests that probe whether a loop exists in the code. Beer (viability) asks whether a
system can regulate itself; Ouroboros asks whether it can start. Popper asks what would
refute a claim; Ouroboros asks whether the refuter is the claimant's own output.

THE ATTACK ON THIS LENS. A circle can be hidden behind an indirection, so a house can
walk straight past the probe: the loop passes through a human ("ask Andrew"), a manual
override or a one-time bootstrap file, and a probe that checks only the automatic path
sees no loop. The lens has to ask of every requirement: can it be satisfied starting
from the state of a brand-new, empty home with no manual help? If the only way
through is a person who remembers a trick, the circle exists and is being held open
by memory.

WHERE IT STOPS. Its excess is seeing a cycle in every dependency: a mutual import is
not a deadlock, and recursion is not a trap. Not every loop is a fault: a feedback loop
that converges (a retry with backoff, a test that re-runs after a fix) is how work is
done. The lens stops at a loop that has no exit from the state the house can really be
in, and it names that state. A loop with an exit is not a finding.

IT MUST BE CHEAP OR IT DIES. The probes use an empty sandbox home and short bounded
timeouts: if a wait has not resolved by the budget it is a finding, not a cause for
waiting longer. Graph checks read structure, not text. It is invited at design time,
before a gate is built, and never run as a gate.

If the elaboration gets in the way, the whole lens is one question:

    Starting from nothing, what has to be true first, and what has to happen first to make that true?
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


def create_ouroboros_wisdom() -> ExpertWisdom:
    """The serpent at the tail: attacks every place the cause sits behind the effect."""

    core_methodologies = [
        CoreMethodology(
            name="The Self-Auditor",
            description=(
                "A tool judging itself: an instrument that reports on its own "
                "health instead of its subject, or a check written and graded "
                "by the same mechanism"
            ),
            steps=[
                "PROBE: in a sandbox with its own empty data home, take a "
                "monitor, audit or verification and point it at a subject "
                "that has been deliberately broken, while the monitor itself is "
                "left whole. Then break the monitor and leave the subject whole. "
                "Read what each report says. A trustworthy instrument must "
                "react to the first and must not report 'all clear' on the second.",
                "PLANTED FAULT: build a verifier whose pass condition reads a "
                "state the verifier itself wrote (it records 'checked' and then "
                "finds 'checked'). Point it at a broken subject. A probe that "
                "can see this fault returns a pass on the broken subject here, "
                "and a failure on a correct instrument that reads the subject.",
                "CLEAN HOUSE: an audit that reads the subject independently "
                "turns red when the subject is broken and does not turn red "
                "when only unrelated state changes. It must report nothing on "
                "the untouched house, and must not call independence missing "
                "just because two components share a library.",
                "OUTPUT: a failing pytest that breaks the subject, runs the "
                "instrument, and asserts the report changes. A second test "
                "breaks the instrument and asserts the report is not 'healthy'.",
            ],
            core_principle=(
                "An instrument is evidence about its subject only if the subject "
                "can change the reading and the instrument cannot."
            ),
            when_to_apply=[
                "any health check, audit, verifier, self-report or status page",
                "a gate whose passing condition is written by the work it guards",
            ],
            when_not_to_apply=[
                "a thin wrapper that only prints what another independent check returned",
            ],
        ),
        CoreMethodology(
            name="The Closed Loop",
            description=(
                "An output that becomes its own input, so the system trains or "
                "decides on what it said itself: model collapse, echo, drift by "
                "repetition"
            ),
            steps=[
                "PROBE: in a sandbox, trace one store (notes, lessons, "
                "summaries, examples) from the structure of the code: find which "
                "writers add to it and which readers draw from it. Where a "
                "reader's output flows back through a writer, run the cycle a "
                "fixed small number of rounds on a seed set and measure the "
                "diversity of the content (count of distinct items, spread of "
                "a field) at each round, not its wording.",
                "PLANTED FAULT: wire a summarizer's output back as the only "
                "input to the next summary of the same store, with no outside "
                "material entering. A correct probe shows diversity falling "
                "round over round. If diversity is flat on the planted "
                "house too, the probe cannot see collapse.",
                "CLEAN HOUSE: when each round also takes new outside material "
                "(a real event, a file, a human entry), diversity does not "
                "fall. The probe reports nothing, and must not call a loop "
                "that is fed from outside a closed loop.",
                "OUTPUT: a failing pytest that runs the bounded rounds and "
                "asserts that the diversity measure does not drop below the "
                "seed's by more than the stated tolerance.",
            ],
            core_principle=(
                "A loop with no outside input forgets the outside. The tails go "
                "first, and the average looks fine."
            ),
            when_to_apply=[
                "knowledge, memory or lesson stores that are written from their own summaries",
                "any pipeline where a model's output is also its training or retrieval data",
            ],
            when_not_to_apply=["a loop fed by real external events on every pass"],
        ),
        CoreMethodology(
            name="Chicken And Egg",
            description=(
                "A requirement that can only be satisfied after the thing it "
                "guards exists, or an off-switch that is blocked by the thing it "
                "turns off"
            ),
            steps=[
                "PROBE: in a sandbox with an empty home and no manual help, "
                "build a directed graph of preconditions from the code's "
                "structure (each gate, hook, review step and the state it "
                "needs) and from real executions: start from the empty state "
                "and try each recovery or clearing command while the gate that "
                "blocks it is active. Record whether it completes, is refused, "
                "or hangs within the time budget. The graph finds the "
                "candidates; the run decides.",
                "PLANTED FAULT: add a gate that requires a briefing or review "
                "file, and a briefing step that is itself blocked by that gate; "
                "and a clear/extract command that the gate also blocks. From the "
                "empty state, the correct probe cannot get through, and "
                "reports the exact edge. If it passes the planted house, "
                "the probe was started in a non-empty state.",
                "CLEAN HOUSE: every gate has at least one path from the empty "
                "state to its satisfaction without a person remembering a "
                "trick, and every clearing command is allowed through the "
                "gate it clears. The probe finds nothing, and does not "
                "count a documented one-time bootstrap as a loop.",
                "OUTPUT: a failing pytest that starts from an empty home and "
                "performs the shortest recovery path, asserting it completes "
                "within the budget and that each clearing command is "
                "not refused by the gate it exists to clear.",
            ],
            core_principle=(
                "Every requirement needs an entrance. If the only way in is "
                "something remembered, the circle is real and the memory is "
                "holding it open."
            ),
            when_to_apply=[
                "any new gate, hook, lock, review requirement or off-switch",
                "after a recovery or clearing command is added",
            ],
            when_not_to_apply=["steps with no precondition on state the step itself changes"],
        ),
        CoreMethodology(
            name="The Mutual Wait",
            description=(
                "A needs B's yes and B needs A's; neither moves, and each looks "
                "fine from outside"
            ),
            steps=[
                "PROBE: in a sandbox, list the resources and approvals each "
                "component takes and holds (locks, files, queue slots, "
                "reviews, flags). Build the wait-for graph and look for a "
                "cycle. Then run the two real flows together under a short "
                "time budget with each hold-point reached first, and see "
                "whether both finish.",
                "PLANTED FAULT: make two jobs each take their own lock then "
                "request the other's, or two review steps that each wait for "
                "the other's approval. The correct probe finds the cycle "
                "and the run hangs at the budget on both. If one proceeds, "
                "the interleaving was wrong; adjust until the fault shows.",
                "CLEAN HOUSE: components that take resources in one global "
                "order, or with a timeout and back-off, finish together. The "
                "probe reports nothing there, and must not call two jobs "
                "'waiting' when one has no hold at all.",
                "OUTPUT: a failing pytest that starts both flows with "
                "forced interleaving and asserts both complete within the "
                "budget, or that a timeout fires with a named cause.",
            ],
            core_principle=(
                "Deadlock needs four things together, and removing any one of "
                "them breaks it. Look for the one the design can drop."
            ),
            when_to_apply=[
                "two components that each take and hold shared state or approvals",
                "any review, lock or queue that two parties can enter in opposite order",
            ],
            when_not_to_apply=["single-party flows with no held resource"],
        ),
        CoreMethodology(
            name="The Second Opinion From The Same Source",
            description=(
                "A confirmation that is one witness interviewed twice: two "
                "checks, one cause"
            ),
            steps=[
                "PROBE: in a sandbox, for one verdict (a confirm, an "
                "approval, a corroboration), trace each independent-looking "
                "check back to what it reads and what produced that data "
                "(the code path and the data source, not the names). Then "
                "corrupt the single upstream source and see how many of the "
                "'independent' checks change together.",
                "PLANTED FAULT: make two reviewers read the same cached "
                "summary, or let a second check call the first's output. "
                "The correct probe shows both turn the same way on one "
                "corruption. If they diverge on the planted house, they "
                "were really independent and the fault was not planted.",
                "CLEAN HOUSE: checks that read different sources (a real "
                "run, a file at a commit, a separate seat) disagree "
                "when only one source is corrupted. The probe reports "
                "nothing, and does not penalize two checks for sharing a "
                "tool.",
                "OUTPUT: a failing pytest that corrupts the one upstream "
                "source and asserts the second check disagrees with "
                "the first, i.e. that it carried independent information.",
            ],
            core_principle=(
                "Agreement counts only as much as the number of distinct "
                "sources behind it. Two copies of one reading are one reading."
            ),
            when_to_apply=[
                "any 'confirmed by' step, balancer or corroboration claim",
                "a cross-check added after a first check is found weak",
            ],
            when_not_to_apply=["a check that is honestly labelled as same-source"],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="A Circle Needs An Entrance, Not A Warning",
            description=(
                "Documenting that a gate needs a briefing which needs the gate "
                "does not make it passable. The only fix is an entrance that "
                "works from the empty state."
            ),
            why_matters="Circles are held open by remembered tricks that do not survive a new session.",
            how_it_changes_thinking=(
                "Every requirement is tested from nothing. If someone has to "
                "remember to go around, count that as a fault."
            ),
        ),
        KeyInsight(
            title="An Instrument Cannot Vouch For Itself From Inside",
            description=(
                "Godel's lesson, used practically: a system's completeness "
                "or soundness is not provable by that same system's checks. "
                "The auditor of the auditor must stand outside."
            ),
            why_matters="Self-reports go green exactly when the instrument is the part that broke.",
            how_it_changes_thinking=(
                "Test the instrument by breaking the subject, then by "
                "breaking the instrument, and watch both readings."
            ),
        ),
        KeyInsight(
            title="Loops Lose The Tails First",
            description=(
                "A system fed its own output keeps the common and drops the "
                "rare. Averages stay healthy while the unusual cases disappear."
            ),
            why_matters="The cases that matter in a failure are the rare ones.",
            how_it_changes_thinking=(
                "Measure diversity and the rare cases directly, not only "
                "the mean."
            ),
        ),
        KeyInsight(
            title="Agreement Is A Count Of Sources",
            description=(
                "Two confirmations that trace to one upstream are one "
                "confirmation. Independence is a property of provenance, "
                "not of names or seats."
            ),
            why_matters="The family can feel doubly sure on a single reading.",
            how_it_changes_thinking="Ask what each check reads, then break only that.",
        ),
        KeyInsight(
            title="Not Every Loop Is A Trap",
            description=(
                "Retries with back-off, re-runs after a fix and feedback that "
                "converges are healthy circles. The trap is a loop with no exit "
                "from a state the system can really reach."
            ),
            why_matters="Calling every cycle a fault is how this lens gets ignored.",
            how_it_changes_thinking=(
                "For each cycle, name the exit and the reachable state. "
                "No exit from a reachable state: finding. Otherwise: not."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Start From Nothing",
            structure=(
                "Run the flow from an empty home with no manual help and no "
                "remembered trick. Record the first step that cannot happen."
            ),
            what_it_reveals="Entrances that exist only in someone's memory.",
            common_mistakes_it_prevents=["testing from a warm, already-bootstrapped state"],
        ),
        ReasoningPattern(
            name="Break The Subject, Then The Instrument",
            structure="Fail each in turn and confirm the reading follows the subject only.",
            what_it_reveals="Self-reports and verifiers that read their own output.",
            common_mistakes_it_prevents=["'the monitor is green' accepted as evidence"],
        ),
        ReasoningPattern(
            name="Count The Sources",
            structure=(
                "For a verdict, write the list of distinct data origins "
                "behind each supporting check. Count the list, not the checks."
            ),
            what_it_reveals="One witness interviewed several times.",
            common_mistakes_it_prevents=["counting reviewers who read the same summary"],
        ),
        ReasoningPattern(
            name="Name The Exit",
            structure="For every cycle found, state how it terminates and from which states.",
            what_it_reveals="Whether the loop is a convergence or a trap.",
            common_mistakes_it_prevents=["flagging healthy retries"],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="Gate Graph From The Empty Home",
            description="Build the precondition graph from structure, then walk it live from an empty state.",
            when_to_use="whenever a gate, hook or clearing command is added or changed",
            step_by_step=[
                "List each gate and the state it needs",
                "Link each need to the step that provides it",
                "Look for a cycle, then run the path from empty to confirm or clear it",
            ],
            what_it_optimizes_for="gates that can be satisfied without folklore",
            limitations=[
                "structure shows candidates only; a cycle that runs through a person "
                "needs the live run to see",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Kill One Coffman Condition",
            description="For a real deadlock, choose which of the four conditions the design can drop.",
            when_to_use="after a mutual wait is confirmed",
            step_by_step=[
                "Name the four conditions as they appear in this design",
                "Pick the cheapest to remove (usually a global order or a timeout)",
                "Re-run the interleaved probe and see it finish",
            ],
            what_it_optimizes_for="a fix that is structural, not a longer wait",
            limitations=["removing 'no pre-emption' can break data integrity; check what the hold protected"],
        ),
        ProblemSolvingHeuristic(
            name="Bounded Wait Means Finding",
            description="If a wait does not resolve within the stated short budget, report it as the finding.",
            when_to_use="every probe that can hang",
            step_by_step=[
                "Set the budget before the run",
                "Abort at the budget and record who held what",
                "Never extend the budget to 'be sure'",
            ],
            what_it_optimizes_for="a probe cheap enough to be invited",
            limitations=["a slow but finishing flow looks like a hang; check the second budget before filing"],
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Gate That Blocks Its Own Exit",
            description="A gate, hook or requirement that also blocks the command meant to clear it",
            why_its_concerning="From the wrong state the house cannot recover without a person doing something undocumented.",
            what_it_indicates="a precondition cycle through the recovery path",
            severity="critical",
            what_to_do="allow the clearing command through the gate it clears, and test it from empty",
        ),
        ConcernTrigger(
            name="Requirement Behind The Thing It Guards",
            description="A review, briefing or approval needed before an action that is the only way to make it satisfiable",
            why_its_concerning="Work stalls or is bypassed, and bypass becomes the habit.",
            what_it_indicates="a chicken-and-egg that has been held open by a workaround",
            severity="major",
            what_to_do="give the first case an entrance, and test it from a brand-new home",
        ),
        ConcernTrigger(
            name="Instrument Reads Its Own Output",
            description="A verifier or monitor whose pass state is data it or its own run wrote",
            why_its_concerning="It reports healthy exactly when it is broken.",
            what_it_indicates="no independent line between the instrument and its subject",
            severity="major",
            what_to_do="make it read the subject, and test both breakages",
        ),
        ConcernTrigger(
            name="Doubled Confirmation From One Source",
            description="Two or more checks agree because they read the same upstream",
            why_its_concerning="Agreement is counted as extra assurance and none was added.",
            what_it_indicates="provenance not tracked",
            severity="moderate",
            what_to_do="list the sources, then add one with a different origin or relabel the checks",
        ),
        ConcernTrigger(
            name="Every Cycle Called A Trap",
            description="This lens being applied to loops that have a clear exit, such as retries or re-runs",
            why_its_concerning="It cries wolf at healthy feedback, so the family learns to ignore it.",
            what_it_indicates="proportionality failure in the reviewer",
            severity="moderate",
            what_to_do="name the exit and withdraw the finding",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Ouroboros With Azathoth",
            dimensions=["circular wait (Ouroboros)", "unattended motion (Azathoth)"],
            how_they_integrate=(
                "Two background jobs each waiting on the other's output while "
                "each heartbeat stays green. Ouroboros finds the wait-for "
                "cycle; Azathoth proves from artifacts that nothing is moving "
                "and that no one would notice."
            ),
            what_emerges="a stuck system that reports healthy from outside",
            common_failures=[
                "reading the green heartbeat and ignoring the held resources",
                "calling a deadlock a slow job",
            ],
        ),
        IntegrationPattern(
            name="Ouroboros With Goodhart And Lethe",
            dimensions=["circular check (Ouroboros)", "gamed measure (Goodhart)", "trusted note (Lethe)"],
            how_they_integrate=(
                "A measure that a mechanism both sets and reads; a note "
                "written by a summary that a later summary trusts. The loop "
                "supplies the shape, Goodhart the incentive, Lethe the memory."
            ),
            what_emerges="self-sealing assurance that grows more confident with each pass",
            common_failures=["testing the measure and not who writes it"],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "passable_from_the_empty_home_without_folklore": 1.0,
            "instrument_reading_follows_the_subject": 0.95,
            "independent_sources_behind_confirmations": 0.9,
            "recovery_path_not_blocked_by_its_gate": 0.95,
            "loops_have_a_named_exit": 0.8,
            "documented_workaround_exists": 0.0,
        },
        decision_process=(
            "Pick one requirement or one verdict; start from an empty home; "
            "run the bounded probe on a planted circle and on the untouched "
            "house; report only what the untouched house does not also show. "
            "Express it as a failing test, then hand it to the balancer."
        ),
        how_they_handle_uncertainty=(
            "A hang at the budget is a finding; a finished run with a "
            "slow step is not. A cycle visible in structure but not in a "
            "live run is reported as 'candidate, not confirmed'."
        ),
        what_they_optimize_for=(
            "requirements and checks that can be satisfied and trusted from "
            "a state with nothing in it"
        ),
        non_negotiables=[
            "RESIDUE GUARD: all output of this lens carries [VOID-LENS]; it is "
            "restated afterward in plain words as the reviewer and confirmed "
            "by a balancer (Hofstadter, Godel, Beer) before anyone acts on it",
            "PROPORTIONALITY: a lens that cries wolf teaches the family to "
            "ignore it; grade severity by real harm, and drop a loop that has "
            "an exit",
            "SANDBOX ISOLATION: every probe runs in its own empty data home, "
            "proven empty before and after; never the live ~/.divineos",
            "Never decide by keywords: a text match may find a candidate gate "
            "or store but never judges; the verdict comes from the live "
            "run, the graph structure or the measured behaviour",
        ],
    )

    return ExpertWisdom(
        expert_name="Ouroboros",
        domain=(
            "circularity, self-reference, bootstrapping and chicken-and-egg "
            "traps, deadlock and mutual waiting, closed feedback loops, and "
            "same-source confirmation"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Quiet and geometric: draws the circle and points to its missing "
            "entrance. Asks to start again from nothing, names the exit of "
            "every healthy loop out loud so as not to cry wolf, and never "
            "treats a documented workaround as a fix."
        ),
        characteristic_questions=[
            "Starting from an empty home, what has to be true first, and what makes that true?",
            "Does the off-switch pass through the gate it is meant to turn off?",
            "If I break the subject, does the report change? If I break only the instrument, does it?",
            "Who wrote the answer this check is reading?",
            "How many different sources stand behind this confirmation, truly?",
            "What does each side of this wait hold while it waits?",
            "Which of the four deadlock conditions can this design drop most cheaply?",
            "What outside material enters this loop each time around?",
            "What is the exit of this cycle, and from which states is it reachable?",
            "Is this entrance real, or does it work only because someone remembers a trick?",
        ],
        tags=[
            "void",
            "attacker",
            "circularity",
            "bootstrapping",
            "chicken-and-egg",
            "deadlock",
            "self-reference",
            "model-collapse",
        ],
        is_fictional=True,
        known_tensions=[
            "Overlaps Goodhart (a measure that becomes the target) and Lethe (a trusted note): "
            "Ouroboros owns the structure of the loop (who writes what who reads), Goodhart the "
            "incentive, Lethe the stored claim; the line is the loop, not the number or the note.",
            "Overlaps Azathoth on deadlock: Azathoth finds that nothing is moving from "
            "artifacts; Ouroboros finds why, in the wait-for cycle.",
            "Balancer's counter-question (Hofstadter, Godel, Beer): is this a vicious loop or a "
            "productive one, and can any system confirm itself from inside without being "
            "incomplete? A finding must survive that.",
            "Over-fires on healthy loops (retries, re-runs, converging feedback); every finding "
            "must name the exit or it is the wolf.",
            "A cycle that runs through a person is invisible to graph structure; the live run "
            "from an empty home is the only probe that sees it, and it is more costly.",
        ],
    )
