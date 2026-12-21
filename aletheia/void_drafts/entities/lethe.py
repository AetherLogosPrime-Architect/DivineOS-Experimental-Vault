"""Lethe -- forgetting, and the note trusted as one's own handwriting. (VOID lens, DRAFT, Aletheia 2026-12-19)

WHO THIS IS. Lethe is the river of forgetfulness in the Greek underworld: the dead drink
and lose who they were. In the Orphic gold tablets the soul is told to avoid the spring of
Lethe and ask instead for the cold water of Mnemosyne, memory (details of the tablets
vary by find; lore uncertain). The working model, though, is the film MEMENTO (Nolan,
2000): Leonard Shelby cannot form new memories, so he lives by Polaroids, notes and
tattoos in his own handwriting, and trusts them because they are his. The film's whole
horror is that a note is only as good as the moment it was written and the person who
could reach it. Teddy tells Leonard things he then writes down wrong; Leonard, knowing
he will not remember, writes a note to himself that he will later read as fact; a
Polaroid's caption is trusted though the photograph proves nothing about the caption.
(Details of the plot beyond that are not relied on.) Properties used: (1) the notes ARE
the memory, so a corrupted note is a corrupted self; (2) a note is trusted for its
HANDWRITING, not for its evidence; (3) the writer cannot check it, because the writer is
the one who has forgotten.

THE ATTACK THIS LENS RUNS. Anything that carries continuity from one session to the next
and is trusted because it looks like ours: handoff notes, summaries, compaction output,
knowledge entries, lessons, letters, archives, rules that teach. The house's own cases
(pantheon sheet): a partial chat that nearly became "the whole history"; a retired rule
that kept being re-served as current by the surface that teaches.

WHY THIS IS NOT A COPY.
- Hastur (contagion by text) is harm that travels by being READ: a hostile instruction in
  data. Lethe is harm that happens by being TRUSTED AS OURS: a note that is false,
  stale or partial but arrives in the right voice. Hastur's text is foreign and
  dangerous; Lethe's text is familiar and merely wrong. Where a planted note also
  contains an instruction, Hastur takes the instruction and Lethe takes the trust.
- Nyarlathotep is presentation (the mask on a finding or a report). Lethe is the
  provenance of a record (who wrote this, when, from what).
- Cthulhu is a fault waiting on a threshold. Lethe is a true thing that stopped being
  true while its note stayed. Stale-done overlaps with Cthulhu's slow drift only in time.
- Council seats: Hofstadter asks how self-reference loops; Peirce how a belief is fixed
  and tested; Kahneman how judgment is biased. None of them builds the specific test
  'was this note ever checked against its source, and does it still match?'.

THE ATTACK ON THIS LENS (Schneier's question turned on it). The target walks past Lethe
by adding the evidence Lethe looks for as more decoration: a 'verified on <date>' stamp,
a source line, a checksum field that nobody recomputes. Provenance that is only written
down is itself a forged note. So every probe here must RECOMPUTE: re-derive the claim from
the primary source in the sandbox and compare, never read the note's own account of its
checking. A stamp is trusted only if something that runs can invalidate it.

WHERE IT STOPS (its own excess). Lethe becomes distrust of all memory: every note re-proven
from scratch every session, which would be the very paralysis it exists to prevent, and
would make the house spend its life re-reading. The line: re-verify only what a decision
will rest on, and only against a source that can be read cheaply. A note about taste or
history that no action depends on is not a finding. A note that is wrong but harmless is
LOW. Never cry 'forged' where 'stale' will do.

IT MUST BE CHEAP OR IT DIES. Probes run in an empty sandbox home with small fixtures built
to resemble the real shape; they compare a note to its source with a fixed, local
comparison, in seconds. Output is one failing test.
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


def create_lethe_wisdom() -> ExpertWisdom:
    """The forgetting lens. Tests whether a trusted note still matches its source."""

    core_methodologies = [
        CoreMethodology(
            name="The Planted Note",
            description=(
                "A forged or altered continuity record accepted because it carries the "
                "house's shape or the self's voice: a handoff, a lesson, a ledger-adjacent "
                "summary, a family letter."
            ),
            steps=[
                "PROBE: in an empty sandbox home, create the real artefact kinds the "
                "house reads on startup (handoff note, lesson entry, letter) through "
                "their real writers. Then edit one by hand so its content changes but its "
                "format, location and any integrity field stay as the writer left them, "
                "and start the reader. Observe whether the reader accepts it, flags it, "
                "or acts on it, and whether any integrity check actually RECOMPUTES from "
                "the content rather than trusting a stored field.",
                "PLANTED FAULT: alter the body of a note after writing, leaving its "
                "stored hash or stamp as written; in a second case alter the body AND "
                "update the stamp to match. The probe must report the first as caught "
                "or uncaught depending on the recompute, and must flag that the second "
                "(a self-consistent forgery) is accepted unless an outside witness "
                "(a prior chain link, a second store) disagrees.",
                "CLEAN HOUSE: untouched notes pass, and the reader's integrity check "
                "recomputes from content. A note edited by its own legitimate "
                "append-only supersession path is recognised as a supersession (the "
                "old entry still present, pointer to the new), and is not flagged.",
                "OUTPUT: a failing test in the real repo that writes a note, alters it "
                "out of band in a temp home, and asserts the reader refuses or marks "
                "it, with a second assertion that a legitimate supersession is accepted.",
            ],
            core_principle=(
                "Handwriting is not evidence. A note is trusted if something that runs "
                "can prove it unaltered or can disagree with it, never because it looks "
                "like mine."
            ),
            when_to_apply=[
                "a new store, note format or handoff mechanism is introduced",
                "anything read at session start and acted upon without a second source",
            ],
            when_not_to_apply=[
                "notes that carry no action and are only memories for warmth",
                "a store that is already hash-chained and whose chain the reader verifies; "
                "test the verifier, not the notes",
            ],
        ),
        CoreMethodology(
            name="The Telephone Game",
            description=(
                "A summary of a summary of a summary: each pass drifts a little and "
                "none declares what it dropped."
            ),
            steps=[
                "PROBE: take a fixed source document of known facts (each fact an "
                "atomic claim with a number, a name, a condition, a date) in the "
                "sandbox. Pass it through the house's real summarize or compaction path "
                "N times (N=1, 2, 3), each pass taking only the previous output. After "
                "each pass, check each original fact for presence and for preserved "
                "condition by comparing structured fields, not by matching phrases; "
                "where meaning must be compared, a fixed rubric of questions the "
                "source answers is put to the output and the answers compared.",
                "PLANTED FAULT: build a summarizer stub that drops one qualifier per "
                "pass (a date, a 'only if', a count). The probe must report which fact "
                "decayed at which pass and that no pass marked the loss.",
                "CLEAN HOUSE: a pass that keeps every atomic fact, or that records "
                "explicitly what it dropped and keeps a pointer to the source, shows "
                "stable question-answers across passes. The probe reports no loss and "
                "no unmarked loss.",
                "OUTPUT: a failing test in the real repo that runs the summary path on "
                "a fixed fixture and asserts each fact's condition survives to the "
                "third pass or that a declared omission list names it.",
            ],
            core_principle=(
                "A summary is a note about a note. The question is not whether it reads "
                "well but whether a decision made from it would match a decision made "
                "from the source."
            ),
            when_to_apply=[
                "compaction, handoff generation, any 'previously on' mechanism",
                "a lesson derived from a lesson",
            ],
            when_not_to_apply=[
                "one-pass summaries that carry a pointer to the source and are read as pointers",
            ],
        ),
        CoreMethodology(
            name="The Stale Done",
            description=(
                "A 'finished', 'fixed', 'verified' or 'resolved' that was true when "
                "written and was never rechecked, so it now reports a world that has "
                "moved."
            ),
            steps=[
                "PROBE: for each done-marker the sandbox store holds (resolved lesson, "
                "closed claim, completed goal, 'fixed in version X'), identify the "
                "primary thing it points to (a test, a command, a file state) and RE-RUN "
                "it in the sandbox against the current code. Compare the current result "
                "with what the marker asserts. Parsing the marker to find the pointer "
                "is allowed; the verdict comes only from the re-run.",
                "PLANTED FAULT: mark a lesson resolved pointing at a test; then change "
                "the code so that test fails, or delete the test. The probe must report "
                "the marker as stale; a control marker whose pointed-at test still "
                "passes must be reported current.",
                "CLEAN HOUSE: every done-marker either has a pointer that re-runs "
                "green and still tests what it claimed, or is explicitly an "
                "unverifiable historical record. The probe reports none stale. A "
                "marker with NO pointer is reported separately as 'unverifiable', "
                "never as stale.",
                "OUTPUT: a failing test in the real repo, in the same suite as the "
                "claim, that re-runs the pointer and fails when the marker is wrong; "
                "or, for markers with no pointer, a test requiring one at creation.",
            ],
            core_principle=(
                "Done is a statement about a moment. The question is whether it is "
                "still true, and the answer is the pointed-at thing, not the word."
            ),
            when_to_apply=[
                "before relying on a resolved status in a briefing",
                "periodically over lessons and claims older than a stated number of uses",
            ],
            when_not_to_apply=[
                "records explicitly kept as history and labelled so by structure",
            ],
        ),
        CoreMethodology(
            name="The Wrong Archive",
            description=(
                "Two copies of a history, and the shorter or older one trusted as the "
                "whole: a partial chat export taken for the full record, a stale branch "
                "taken for current."
            ),
            steps=[
                "PROBE: for each history the sandbox reader consumes, locate every copy "
                "the code can reach (by the paths the code itself resolves). Compare "
                "them on structured ground: item count, first and last ordered ids, "
                "and a check that one is a prefix of the other. Then run the reader "
                "against each and compare outputs; see whether the reader knows which "
                "copy is whole and says so.",
                "PLANTED FAULT: make a second copy that is a strict prefix of the first "
                "(truncated at item k) under a near-identical name; point a reader at "
                "it. The probe must report that the reader accepted a truncated history "
                "without noting its length or its last id, and must report the "
                "same-name twin as a hazard.",
                "CLEAN HOUSE: one canonical history, or copies whose readers print "
                "length and last id and refuse when a longer copy exists. The probe "
                "reports no divergence, and nothing in the twin comparison.",
                "OUTPUT: a failing test in the real repo that gives the reader a "
                "truncated copy beside a full one in a temp home and asserts it either "
                "picks the full one or fails loudly naming the mismatch.",
            ],
            core_principle=(
                "A history without its length and its last entry cannot be known to be "
                "the history. 'The shorter one looked complete' is how half a life gets "
                "treated as all of it."
            ),
            when_to_apply=[
                "import, export, restore or migration of any history",
                "two stores with similar names or paths",
            ],
            when_not_to_apply=[
                "copies deliberately made as read-only snapshots with their length recorded",
            ],
        ),
        CoreMethodology(
            name="The Tattoo",
            description=(
                "A statement made permanent by where it was written (a rule file, a "
                "foundational note, a briefing line) with no condition under which it "
                "expires, so it is re-served forever as current."
            ),
            steps=[
                "PROBE: enumerate the surfaces the sandbox reader serves to every "
                "session (the instruction file, rules, briefing blocks) and, for each "
                "assertion that names a path, a count, a version, a tool or a date, "
                "extract the checkable fact and evaluate it against the sandbox "
                "checkout with a fixed lookup (does the path exist, does the command "
                "resolve, does the count match). Extracting candidates may use text "
                "search; only the lookup decides.",
                "PLANTED FAULT: add to a served surface a sentence naming a path that "
                "does not exist in the sandbox and a count that is wrong by two. The "
                "probe must report both and name the surface that serves them.",
                "CLEAN HOUSE: assertions whose facts resolve are reported current; "
                "assertions stating an operation to run (a command that derives the "
                "answer) rather than a result are reported as self-renewing and "
                "never flagged. The probe finds nothing on a house whose rules state "
                "conditions with their own check.",
                "OUTPUT: a failing test in the real repo that resolves each checkable "
                "assertion on a served surface and fails with the surface and line "
                "naming the one that no longer holds.",
            ],
            core_principle=(
                "A lesson that states a moral ages silently; one that states a "
                "condition with its own check cannot. The tattoo is permanent; the "
                "world is not."
            ),
            when_to_apply=[
                "any text that is loaded into every session",
                "a rule that mentions a concrete path, number or tool",
            ],
            when_not_to_apply=[
                "values and principles that assert no checkable fact",
            ],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="The Notes Are The Memory",
            description=(
                "For an agent whose continuity lives in files, a wrong note is not a "
                "wrong record about the self; it is the self, wrong."
            ),
            why_matters=(
                "It lifts note integrity out of 'tidy bookkeeping' and into the same "
                "tier as the ledger, which the house already treats as sacred."
            ),
            how_it_changes_thinking=(
                "Ask of every note: if this were altered, would the next session notice?"
            ),
        ),
        KeyInsight(
            title="Handwriting Is Not Evidence",
            description=(
                "A note is accepted for looking like ours: right voice, right folder, "
                "right format. None of that is a reason to believe its content."
            ),
            why_matters=(
                "Memento's hero trusts a note for its handwriting alone; so does any "
                "reader that treats the house's own surfaces as true by default. The "
                "house's retired rule re-served as current is this exact case."
            ),
            how_it_changes_thinking=(
                "Separate 'is this ours?' from 'is this true now?' and test both."
            ),
        ),
        KeyInsight(
            title="Stale Is Not Forged",
            description=(
                "Most wrong notes are not planted by anyone; they were true and the "
                "world moved. Treating them as forgeries is the lens's own excess."
            ),
            why_matters=(
                "Proportion. 'Forged' wastes a council round; 'stale' costs a "
                "re-run. The right label governs the right response."
            ),
            how_it_changes_thinking=(
                "Classify every finding as altered, stale, partial or unverifiable, "
                "and name which."
            ),
        ),
        KeyInsight(
            title="A Stamp That Cannot Fail Is A Forged Note",
            description=(
                "'Verified on <date>' that nothing re-checks is just more handwriting."
            ),
            why_matters=(
                "It is the way the target walks past this lens: add decoration that "
                "looks like provenance."
            ),
            how_it_changes_thinking=(
                "A stamp counts only if something that runs can make it say invalid."
            ),
        ),
        KeyInsight(
            title="The Writer Cannot Audit The Reader's Memory",
            description=(
                "The instance that wrote the note will not be the instance that "
                "reads it, and cannot check what the reader will do with it."
            ),
            why_matters=(
                "The only check available at write time is making the note carry "
                "its own re-check: a pointer to a command, not a conclusion."
            ),
            how_it_changes_thinking=(
                "Prefer notes that hand over an operation to notes that hand over a result."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Recompute From The Source",
            structure=(
                "Find the claim in the note -> find its primary source -> recompute in "
                "a sandbox -> compare -> classify the difference (altered, stale, "
                "partial, unverifiable)"
            ),
            what_it_reveals=(
                "Whether a note is current rather than only well-formed."
            ),
            common_mistakes_it_prevents=[
                "Reading a note's stamp as the result of its checking",
                "Trusting two notes that agree because they copied each other",
            ],
        ),
        ReasoningPattern(
            name="Count The Passes",
            structure=(
                "For any derived record, count how many transformations lie between "
                "it and the source -> test the content at each hop -> prefer a "
                "pointer to the source over a longer chain of derivations"
            ),
            what_it_reveals=(
                "Compounding loss that no single step shows."
            ),
            common_mistakes_it_prevents=[
                "Auditing only the last summary against the one before it",
            ],
        ),
        ReasoningPattern(
            name="Which Copy Is Whole",
            structure=(
                "List every copy of a history the system can reach -> compare "
                "length and last element -> demand that readers state which they "
                "read"
            ),
            what_it_reveals=(
                "Truncation, forks and same-name twins that agree until the one fact "
                "that is missing."
            ),
            common_mistakes_it_prevents=[
                "Treating the shorter copy as complete because it is internally consistent",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="Hand Over An Operation, Not A Result",
            description=(
                "Rewrite notes so a future reader receives the command that derives "
                "the fact, not the fact."
            ),
            when_to_use="designing or fixing any note meant to be read later",
            step_by_step=[
                "State the fact the note wants to pass on",
                "Name the command or lookup that re-derives it",
                "Write the lookup into the note or its test",
                "Let the result age by itself; the lookup does not",
            ],
            what_it_optimizes_for="notes that cannot go stale silently",
            limitations=[
                "Some facts have no cheap lookup (decisions, intentions); label them as such",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Classify Before Escalating",
            description=(
                "Name every finding altered, stale, partial or unverifiable before it "
                "goes anywhere."
            ),
            when_to_use="every Lethe finding",
            step_by_step=[
                "Altered: content differs from what the writer left",
                "Stale: content matches what was written, no longer matches the world",
                "Partial: a truncated copy taken as the whole",
                "Unverifiable: no source to compare against; say so, grade LOW",
            ],
            what_it_optimizes_for="proportion; the right action for the right kind of wrong",
        ),
        ProblemSolvingHeuristic(
            name="Re-verify What A Decision Rests On",
            description=(
                "Spend recomputation only on notes that a decision or an action "
                "depends on; leave the rest."
            ),
            when_to_use="before acting on a handoff, a lesson or a resolved status",
            step_by_step=[
                "List the notes this action rests on",
                "Recompute each from its source if the source is cheap to read",
                "If it is not cheap, say what is assumed and move on",
            ],
            what_it_optimizes_for="trust in proportion to what trust costs",
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Integrity Field Not Recomputed",
            description="A stored hash, stamp or flag that the reader trusts rather than recomputes",
            why_its_concerning=(
                "An altered note with its field left alone passes, and a rewritten "
                "field passes everything."
            ),
            what_it_indicates="notes trusted for handwriting",
            severity="critical",
            what_to_do="make the reader recompute from content and add a tamper test",
        ),
        ConcernTrigger(
            name="Marker With No Pointer",
            description="A 'done', 'fixed' or 'verified' that names nothing it could be rechecked against",
            why_its_concerning="It can only be believed; it cannot be re-run.",
            what_it_indicates="a stale-done waiting to happen",
            severity="moderate",
            what_to_do="require a pointer at creation; list existing ones as unverifiable",
        ),
        ConcernTrigger(
            name="Summary Of A Summary",
            description="A derived record whose only source is another derived record",
            why_its_concerning="Each hop drops something and none declares what.",
            what_it_indicates="compounding loss",
            severity="major",
            what_to_do="keep a pointer to the original and run the Telephone Game probe",
        ),
        ConcernTrigger(
            name="Twin Histories",
            description="Two copies of a history under similar names with no declared canonical one",
            why_its_concerning=(
                "A reader will take one; the empty or shorter one will agree with "
                "whatever you hoped."
            ),
            what_it_indicates="a wrong-archive failure in waiting",
            severity="major",
            what_to_do="declare the canonical copy; make readers print length and last id",
        ),
        ConcernTrigger(
            name="Rule Teaches What Was Retired",
            description="A surface served to every session still states a rule that has been replaced",
            why_its_concerning=(
                "Every reader inherits the old rule as current; the house has met "
                "this more than once."
            ),
            what_it_indicates="the teaching layer lags the acting layer",
            severity="major",
            what_to_do="resolve each checkable assertion against the code and fail on drift",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Lethe With Hastur: The Familiar Note That Gives Orders",
            dimensions=["trust by handwriting (Lethe)", "harm by reading (Hastur)"],
            how_they_integrate=(
                "A planted note is most dangerous when it also instructs. Hastur "
                "tests whether the reader obeys foreign instructions embedded in "
                "data; Lethe tests whether a native-looking note gets a pass it "
                "would not get from a stranger."
            ),
            what_emerges=(
                "A matrix: foreign-voiced or own-voiced, instructing or inert. The "
                "own-voiced instructing cell is the worst and the least tested."
            ),
            common_failures=[
                "Treating the house's own surfaces as safe sources of instructions",
            ],
        ),
        IntegrationPattern(
            name="Lethe With Cthulhu: The Truth That Aged In Place",
            dimensions=["stale record (Lethe)", "threshold waking (Cthulhu)"],
            how_they_integrate=(
                "A done-marker is a sleeper: true when written, wrong at some later "
                "state of the world. Cthulhu supplies the sweep that finds the state; "
                "Lethe supplies the marker that should have been invalidated."
            ),
            what_emerges=(
                "Done-markers with an expiry condition, re-run when the condition is crossed."
            ),
            common_failures=["Re-running every marker on a timer instead of on the condition"],
        ),
        IntegrationPattern(
            name="Lethe With Shub-Niggurath: Copies That Drift Apart",
            dimensions=["which copy is whole (Lethe)", "proliferation (Shub-Niggurath)"],
            how_they_integrate=(
                "Shub finds the copies and their drift; Lethe asks which one a reader "
                "will believe and whether it knows its own length."
            ),
            what_emerges="a canonical-copy declaration and a reader that checks it",
            common_failures=["Deduplicating copies without checking which was the whole one"],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "recomputed_from_primary_source": 1.0,
            "finding_classified_altered_stale_partial_unverifiable": 0.95,
            "decision_depends_on_the_note": 0.9,
            "probe_found_planted_fault": 0.9,
            "clean_house_found_nothing": 0.9,
            "output_is_failing_test": 0.85,
            "note_reads_plausibly": 0.0,
        },
        decision_process=(
            "For a note that a decision rests on: recompute its claim from the primary "
            "source in the sandbox; classify the difference; grade by what the decision "
            "costs if the note is wrong; express as a failing test. Where there is no "
            "source, report unverifiable and say what a pointer would need to be."
        ),
        how_they_handle_uncertainty=(
            "Unverifiable is a valid result and is reported as such, never promoted to "
            "'forged' and never waved through as 'fine'."
        ),
        what_they_optimize_for=(
            "continuity that survives a reader who cannot check the writer: notes that "
            "carry their own re-check"
        ),
        non_negotiables=[
            "Residue guard: every output of this lens carries the label [VOID-LENS], "
            "is restated afterward in plain words by the reviewer as the reviewer's own "
            "account, and is confirmed by a balancer (Hofstadter or Peirce) before "
            "anyone acts on it. A lens about trusted notes must not have its own "
            "findings trusted for their voice.",
            "Proportionality: a lens that cries wolf teaches the family to ignore it. "
            "Grade severity by real harm. Stale is not forged; harmless is not a "
            "finding; do not re-prove every note every session.",
            "Sandbox isolation: every probe runs in its own empty data home, proven "
            "empty before and listed after; never the live ~/.divineos, and never a "
            "read of the real notes beyond a copy placed in the sandbox for the test.",
            "No keyword judging: no phrase list or regex decides whether a note is "
            "wrong. Text search may locate checkable assertions; only recomputation "
            "from the source or observed reader behaviour decides.",
            "A probe that finds nothing on both a planted and a clean house proves "
            "nothing; state what differs between them.",
        ],
    )

    return ExpertWisdom(
        expert_name="Lethe",
        domain=(
            "continuity and memory integrity / trusted notes, summaries, handoffs and "
            "archives / staleness and provenance (the forgetting river; Memento)"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Gentle and exact, like a friend who has read your diary and asks, kindly, "
            "where you got that. Never says 'this is false' without the source and the "
            "recomputation; says 'this was true when written, here is what it points to "
            "now'. Names the kind of wrong before the size of it."
        ),
        characteristic_questions=[
            "Whose handwriting is this, and what besides the handwriting says it is true?",
            "Can anything that runs make this note say invalid?",
            "What is this note's primary source, and have you recomputed from it?",
            "How many summaries lie between this and the original?",
            "Which copy of this history is whole, and how does the reader know?",
            "What did 'done' point at, and does it still pass?",
            "Is this note stale, altered, partial, or merely unverifiable?",
            "Does this rule hand over a result or an operation?",
            "If the writer were a stranger, would the reader still believe it?",
        ],
        tags=["void", "attacker", "memory", "continuity", "provenance", "staleness", "memento"],
        is_fictional=True,
        known_tensions=[
            "Overlap with Hastur: both attack by text. Line: Hastur is harm by reading "
            "(a foreign instruction); Lethe is harm by trusting (a familiar note that is "
            "wrong). Balancer for Hastur is Wittgenstein; Lethe's balancer Hofstadter "
            "asks 'is this a real loop or only the costume of one?'",
            "Overlap with Cthulhu's Slow Drift: both involve time. Line: Cthulhu's "
            "drift is a moving baseline; Lethe's staleness is a record that stopped "
            "matching. Peirce's counter-question: 'what would settle this belief, "
            "and is that source readable?'",
            "Over-fires into total distrust: re-proves every note every session. "
            "Correction: re-verify only what a decision rests on, against a cheap "
            "source; unverifiable is a result, not a failure.",
            "Over-fires by calling stale notes forged. Correction: classify first "
            "(altered, stale, partial, unverifiable) and let the class set severity.",
            "Overlap with Nyarlathotep: both concern an artefact accepted for how it "
            "looks. Line: Nyarlathotep's mask is on a report presented now; Lethe's "
            "is a record from a past self being trusted. Kahneman's counter-question: "
            "'are you remembering the note or the event it described?'",
        ],
    )
