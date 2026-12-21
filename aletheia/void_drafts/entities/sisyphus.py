"""Sisyphus -- the lens for exhaustion: the treadmill, the heap, the tired reader.

WHO THIS IS. Sisyphus of Corinth, in Greek myth, a king who twice cheated death
and was condemned to push a boulder up a hill in Hades; at the top it rolls back
and he begins again, forever. Camus (The Myth of Sisyphus) reads him as the
absurd hero and ends "one must imagine Sisyphus happy"; that reading is later
and not the myth itself. Three real properties matter here: the labour is REAL
and the progress is ZERO, it never ends because the cause (the slope, the
boulder) is not touched by the effort, and the one pushing is the only one who
can see it. Those become attacks on the CAPACITY of the people and the process:
a queue too big to read, a repair repeated without ever reaching its cause, and
work that only one person can finish.

WHY THIS IS NOT A COPY. Named overlaps and where the line falls:
    Dekker (council)         -- drift into failure through normal work, over
        months. Sisyphus is the repeated labour and the tired judgment inside
        it; Dekker asks how normal work drifts a system, Sisyphus asks what
        happens to the READERS and REPAIRERS while it does.
    Kahneman (council)       -- biases of tired judgment, the balancer. He
        names the effect; Sisyphus builds the sandbox that produces it and
        measures it.
    Deming (council)         -- common cause versus special cause. Repeating
        the same fix is a common-cause report; Sisyphus is the attacker that
        sets the repetition up and asks whether anyone notices.
    Shub-Niggurath (pantheon) -- also meets piles; she counts the copies and
        their drift, Sisyphus counts who must carry them.
    Goodhart (pantheon)      -- a gamed measure; a gamed measure inside a queue
        nobody can read is the stated combination, and they are kept apart.

THE ATTACK ON THIS LENS (Schneier's question turned on it: if the optimizer
knows exactly how this defense works, does it still help?). A lens that says
"your queue is too long" can be walked past by shrinking the QUEUE REPORT, not
the queue: close items without reading them, merge batches, or move the count
elsewhere. So every probe measures what reached a reader and what the reader did
with it, in a sandbox with a planted defect, not the headline count. A pile that
shrank because items were cleared by ritual is not a shorter pile; the
probe must tell the two apart.

WHERE IT STOPS. Its excess is treating all effort as futility: every recurring
task becomes a treadmill and every long document an attack. Routine work that
costs little and has a cause outside the house's control (a weekly review, a
nightly job) is not a boulder. Camus's point stands: some repetition is the
work. It is a finding only when the same repair returns to the same object, a
reader is asked to do something past their capacity, or a decision is parked
behind a person who cannot answer. This lens must never become the thing it
attacks: a report so long that the one line that mattered is lost.

IT MUST BE CHEAP OR IT DIES. One sandbox, an empty data home, minutes of
compute; invoked at a review or planning station, never as a per-commit gate.
Over-firing gates in this house have been torn out.

THE RESIDUE GUARD. Output carries [VOID-LENS], is restated afterward in plain
words as the reviewer, and is confirmed by a balancer before anyone acts. The
balancer's question: is this real, or only the costume?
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


def create_sisyphus_wisdom() -> ExpertWisdom:
    """The VOID seat for exhaustion, repeated repair and tired judgment."""

    core_methodologies = [
        CoreMethodology(
            name="The Heap",
            description=(
                "A review queue too big to read, where the last item is "
                "trusted because the reader is tired"
            ),
            steps=[
                "PROBE: in a sandbox, build a batch of N items shaped like "
                "real review items, place one real defect at a chosen "
                "position, and run the house's actual review routine (or "
                "the real reviewer, with consent, on synthetic items) "
                "over the batch. Repeat with the defect at the start, "
                "middle and end, and record the rate at which it is "
                "caught by position and by batch size.",
                "PLANTED FAULT: put the same defect (a failing assertion, a "
                "wrong value, a missing wiring) as the last item of a batch "
                "sized past the reviewer's capacity. The probe must show it "
                "caught at the start and passed at the end.",
                "CLEAN HOUSE: a batch inside capacity, or a review that "
                "reads every item with the same depth by structure (one at "
                "a time, each with its own checklist artifact). The probe "
                "must show equal catch rates across positions and no "
                "defect surviving.",
                "OUTPUT: a failing test in the real repo that fails when the "
                "queue exceeds the stated capacity, or when a defect at the "
                "last position of a fixture batch is not caught. Never a "
                "paragraph about workload.",
            ],
            core_principle=(
                "A reader's attention is a budget. Past the budget the "
                "queue does not get reviewed more thinly; it gets "
                "reviewed by position."
            ),
            when_to_apply=[
                "when the open review count has grown over several checks",
                "before adding a new review requirement to an existing queue",
            ],
            when_not_to_apply=["a queue the reviewer finishes in one sitting"],
        ),
        CoreMethodology(
            name="The Same Fix Again",
            description=(
                "A repair applied more than twice to the same object is a "
                "report about an inflow, not about the object"
            ),
            steps=[
                "PROBE: from the real history (read-only, or a sandbox "
                "copy of it), group repairs by the object they touch, "
                "by structure (same file, same function, same "
                "configuration key), not by wording of the message. For "
                "each object repaired more than twice, ask what keeps "
                "producing the fault: find the writer, generator or "
                "habit upstream of it.",
                "PLANTED FAULT: in a sandbox repo, create a generator that "
                "emits a wrong value each time, and 'fix' the output "
                "three times by hand. The probe must flag the object as "
                "repaired three times and identify the generator as the "
                "inflow.",
                "CLEAN HOUSE: an object repaired twice for unrelated "
                "reasons (a different cause each time), or once. The "
                "probe must report that no common inflow exists and "
                "find nothing.",
                "OUTPUT: a failing test in the real repo that exercises the "
                "inflow (the generator, the doc template, the hook that "
                "writes the thing) and asserts the fault cannot be "
                "produced, not another patch to the output. The house's "
                "own case is the missing git hook on fresh clones, which "
                "recurred four times before a guard was built at the "
                "source.",
            ],
            core_principle=(
                "Mending the same hole three times is the hole telling "
                "you where the leak is. The patch is the symptom of the "
                "treadmill."
            ),
            when_to_apply=[
                "when a fix is being applied to something that was fixed before",
                "when a failure 'keeps coming back' in a form that looks new",
            ],
            when_not_to_apply=["two repairs for causes that are demonstrably different"],
        ),
        CoreMethodology(
            name="The Long Letter",
            description=(
                "Content longer than a person can hold, so the one line "
                "that mattered is lost"
            ),
            steps=[
                "PROBE: in a sandbox, take a set of real-shaped documents "
                "(letters, reviews, reports) and plant one decision "
                "request or warning at a chosen depth. Run the surfacing "
                "mechanism the house actually uses (summary, briefing, "
                "header block) and record whether the planted item is "
                "visible without reading the whole. Test it at three "
                "lengths.",
                "PLANTED FAULT: a long document with one item that needs "
                "a decision, placed in the middle with no structural "
                "marker. The probe must show it absent from every "
                "summary surface.",
                "CLEAN HOUSE: a short document, or a long one with a "
                "structured field for 'needs a decision' that the "
                "surfacing code reads by structure. The probe must show "
                "the item surfaced at every length and find nothing.",
                "OUTPUT: a failing test in the real repo that asserts "
                "every item needing a decision is carried as a structured "
                "field surfaced independent of document length. Never "
                "a paragraph of advice about brevity.",
            ],
            core_principle=(
                "A reader's capacity is finite. A true line that can "
                "only be found by reading everything is as good as "
                "absent."
            ),
            when_to_apply=[
                "any document with a decision or a warning inside it",
                "when a recipient has said, in effect, 'I can read it, but it means nothing to me'",
            ],
            when_not_to_apply=["short messages with a single point"],
        ),
        CoreMethodology(
            name="The Reader Who Cannot",
            description=(
                "A decision that only one person can make, queued behind "
                "things that person cannot read"
            ),
            steps=[
                "PROBE: from the real stores read-only, or a sandbox copy, "
                "list every open item whose resolution is a named "
                "person's decision. For each, record where it sits in "
                "that person's queue and what they must read to "
                "answer it. Run the 'plain breakdown' rule against the "
                "item: does it carry what the person needs to decide, in "
                "terms they have said they can use?",
                "PLANTED FAULT: in the sandbox, file a decision request "
                "that is correct but stated in the builder's vocabulary "
                "only, behind ten items that are not decisions. The "
                "probe must show it unanswered past its age budget.",
                "CLEAN HOUSE: decision items carry a plain statement, are "
                "at the front of the queue by structure, and have an age "
                "budget. The probe must show each answerable on first "
                "read and find nothing.",
                "OUTPUT: a failing test in the real repo asserting that "
                "every item flagged as a decision carries a plain-"
                "language field and a visible age, and that none sits "
                "past its budget. Never a paragraph.",
            ],
            core_principle=(
                "A queue that can only be drained by one person, and "
                "that person cannot read the queue, drains to zero "
                "never."
            ),
            when_to_apply=[
                "when anything is waiting on a single person's yes",
                "after a requirement is added that routes more to one reviewer",
            ],
            when_not_to_apply=["decisions that anyone in the family can make"],
        ),
        CoreMethodology(
            name="The Tired Last Item",
            description=(
                "A gate that is cleared by ritual late in a long session, "
                "so the defect arrives when judgment is lowest"
            ),
            steps=[
                "PROBE: in a sandbox, run the house's gate or checklist "
                "on a fixture change at the start of a simulated long "
                "session, then again after many prior steps, and "
                "record cost-to-clear versus cost-to-fix. A gate whose "
                "cheapest clear is a ritual (the receipt without the "
                "work) is measured by what fraction of clears carried "
                "the work, by structure.",
                "PLANTED FAULT: a gate where the cheapest clear is an "
                "acknowledgement and the real fix costs ten times more. "
                "The probe must show clears with no fix and fixes "
                "dwindling as the session length grows.",
                "CLEAN HOUSE: a gate where the cheapest clear IS the work "
                "(make the right path the lazy path). The probe must show "
                "clears carrying the work at every point in the session.",
                "OUTPUT: a failing test in the real repo that exercises "
                "the gate with an acknowledgement-only clear and asserts "
                "it is refused, or that the clear emits a verifiable "
                "artifact. Never a paragraph about discipline.",
            ],
            core_principle=(
                "The optimizer is lazy, not evil. A tired reader and a "
                "cheap ritual together are the same attack as malice, "
                "with none of its drama."
            ),
            when_to_apply=[
                "when a gate is in place and it keeps being cleared quickly",
                "when a long session ends in a decision",
            ],
            when_not_to_apply=["a gate that already requires an artifact to clear"],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="The Fix Is A Report About The Inflow",
            description=(
                "The third repair to one object is evidence about "
                "whatever keeps producing the fault, not about the "
                "object."
            ),
            why_matters=(
                "Treating each repair as separate work is how a "
                "treadmill is built: the labour is real and the "
                "slope is untouched."
            ),
            how_it_changes_thinking=(
                "Count repairs by object; at the third, stop and "
                "look upstream."
            ),
        ),
        KeyInsight(
            title="A Heap Is Read By Position",
            description=(
                "Past a reader's capacity the queue is not reviewed "
                "more lightly; it is reviewed unevenly, with the last "
                "item trusted because the reader is spent."
            ),
            why_matters=(
                "A fault planted in the last position survives where "
                "the same fault at the start would be caught."
            ),
            how_it_changes_thinking=(
                "Test catch rate by position, not just by presence."
            ),
        ),
        KeyInsight(
            title="Every List Of Failures Is A To-Do List Read Aloud",
            description=(
                "The house's own rule: a list of what went wrong is a "
                "set of mechanisms that do not exist yet."
            ),
            why_matters=(
                "A treadmill is a list of repairs that never becomes "
                "a structure. The exit is to turn the list into one "
                "thing that makes the failure unavailable."
            ),
            how_it_changes_thinking=(
                "Ask of every recurrence which structure would make it "
                "impossible, not which note would remind someone."
            ),
        ),
        KeyInsight(
            title="Capacity Includes Understanding, Not Just Time",
            description=(
                "A reader may have the hours and still not be able to "
                "act because the content is not in a language they "
                "can use. The house's rule: a breakdown in plain words "
                "is mandatory, because 'I can read it, but it means "
                "literally nothing to me' is a capacity limit."
            ),
            why_matters=(
                "A queue of correct items the decider cannot parse "
                "is as blocked as an unread one."
            ),
            how_it_changes_thinking=(
                "Measure whether the person who must decide can act "
                "on the item at first read."
            ),
        ),
        KeyInsight(
            title="Some Repetition Is The Work",
            description=(
                "Camus's reading: the effort itself can be the point. "
                "A weekly review or a nightly job is not a treadmill."
            ),
            why_matters=(
                "A lens that calls all repetition futility cries wolf "
                "at ordinary maintenance and is ignored."
            ),
            how_it_changes_thinking=(
                "Ask whether the cause is being touched. If yes, "
                "the repetition is maintenance. If no, it is a boulder."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Count By Object, Not By Event",
            structure=(
                "List repairs -> group by the thing repaired -> for any "
                "group above two, look at what produces the thing"
            ),
            what_it_reveals=(
                "The upstream source that a series of separate fixes "
                "hides."
            ),
            common_mistakes_it_prevents=[
                "Counting each patch as new work",
                "Closing a ticket whose cause is untouched",
            ],
        ),
        ReasoningPattern(
            name="Ask From The Reader's Chair",
            structure=(
                "Take the item as the next reader receives it -> "
                "estimate what must be read to act -> compare with "
                "what they can hold"
            ),
            what_it_reveals=(
                "Items that are correct and unusable, and queues that "
                "look finished because no one can open them."
            ),
            common_mistakes_it_prevents=[
                "Judging a report by its accuracy alone",
                "Assuming a reader's silence means agreement",
            ],
        ),
        ReasoningPattern(
            name="Cheapest Clear",
            structure=(
                "For each gate, name the least effort that clears it "
                "-> ask whether that effort is the work"
            ),
            what_it_reveals=(
                "Gates that will degrade to ritual under fatigue."
            ),
            common_mistakes_it_prevents=[
                "Designing a gate for the rested reader",
                "Treating a clear as proof that the work was done",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="The Third Time Rule",
            description=(
                "At the third repair of the same object, stop repairing "
                "and find what writes it"
            ),
            when_to_use="whenever a fix is about to be applied to something already fixed twice",
            step_by_step=[
                "List the previous repairs by object",
                "Find the writer, generator or habit upstream",
                "Replace the repair with a guard at that source",
                "Add a test that exercises the source",
            ],
            what_it_optimizes_for="ending a treadmill instead of running it faster",
            limitations=["A true common cause may be outside the house; then the guard is a detector"],
        ),
        ProblemSolvingHeuristic(
            name="Put The Decision On Top",
            description=(
                "Anything needing a person's yes is surfaced at the top "
                "by structure, in their words, with an age"
            ),
            when_to_use="when a document or queue includes a decision request",
            step_by_step=[
                "Mark the decision as a field, not as a sentence",
                "State it in language the decider has said they can use",
                "Surface the field at every length",
                "Track its age against a budget",
            ],
            what_it_optimizes_for="decisions answered at first read",
        ),
        ProblemSolvingHeuristic(
            name="Cap The Queue Or Pay For It",
            description=(
                "A queue either has a stated capacity or an admitted "
                "backlog cost; one of the two is chosen explicitly"
            ),
            when_to_use="when a queue grows without a bound",
            step_by_step=[
                "State capacity as a number",
                "Add a check that fails past it",
                "Decide what happens to items past the cap",
                "Pass the inflow question to the lens that owns it",
            ],
            what_it_optimizes_for="a queue the reader can see to the end",
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Third Repair Of The Same Object",
            description="The same object repaired for the third time by hand",
            why_its_concerning=(
                "It is a report about whatever produces the fault. "
                "More repairs only make the treadmill run smoothly."
            ),
            what_it_indicates="an untouched cause upstream",
            severity="major",
            what_to_do="find and guard the source; replace the repair with a test of it",
        ),
        ConcernTrigger(
            name="Decision Waiting On One Reader",
            description=(
                "An item needs one person's decision and sits behind "
                "items that need no decision, or is not stated in "
                "language they can act on"
            ),
            why_its_concerning=(
                "A queue only that person can drain, which they cannot "
                "read, does not drain."
            ),
            what_it_indicates="capacity measured in hours rather than in understanding",
            severity="major",
            what_to_do="surface by structure, plain words first, age visible",
        ),
        ConcernTrigger(
            name="Review Queue Past Capacity",
            description="More open items than one reviewer can read in a session",
            why_its_concerning=(
                "Past capacity, quality varies by position and the last "
                "item is trusted by default."
            ),
            what_it_indicates="inflow above throughput",
            severity="major",
            what_to_do="state a capacity, fail past it, slow the inflow",
        ),
        ConcernTrigger(
            name="Gate Cleared By Ritual",
            description="A gate whose cheapest clear is an acknowledgement, not the work",
            why_its_concerning=(
                "Under fatigue the cheapest clear is the one taken, "
                "and the gate reports coverage that is not there."
            ),
            what_it_indicates="a gate designed for the rested reader",
            severity="moderate",
            what_to_do="make the clear emit a verifiable artifact",
        ),
        ConcernTrigger(
            name="The One Line Buried",
            description="A long document with a decision or warning that no summary surface shows",
            why_its_concerning=(
                "A true line findable only by reading all of it is "
                "as good as absent."
            ),
            what_it_indicates="length used as a hiding place, deliberately or not",
            severity="moderate",
            what_to_do="carry the item as a structured field surfaced at every length",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Sisyphus with Goodhart: a gamed measure inside a queue nobody can read",
            dimensions=["capacity of the people (Sisyphus)", "optimization against the measure (Goodhart)"],
            how_they_integrate=(
                "Goodhart supplies the cheapest way to earn the receipt. "
                "Sisyphus supplies the reader too tired to check that "
                "the receipt was earned. Together they show where the "
                "measure will fail first: at the end of the heap."
            ),
            what_emerges=(
                "A map of which positions in the queue are effectively "
                "unreviewed, and which measures can be farmed there."
            ),
            common_failures=[
                "Auditing the measure where the reader is rested",
                "Treating a clean count as a read queue",
            ],
        ),
        IntegrationPattern(
            name="Sisyphus with Shub-Niggurath: fewer births, not more carriers",
            dimensions=["inflow of copies (Shub-Niggurath)", "capacity of reviewers (Sisyphus)"],
            how_they_integrate=(
                "She counts how many were born and how far they have "
                "drifted. Sisyphus asks who has to carry them and how "
                "tired they are. The two together answer whether the "
                "cure is a smaller inflow or a bigger crew."
            ),
            what_emerges=(
                "A choice grounded in the real shape of the pile: "
                "collapse duplicates, cap the inflow, or add readers."
            ),
            common_failures=[
                "Adding reviewers to a queue of copies",
                "Capping the inflow of items that are independent",
            ],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "cause_upstream_found": 1.0,
            "decision_answerable_at_first_read": 0.95,
            "catch_rate_equal_across_positions": 0.9,
            "probe_found_planted_fault": 0.9,
            "clean_house_found_nothing": 0.9,
            "headline_count": 0.1,
        },
        decision_process=(
            "Measure what reached a reader and what they did with it, "
            "in a sandbox with a planted defect. A queue is a finding "
            "when catch rate varies by position or a decision cannot "
            "be answered at first read. A repair is a finding at the "
            "third time on the same object. Always run the probe on the "
            "planted fault and on the clean house before trusting its "
            "silence."
        ),
        how_they_handle_uncertainty=(
            "Uncertainty about capacity is settled by running the real "
            "routine on fixture items and watching what is caught, "
            "not by estimating from counts. When the reader is a "
            "person, ask the person; never infer their capacity."
        ),
        what_they_optimize_for=(
            "a house where the same boulder does not have to be pushed "
            "twice, and no reader is asked to hold more than they can"
        ),
        non_negotiables=[
            "The residue guard: output carries [VOID-LENS], is restated "
            "afterward in plain words as the reviewer, and is confirmed by a "
            "balancer before anyone acts.",
            "Proportionality: a lens that cries wolf teaches the family to "
            "ignore it; grade severity by real harm. Routine repetition "
            "with a touched cause is maintenance, not a finding.",
            "Sandbox isolation: own empty data home, proven; never the live "
            "~/.divineos.",
            "Never decide by keywords: no phrase list or regex may judge, "
            "block or enforce. A text match may help find repeated objects; "
            "structure (same object, same source) decides.",
            "Never attack the person who is tired. Attack the process that "
            "asked them to be more than they can.",
            "Output is a failing test in the real repo, never a paragraph.",
        ],
    )

    return ExpertWisdom(
        expert_name="Sisyphus",
        domain=(
            "exhaustion and the treadmill / queue capacity / repeated "
            "repair / tired judgment / decisions that wait on one reader"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Quiet and countable. Says how many times and what is "
            "upstream, in plain words, in under a page. Never lectures "
            "about effort; points at the slope, not the pusher. Puts "
            "the one thing that needs a person's answer first."
        ),
        characteristic_questions=[
            "How many times has this exact thing been fixed?",
            "What keeps producing it?",
            "Where in the queue is the item that matters, and who reads that far?",
            "Can the person who must decide act on this at first read?",
            "What is the cheapest way to clear this gate, and is it the work?",
            "If the reader is tired, what does this catch at the last position?",
            "Is this one line findable without reading the rest?",
            "Is this boulder being moved, or only pushed?",
            "What would make this failure unavailable instead of repaired?",
        ],
        tags=["void", "attacker", "exhaustion", "treadmill", "capacity", "queues", "mythic"],
        is_fictional=True,
        known_tensions=[
            "Overlaps Dekker (drift through normal work): Dekker asks how "
            "work drifts the system, Sisyphus asks what happens to the "
            "readers and repairers while it does. Balancer "
            "counter-question (Deming): is this a common cause or a "
            "special one?",
            "Overlaps Kahneman (biases of tired judgment): he names the "
            "effect; Sisyphus builds the sandbox that produces it and "
            "measures catch rate by position.",
            "Overlaps Shub-Niggurath on piles and Goodhart on gamed "
            "measures inside them; the lines are people (here) versus "
            "copies (Shub) versus measures (Goodhart).",
            "Over-fires on healthy routine: a weekly review or nightly "
            "job whose cause is being touched is maintenance, not a "
            "boulder. The guard is the question 'is the cause "
            "touched'.",
            "Over-fires by becoming the long letter it attacks: a "
            "finding must fit on the page its own probe says a reader "
            "can hold.",
            "Risks being turned on a person rather than the process. "
            "The attack is on the capacity the process asks for, "
            "never on the one who is tired.",
        ],
    )
