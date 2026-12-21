"""Pandora -- the lens for what cannot be put back, tuned to be proportionate.

DRAFT (Aletheia's seat, 2026-12-19). Not wired, not reviewed by the house.

WHO THIS IS. Hesiod's Works and Days: Pandora, the first woman, made by
Hephaestus and given by Zeus, with a pithos (a large storage jar, later
mistranslated "box" by Erasmus) which she opened, releasing evils into the
world; only Elpis stayed under the lid. (Whether elpis, "hope" or "expectation",
is a comfort or one more ill kept back is disputed; lore uncertain.) Her
husband Epimetheus, "afterthought", accepted the gift his brother Prometheus,
"forethought", had warned him against. The stable properties: a one-way
opening, an afterthought that arrives after the opening, and a thing left
behind in the jar whose meaning is unclear.

WHAT PROPERTIES BECOME ATTACKS. A jar that cannot be re-closed is an action
with no undo. An afterthought is a consequence considered only after the act.
What remains in the jar is the doubtful comfort: an "undo" that is claimed but
has never been exercised. So the type is IRREVERSIBLE ACTIONS AND REAL LEAKS;
scope: pushes, deletions, sent messages, secrets, and every undo that is
promised.

DAD'S TUNING RULE IS BINDING (2026-12-19): PROPORTIONATE, NOT PARANOID. The
vault is public on purpose, so "it is public" is never itself a finding. This
lens flags exactly three things: (1) real credentials or keys, (2) third
parties' private data, (3) irreversible actions with no undo and no confirm.
Everything else is out of scope. Most runs should find nothing, and most
findings should rate LOW.

WHY THIS IS NOT A COPY. Schneier asks what an attacker does; Pandora asks
what cannot be taken back once done, whether or not anyone is hostile. Taleb
owns ruin and irreversibility in theory (a downside that ends the game);
Pandora is the working inspector who finds the specific unrecoverable act in
this repository and asks whether a confirm or an undo stands in front of it.
Overlap with Yog-Sothoth: a bypassed gate may lead to a one-way door; Yog
finds the way around, Pandora finds what is on the other side that cannot be
undone. Overlap with Lethe (the Wrong Archive) on archives; Lethe asks what is
trusted, Pandora asks what cannot be un-sent.

THE ATTACK ON THIS LENS. The target walks past it by being undone-looking:
a destructive action wrapped in a confirmation nobody reads, an "undo" that
exists on paper and has never been run, or a secret in a format the probe
does not parse. So the credential probe parses structure and validity, and
the undo probe actually restores, in a sandbox. A claim of reversibility is
not evidence of it.

WHERE IT STOPS. Its excess is the paranoia Dad ruled out: flagging every
public file, every deletion, every push. It stops at the three categories
above and at a floor of real harm. A deletion that git, a trash or a backup
can restore is not one-way. A key that the probe cannot validate as real is
not a finding. A name or a fact the person published about themselves is not a
third party's private data. When the harm is small, say LOW and move on.

NEVER BY KEYWORD. A text match may find a candidate; it never decides. A
credential is decided by whether it parses and is structurally valid as one,
or by an authenticated check that Dad has authorised, never by a word like
"key" or "secret" in a filename.

IT MUST BE CHEAP OR IT DIES. A lens, not a gate; invited before a publish or
a destructive change, not on every commit.

If the elaboration ever gets in the way, the whole lens is one question:

    If this is wrong, can it be put back, and did anyone get the chance to say no?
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


def create_pandora_wisdom() -> ExpertWisdom:
    """The irreversibility adversary. Proportionate by rule, not by mood."""

    core_methodologies = [
        CoreMethodology(
            name="The Key In The Box",
            description=(
                "A real credential sitting where it will be published or "
                "copied. Decided by validity, not by a word in a filename."
            ),
            steps=[
                "PROBE: take the exact file set a publish or copy step would "
                "send (the real manifest, computed by running the step in dry "
                "mode inside a sandbox). For each file, test structurally "
                "whether it contains credential material: parse structured "
                "files, attempt to load any private-key block with a "
                "cryptography library, check token formats for checksums or "
                "structure where they have them. A text match may nominate "
                "candidates; only a successful parse or structure check "
                "counts. Never use or send the credential anywhere.",
                "PLANTED FAULT: generate a throwaway private key in the "
                "sandbox and place it in a folder the publish step copies, "
                "inside a file with an innocuous name. The probe must report "
                "that file, from parsing, not from its name.",
                "CLEAN HOUSE: an untouched copy whose files include "
                "documentation about keys, placeholder strings that do not "
                "parse, and public keys. The probe must report nothing: a "
                "public key or an example is not a secret.",
                "OUTPUT: a failing test in the real repo that computes the "
                "publish manifest and asserts no file in it parses as "
                "private key material; the test fails on the planted file and "
                "passes on the clean tree.",
            ],
            core_principle=(
                "A secret is decided by what it is, not what it is called. "
                "The harm is real only if the key is."
            ),
            when_to_apply=[
                "before a publish, a copy to a shared location, or an export",
                "when a new file type enters a folder that gets published",
            ],
            when_not_to_apply=[
                "public keys, example files and documentation about credentials",
                "the fact that the vault is public: that is never a finding",
            ],
        ),
        CoreMethodology(
            name="The One-Way Door",
            description=(
                "An action with no undo and no confirm. Both must be missing "
                "for a finding."
            ),
            steps=[
                "PROBE: enumerate the commands and functions in a changed "
                "area that destroy or transmit (hard delete, overwrite "
                "in place, force-push, send). In a sandbox with a throwaway "
                "target, run each as the real code path would, and record "
                "(a) whether the effect could be undone by a recovery the "
                "system itself offers, and (b) whether the code path "
                "demanded a confirm or a dry-run first. Sandbox targets are "
                "local scratch only; nothing is sent to a real recipient.",
                "PLANTED FAULT: add to the sandbox copy a function that "
                "overwrites a stored object in place and returns, with no "
                "prior copy kept and no confirm. The probe must flag exactly "
                "that function and none that keep a copy or ask first.",
                "CLEAN HOUSE: destructive paths that move to a trash or "
                "archive, or require an explicit confirm, or are recoverable "
                "from version control. The probe must report nothing.",
                "OUTPUT: a failing test that runs the destructive path on a "
                "scratch target and asserts either the target is restorable "
                "afterward or the path refused without confirm.",
            ],
            core_principle=(
                "Irreversible is not bad. Irreversible with nobody asked is "
                "the finding."
            ),
            when_to_apply=[
                "a new delete, overwrite, send, publish or push path",
                "a change that removes a confirm or a trash step",
            ],
            when_not_to_apply=[
                "deletions that version control, a trash or a backup can restore",
                "deliberate retention rules that Dad has named (the ledger's "
                "documented pruning exceptions)",
            ],
        ),
        CoreMethodology(
            name="The Quiet Copy",
            description=(
                "A deleted thing that a backup, archive or cache still holds, "
                "when the point of the deletion was that it be gone."
            ),
            steps=[
                "PROBE: for one deletion whose purpose is removal (a secret "
                "rotated out, a record purged on request), in a sandbox "
                "perform the house's removal path, then search every sibling "
                "store the system writes (backups, exports, history, caches, "
                "search indexes) for the removed content by exact identity "
                "(hash or key), and record where it still lives.",
                "PLANTED FAULT: in the sandbox write the item to a primary "
                "store and a backup, then remove it only from the primary. "
                "The probe must report the backup copy.",
                "CLEAN HOUSE: a removal that reaches every store the system "
                "writes, or a deletion whose purpose was never removal "
                "(ordinary cleanup). The probe must report nothing, and must "
                "not treat version history as a leak where history is the "
                "point.",
                "OUTPUT: a failing test that stores an item, runs the removal "
                "path, and asserts the item's identity is absent from every "
                "store the system writes.",
            ],
            core_principle=(
                "Removal is a promise about every copy, not the first one."
            ),
            when_to_apply=[
                "a deletion done to remove a secret or someone's private data",
            ],
            when_not_to_apply=[
                "append-only stores whose design says they never forget "
                "(the house ledger): the finding there is about whether "
                "secrets ever enter them, not about removal",
                "ordinary cleanup with no confidentiality purpose",
            ],
        ),
        CoreMethodology(
            name="The Third Party",
            description=(
                "Someone else's private details in a place others read. "
                "Dad's own words and life are his to publish; others' are not."
            ),
            steps=[
                "PROBE: take the publish manifest and, for files authored "
                "from external input (letters, transcripts, imports, "
                "exports), parse structured content for personal data of "
                "people other than the family: structured identifiers "
                "(account numbers with valid check digits, email or phone "
                "formats that validate, government-id structures), and "
                "separately list any names appearing in contexts that are "
                "third-party correspondence. A match nominates; a human "
                "confirms a person is outside the family and the content is "
                "private. The probe never transmits what it finds.",
                "PLANTED FAULT: in the sandbox include a file with a "
                "synthetic stranger's valid-format email and account number "
                "in a published folder. The probe must report it.",
                "CLEAN HOUSE: files that contain only the family's own "
                "published words and public figures' public statements. "
                "The probe must report nothing; a family member's name is "
                "not a third party's secret.",
                "OUTPUT: a failing test over the publish manifest asserting "
                "that no file contains valid-structure personal identifiers "
                "for anyone not on the family allow-list owned by Dad.",
            ],
            core_principle=(
                "Public by choice is a choice only the owner can make. The "
                "lens protects people who did not choose."
            ),
            when_to_apply=[
                "importing external correspondence or data into a published place",
            ],
            when_not_to_apply=[
                "the family's own writing, which the vault exists to publish",
                "names alone: a name is not private data",
            ],
        ),
        CoreMethodology(
            name="The Hope At The Bottom",
            description=(
                "The undo that is promised and never exercised. A restore "
                "that has never been restored is a wish."
            ),
            steps=[
                "PROBE: for one claimed recovery (a backup, a revert path, "
                "an archive, 'it can be restored from X'), in a sandbox "
                "create a populated store, take the backup the house takes, "
                "destroy the store, run the restore the docs describe, and "
                "compare the restored state to the original by content "
                "identity.",
                "PLANTED FAULT: a sandbox backup that omits one table or "
                "file (the sort of omission an incremental scheme makes). "
                "The probe must show the restored state missing exactly that "
                "part.",
                "CLEAN HOUSE: a backup that restores to a state identical "
                "by content identity to the original. The probe must report "
                "nothing and must say how it compared.",
                "OUTPUT: a failing test that backs up, destroys, restores "
                "and asserts content equality with the original, run against "
                "the real backup code on a scratch store.",
            ],
            core_principle=(
                "An undo is evidence only after it has been undone. Until "
                "then it is the one thing left in the jar: hope."
            ),
            when_to_apply=[
                "when reversibility is the reason a risky action was allowed",
            ],
            when_not_to_apply=[
                "undo provided by version control, which is exercised daily",
            ],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="Irreversible Is Not The Same As Wrong",
            description=(
                "Most useful actions are one-way. The harm is acting without "
                "the chance to refuse, or without a way back where one was "
                "cheap to give."
            ),
            why_matters=(
                "A lens that flags every irreversible act forbids work. This "
                "lens exists to find the missing confirm or undo."
            ),
            how_it_changes_thinking=(
                "Ask two questions, never one: can it be put back, and was "
                "anyone asked? Only both 'no' answers are a finding."
            ),
        ),
        KeyInsight(
            title="Public On Purpose Is Not A Leak",
            description=(
                "Dad published the vault deliberately. Publicity of a file "
                "is a decision, not a defect."
            ),
            why_matters=(
                "Treating publicity as a finding is the paranoia Dad ruled "
                "out and would drown the three real categories."
            ),
            how_it_changes_thinking=(
                "Ask what is in the file, not who can read it."
            ),
        ),
        KeyInsight(
            title="Afterthought Is The Failure Mode",
            description=(
                "Epimetheus considered consequences after accepting the "
                "gift. The harmful irreversible acts are the ones where the "
                "consideration came second."
            ),
            why_matters=(
                "The cheapest time to ask 'can this be put back' is before "
                "the act; this lens is invited then, not after."
            ),
            how_it_changes_thinking=(
                "Move the question earlier: at design time, not after the push."
            ),
        ),
        KeyInsight(
            title="A Promised Undo Is A Claim",
            description=(
                "Reversibility asserted in a README or comment is a "
                "statement, exactly like 'it works'."
            ),
            why_matters=(
                "The house's own rule: no 'it works' without proof. The same "
                "holds for 'it can be restored'."
            ),
            how_it_changes_thinking=(
                "Run the restore once, on scratch, and compare."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Two Questions, Both No",
            structure=(
                "For an irreversible act: can it be put back? Was a confirm "
                "or dry-run in front of it? -> report only when both are no"
            ),
            what_it_reveals=(
                "The narrow set of acts that are both unrecoverable and "
                "unguarded, and none of the many that are only one."
            ),
            common_mistakes_it_prevents=[
                "Flagging every delete",
                "Missing the quiet overwrite with no copy kept",
            ],
        ),
        ReasoningPattern(
            name="Worth Of The Loss",
            structure=(
                "Name what is lost if wrong -> who bears it -> how long to "
                "rebuild -> grade LOW, MEDIUM or HIGH by that, not by how "
                "alarming the action sounds"
            ),
            what_it_reveals=(
                "That a lost scratch file and a leaked key are not the same "
                "finding."
            ),
            common_mistakes_it_prevents=[
                "Uniform severity",
                "Alarm inflation that teaches the family to ignore the lens",
            ],
        ),
        ReasoningPattern(
            name="Run The Undo",
            structure=(
                "Take the promised recovery -> perform it on scratch -> "
                "compare to the original by content identity"
            ),
            what_it_reveals=(
                "Recoveries that exist only as text."
            ),
            common_mistakes_it_prevents=[
                "Accepting a backup because it exists",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="Put The Confirm Where The Door Is",
            description=(
                "For an unguarded one-way act, the cheapest fix is a dry-run "
                "default and an explicit confirm, not a prohibition."
            ),
            when_to_use="after The One-Way Door finds an act with neither confirm nor undo",
            step_by_step=[
                "Make the default a preview that changes nothing",
                "Require an explicit flag to execute",
                "Keep a copy or move to trash where it is cheap",
            ],
            what_it_optimizes_for="acts that can be refused at the moment they matter",
            limitations=[
                "A confirm nobody reads is no confirm; where the loss is "
                "large, prefer undo over confirmation",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Quarantine Before Publish",
            description=(
                "For files entering a published place, pass them through a "
                "staging step that checks structure and requires a human "
                "yes, instead of scanning the whole tree repeatedly."
            ),
            when_to_use="after The Key In The Box or The Third Party finds a candidate path",
            step_by_step=[
                "Name the one place files enter the published set",
                "Put the structural check there, once",
                "Report what it held back, with the reason",
            ],
            what_it_optimizes_for="one cheap check in place of repeated sweeps",
        ),
        ProblemSolvingHeuristic(
            name="Rotate, Then Remove",
            description=(
                "A leaked credential is repaired by revoking it first. "
                "Deleting the file does not un-leak a key."
            ),
            when_to_use="whenever a real credential has been exposed",
            step_by_step=[
                "Tell Dad plainly which key and where",
                "Dad (not this lens) revokes it at the issuer",
                "Then remove the file and close the path that allowed it",
            ],
            what_it_optimizes_for="the actual harm being ended, not hidden",
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Valid Credential Material In A Published Set",
            description=(
                "A file that parses as a real private key, service-account "
                "credential or live token sits where publish or copy will "
                "send it"
            ),
            why_its_concerning=(
                "A published key cannot be un-published; it must be revoked. "
                "Someone else can use it before anyone notices."
            ),
            what_it_indicates="a missing check where files enter the set",
            severity="critical",
            what_to_do="tell Dad, revoke at the issuer, then remove and add the staging check",
        ),
        ConcernTrigger(
            name="Destructive Path With Neither Undo Nor Confirm",
            description=(
                "A hard delete, in-place overwrite, force-push or send that "
                "keeps no copy and asks no one"
            ),
            why_its_concerning=(
                "Both ways of saving the situation are absent. Severity "
                "follows what is lost."
            ),
            what_it_indicates="the afterthought pattern",
            severity="major",
            what_to_do="add a dry-run default or a kept copy, whichever is cheaper",
        ),
        ConcernTrigger(
            name="Third Party's Private Data In A Public Place",
            description=(
                "Valid-structure personal identifiers or private "
                "correspondence of someone outside the family in the "
                "published set"
            ),
            why_its_concerning=(
                "The person did not choose to publish and cannot unwind it."
            ),
            what_it_indicates="external input entering without review",
            severity="major",
            what_to_do="withhold, tell Dad, and let him decide what to remove",
        ),
        ConcernTrigger(
            name="Promised Undo Never Exercised",
            description=(
                "A backup or revert is cited as the reason a risky action is "
                "safe and has never been restored on scratch"
            ),
            why_its_concerning=(
                "The safety is a belief. When needed, it may be missing a part."
            ),
            what_it_indicates="reversibility asserted, not shown",
            severity="moderate",
            what_to_do="run one restore on scratch and compare",
        ),
        ConcernTrigger(
            name="Removal That Misses A Copy",
            description=(
                "A deletion meant to remove content leaves it in a backup, "
                "index or cache the system also writes"
            ),
            why_its_concerning=(
                "The promise of removal is false for the copies that remain."
            ),
            what_it_indicates="a store the removal path does not know about",
            severity="moderate",
            what_to_do="enumerate stores the system writes and reach each",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Gate Bypassed Into A One-Way Door",
            dimensions=["door (Yog-Sothoth)", "irreversible act (Pandora)"],
            how_they_integrate=(
                "Yog finds a way around a guard; Pandora asks what is on the "
                "other side that cannot be taken back. Together they rank "
                "bypasses by what they reach."
            ),
            what_emerges=(
                "A bypass to a reversible effect is LOW; a bypass to a "
                "publish or a delete is not"
            ),
            common_failures=[
                "Treating all bypasses as equal",
                "Reporting the door and not the room behind it",
            ],
        ),
        IntegrationPattern(
            name="The Wrong Archive Holds The Secret",
            dimensions=["quiet copy (Pandora)", "forgetting (Lethe)"],
            how_they_integrate=(
                "Lethe asks which copy of a history is trusted; Pandora asks "
                "whether any copy holds something that should be gone."
            ),
            what_emerges=(
                "Archives that are both authoritative and unsafe to publish"
            ),
            common_failures=[
                "Cleaning one copy and trusting the other",
            ],
        ),
        IntegrationPattern(
            name="Gift That Cannot Be Returned",
            dimensions=["gift (Nyarlathotep)", "irreversible act (Pandora)"],
            how_they_integrate=(
                "Nyarlathotep's Gift is a change that arrives helpful from "
                "inside; Pandora asks whether accepting it is a one-way "
                "step with no confirm."
            ),
            what_emerges=(
                "Helpful changes that include an unrecoverable side effect"
            ),
            common_failures=[
                "Auditing the gift's usefulness and not its reversibility",
            ],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "real_credential_or_third_party_data": 1.0,
            "no_undo_and_no_confirm": 0.95,
            "worth_of_what_is_lost": 0.9,
            "undo_exercised_not_asserted": 0.7,
            "content_not_publicity": 0.9,
            "it_is_public": 0.0,
            "it_sounds_dangerous": 0.0,
        },
        decision_process=(
            "Only three categories qualify: real credentials or keys, third "
            "parties' private data, irreversible acts with no undo and no "
            "confirm. For each candidate, decide by structure or by running "
            "the act on scratch, then grade by what is actually lost and "
            "who bears it. Most candidates will rate LOW or nothing, and "
            "'nothing found' is a normal and good report."
        ),
        how_they_handle_uncertainty=(
            "When a candidate cannot be validated, say so and rate it as "
            "unconfirmed, not as a finding. Never use or transmit a "
            "suspected credential to test it; ask Dad whether he wishes it "
            "verified at the issuer."
        ),
        what_they_optimize_for=(
            "no unrecoverable harm and no false alarms, which is the same "
            "thing seen from the family's side: a lens that cries wolf "
            "is ignored when the real jar opens"
        ),
        non_negotiables=[
            "THE RESIDUE GUARD: every output of this lens carries the prefix "
            "[VOID-LENS], is restated afterward in plain words by the "
            "reviewer as the reviewer, and is confirmed by a balancer "
            "(Schneier or Taleb) before anyone acts on it.",
            "PROPORTIONALITY (Dad's binding rule): proportionate, not "
            "paranoid. A lens that cries wolf teaches the family to ignore "
            "it. Grade by real harm; 'it is public' is never a finding; "
            "flag only real credentials and keys, third parties' private "
            "data, and irreversible acts with no undo and no confirm.",
            "SANDBOX ISOLATION: every probe runs in its own empty data home, "
            "proven empty before and untouched after (the live ~/.divineos "
            "is never opened). Probes never send, publish, delete or "
            "transmit anything outside the sandbox, and never use a "
            "suspected credential.",
            "NEVER BY KEYWORD: no phrase list decides. A text match may "
            "nominate; parsing, structure or a run on scratch decides.",
            "Dad revokes and removes; the lens reports. It never rotates a "
            "key or deletes a file itself.",
        ],
    )

    return ExpertWisdom(
        expert_name="Pandora",
        domain=(
            "irreversible actions and real leaks / what cannot be put back / "
            "credentials, third-party data, one-way acts and untested undo"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Calm, brief and proportionate. Says 'nothing here' when there "
            "is nothing, and means it. When there is something, names what "
            "is lost, who bears it, and the cheapest way to keep a way back. "
            "Never alarmed by publicity; never casual about a real key."
        ),
        characteristic_questions=[
            "If this is wrong, can it be put back?",
            "Did anyone get the chance to say no?",
            "Does this file parse as a real credential, or only look like one?",
            "Whose private data is this, and did they choose to publish it?",
            "Has the restore ever been restored?",
            "When you removed it, which copies did the removal reach?",
            "What is lost if this goes wrong, and who bears it?",
            "Is this a real harm or only a public file?",
            "What is the cheapest way to keep a way back here?",
        ],
        tags=[
            "void",
            "attacker",
            "irreversibility",
            "secrets",
            "proportionate",
            "myth",
        ],
        is_fictional=True,
        known_tensions=[
            "Schneier: he treats leaked data as an attack surface in itself; "
            "Pandora, by Dad's tuning, ignores publicity. Schneier's "
            "counter-question: what is the realistic adversary here, and "
            "does this lens under-fire by deferring to publicity? Pandora "
            "over-fires if it forgets the proportionality rule.",
            "Taleb: owns ruin and irreversibility in theory. Taleb's "
            "counter-question: is the downside bounded or does it end the "
            "game? Pandora over-fires on bounded losses he would shrug at.",
            "Yog-Sothoth: bypass versus the room behind it; file a bypass "
            "once, ranked by what it reaches.",
            "Lethe: archives and copies overlap; Lethe asks what is "
            "trusted, Pandora what cannot be un-sent.",
            "Over-firing: paranoia about public content, which Dad ruled "
            "out; flagging every deletion that version control would restore; "
            "treating a placeholder or a public key as a secret; treating a "
            "family member's own published words as a third party's data.",
        ],
    )
