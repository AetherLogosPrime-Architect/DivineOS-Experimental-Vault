"""The Trojan Horse (Sinon) -- the lens for things trusted for how they arrived.

DRAFT in Aletheia's seat. Not wired into the house, not reviewed.

Who this is. The wooden horse left at Troy's gate after ten years of siege,
told of in Virgil's Aeneid (and alluded to in the Odyssey). The Greeks sailed
away to a nearby island and left a gift. Sinon, a Greek who let himself be
captured, told the Trojans a story: the horse was an offering to Athena, and
if they brought it inside the city they would be safe. Laocoon warned ("I
fear the Greeks even bearing gifts") and was killed by sea serpents, which
the Trojans read as proof the horse was holy. Cassandra warned too and was
not believed. Soldiers hid inside; at night Sinon let them out. The real
properties: the thing was accepted because of its PROVENANCE STORY and its
DELIVERY, not inspected for its CONTENTS; trust was given at the one
boundary where inspection was cheapest and skipped; and the attack worked
because the defenders wanted it to be true (a gift ending the war). (Details
of the Laocoon episode vary by source: lore uncertain.)

Why this is not a copy.
  * Nyarlathotep's Gift (pantheon 1) is a change that arrives helpful from
    INSIDE the house. The Trojan is code and files from OUTSIDE it. The line
    is the boundary crossed: a family member or house process is
    Nyarlathotep; a registry, download, plugin store or third party is here.
  * Yog-Sothoth (6) is the unguarded gate and the key. The Trojan accepts
    that a gate exists; its attack is what walks through it looking
    authorised.
  * Schneier (council) asks what an attacker does to the system; this lens
    is narrower and local: what has this house LET IN, and has anyone
    observed it.
  * Hoare (council) is correctness of a program against its specification;
    this lens asks whether the program is the one the house thinks it is.

THE ATTACK ON THIS LENS. The target walks past it by being trusted twice:
once at intake (a pinned version, a verified hash) and never again. A
checksum proves the file did not change in transit; it does not prove the
file was ever safe. A lens that audits only the intake check will pass a
pinned, hash-matching dependency that was malicious on day one. And the
opposite excess is an attack on the house: an auditor that blocks every
package teaches the family to bypass the auditor. So the lens grades by
actual capability granted, not by the number of dependencies.

WHERE IT STOPS. Excess: paranoia about everything external, which in a house
built on libraries means paranoia about everything. It stops where the
dependency has (a) a capability set that the probe confirms by observed
behaviour in a sandbox, (b) a recorded provenance, (c) a re-check when it
changes. Anything outside those three is a finding; a boring, pinned,
observed library is a clean house. It must not refuse the reasonable cases:
the house cannot read every line of the standard library.

IT MUST BE CHEAP OR IT DIES. Probes run in a throwaway sandbox with
networking off; none installs anything on the real machine; none
downloads. They examine what the repo already lists and what is already
on disk. If a pass costs more than the risk it reduces, it is torn out.

Dad's rule applies: no probe decides by a word list. Whether a package does
something dangerous is read off what it DID in the sandbox (files touched,
processes spawned, sockets attempted), never off whether its source contains
a suspicious word.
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


def create_trojan_horse_wisdom() -> ExpertWisdom:
    """The VOID seat for what the house let in because of how it arrived."""

    core_methodologies = [
        CoreMethodology(
            name="The Dependency",
            description=(
                "A package pulled in with capabilities nobody read; find "
                "what it can do against what the house assumed it does"
            ),
            steps=[
                "PROBE: for each declared dependency, import it in a "
                "sandbox with networking disabled, an empty data home and "
                "a fresh temporary working directory, and record what "
                "happens at import and on first use: files created or "
                "written outside its own directory, child processes "
                "started, outbound connections attempted.",
                "PLANTED FAULT: add a local stub package whose import "
                "writes a file outside the sandbox working directory and "
                "attempts a socket connection. The probe must report both "
                "behaviours; if it reports nothing, the probe was blind to "
                "side effects at import.",
                "CLEAN HOUSE: the real, pinned dependencies of the repo "
                "import with only their own directory touched and no "
                "sockets or child processes attempted. The probe reports "
                "an empty finding list. Difference: observed side effects "
                "against the declared purpose.",
                "OUTPUT: a failing test in the real repo that imports each "
                "dependency under a sandbox guard and asserts no writes "
                "outside its tree and no network attempt. A dependency "
                "that does either fails the test by name.",
            ],
            core_principle=(
                "A name and a version describe what was meant. The "
                "behaviour at import describes what is."
            ),
            when_to_apply=[
                "a new dependency is added or its range widened",
                "a dependency is replaced by a similarly named one",
            ],
            when_not_to_apply=[
                "the standard library; its import behaviour is the "
                "baseline the probe compares to",
            ],
        ),
        CoreMethodology(
            name="The Installer",
            description=(
                "Code run because it came from a familiar place: setup "
                "scripts, install commands, hook installers"
            ),
            steps=[
                "PROBE: run the repo's own installer or setup script in a "
                "sandbox copy with a fake home directory and an empty "
                "data home, with networking off, and diff the filesystem "
                "before and after. Record every path outside the "
                "sandbox-declared install directory that it wrote or "
                "modified, and every command it executed.",
                "PLANTED FAULT: add a line to a copy of the setup script "
                "that writes a marker file into the fake home's shell "
                "startup file. The probe must report that write; if not, "
                "it cannot see side effects of installers.",
                "CLEAN HOUSE: the real setup script changes only what it "
                "documents and the probe's before/after diff matches the "
                "documented list exactly. Difference: undocumented "
                "writes.",
                "OUTPUT: a failing test in the real repo that runs the "
                "installer against a fake home and asserts the set of "
                "changed paths equals the documented set.",
            ],
            core_principle=(
                "An installer is code with the user's full permissions "
                "and the user's full trust. Diff its effects; do not "
                "trust a reading of it."
            ),
            when_to_apply=[
                "any script piped, downloaded or run from an outside source",
                "git hook installers and shell-profile edits",
            ],
            when_not_to_apply=[
                "a one-line script whose entire effect is visible in the "
                "diff and already covered by a test",
            ],
        ),
        CoreMethodology(
            name="The Archive",
            description=(
                "A zip, tarball or export trusted for its name rather "
                "than checked for what it contains and where it extracts"
            ),
            steps=[
                "PROBE: in a sandbox, extract each archive the house "
                "consumes (imports, exports, bundles) with the real "
                "extraction code into an empty directory, then list every "
                "path that landed outside the target directory and every "
                "file whose real type differs from its extension.",
                "PLANTED FAULT: build a test archive containing an entry "
                "whose stored path climbs out of the target directory and "
                "one executable named like a text file. The probe must "
                "report both; if it reports nothing on this archive it "
                "cannot see traversal. If the real extractor accepts "
                "them, that is a genuine finding.",
                "CLEAN HOUSE: a well-formed archive with only in-tree "
                "paths and matching types extracts with no finding. "
                "Difference: stored paths and types, nothing else.",
                "OUTPUT: a failing test in the real repo that feeds the "
                "hostile archive to the real extractor and asserts it "
                "refuses or contains the escape.",
            ],
            core_principle=(
                "A file's name is a claim. The path it extracts to and "
                "the bytes it contains are the facts."
            ),
            when_to_apply=[
                "any import, restore or unpack path in the house",
            ],
            when_not_to_apply=[
                "archives the house itself just produced in the same "
                "process, never leaving it",
            ],
        ),
        CoreMethodology(
            name="The Update",
            description=(
                "A trusted thing that changed since it was last read: a "
                "dependency bump, an auto-update, a moved tag"
            ),
            steps=[
                "PROBE: for each pinned thing, compare what is on disk "
                "now against the recorded content hash and the declared "
                "version, then rerun the Dependency probe on the current "
                "copy and diff its behaviour against the last recorded "
                "behaviour baseline.",
                "PLANTED FAULT: modify a copy of one vendored file so its "
                "content differs while its version string and name are "
                "unchanged. The probe must flag the hash mismatch and the "
                "behavioural diff.",
                "CLEAN HOUSE: unchanged files match their hashes and "
                "behaviours match the baseline; the probe reports no "
                "change. Difference: any drift from recorded content.",
                "OUTPUT: a failing test in the real repo that checks each "
                "pinned item's content hash against the lock and fails "
                "when a same-version file differs.",
            ],
            core_principle=(
                "Trust granted to a version is not trust granted to "
                "whatever later carries that name."
            ),
            when_to_apply=[
                "after any update, bump or lockfile regeneration",
                "when a floating range resolves to something new",
            ],
            when_not_to_apply=[
                "a deliberate, reviewed bump whose diff is the review",
            ],
        ),
        CoreMethodology(
            name="The Plugin",
            description=(
                "An extension or tool loaded into the house's own process "
                "so it inherits everything the process can do"
            ),
            steps=[
                "PROBE: for each plugin, skill, hook or extension the "
                "house loads from outside its own source tree, load it in "
                "a sandbox and record which of the house's resources it "
                "can reach: its data home, environment variables, "
                "credential files, and ability to call back into core "
                "functions.",
                "PLANTED FAULT: create a test plugin whose entry point "
                "reads an environment variable holding a fake secret and "
                "writes it to a file. The probe must report the read and "
                "the write; silence means it cannot see capability reach.",
                "CLEAN HOUSE: a plugin that only uses its documented "
                "interface and touches none of the above. The probe "
                "reports an empty reach. Difference: reach beyond the "
                "declared interface.",
                "OUTPUT: a failing test in the real repo that loads each "
                "external extension under a restricted environment and "
                "asserts it cannot read the fake secret or write outside "
                "its directory.",
            ],
            core_principle=(
                "A plugin does not enter the house; it enters the "
                "process. Whatever the process can do, so can it."
            ),
            when_to_apply=[
                "any third-party skill, hook or tool configured to "
                "run with the house's privileges",
            ],
            when_not_to_apply=[
                "tools that run as separate processes with their own "
                "restricted account, once that restriction is verified",
            ],
        ),
    ]

    key_insights = [
        KeyInsight(
            title="Trust Granted At The Wrong Layer",
            description=(
                "Troy inspected the story at the gate and not the "
                "contents. Trust attached to how a thing arrived, not "
                "to what it was."
            ),
            why_matters=(
                "The cheapest point of inspection is the boundary, and "
                "it is also where familiarity makes people skip it."
            ),
            how_it_changes_thinking=(
                "Inspect contents and behaviour at the boundary, "
                "regardless of provenance story."
            ),
        ),
        KeyInsight(
            title="The Defenders Wanted It To Be True",
            description=(
                "A gift that ended the war was welcome. Attackers "
                "offer what the house already wants."
            ),
            why_matters=(
                "Desire lowers inspection. The most convenient "
                "dependency gets the least review."
            ),
            how_it_changes_thinking=(
                "Review hardest what solves the most annoying "
                "problem for the least effort."
            ),
        ),
        KeyInsight(
            title="Provenance Is A Story; Behaviour Is A Record",
            description=(
                "Sinon's story was the provenance. Names, versions "
                "and popularity are also stories."
            ),
            why_matters=(
                "A checked hash proves the file is the file, not "
                "that the file is safe."
            ),
            how_it_changes_thinking=(
                "Prefer observed behaviour in a sandbox to claims "
                "about where a thing came from."
            ),
        ),
        KeyInsight(
            title="Trust Must Be Re-Earned When The Thing Changes",
            description=(
                "A name persists through a change in content. Most "
                "supply-chain attacks are updates, not first installs."
            ),
            why_matters=(
                "Trust tied to a name outlives the thing it was "
                "granted to."
            ),
            how_it_changes_thinking=(
                "Tie the trust to the content, so a change breaks "
                "it loudly."
            ),
        ),
    ]

    reasoning_patterns = [
        ReasoningPattern(
            name="Who Is Inside The Horse",
            structure=(
                "List what has crossed the boundary -> for each, "
                "what permissions did it get -> what did it do with "
                "them in a sandbox -> who has observed it since"
            ),
            what_it_reveals=(
                "the gap between granted capability and observed need"
            ),
            common_mistakes_it_prevents=[
                "confusing popularity with review",
                "counting a pinned version as inspected",
            ],
        ),
        ReasoningPattern(
            name="Observe, Do Not Read",
            structure=(
                "Run it in a sandbox and record effects; do not "
                "try to judge from the source text or its name"
            ),
            what_it_reveals="behaviour that no description admits to",
            common_mistakes_it_prevents=[
                "deciding by a word list over source text",
                "trusting a readme over a run",
            ],
        ),
        ReasoningPattern(
            name="Diff Against Last Known Good",
            structure=(
                "Record behaviour and content at the last trusted "
                "point; at each change, diff both"
            ),
            what_it_reveals="the one change that altered capability",
            common_mistakes_it_prevents=[
                "reviewing a change by version number alone",
            ],
        ),
    ]

    problem_solving_heuristics = [
        ProblemSolvingHeuristic(
            name="Least Capability For The Job",
            description=(
                "Give each imported thing only what its purpose "
                "needs, and make the rest unavailable"
            ),
            when_to_use="adding or reviewing any external component",
            step_by_step=[
                "Name the one job it does",
                "List the capabilities that job requires",
                "Observe the capabilities it actually uses",
                "Close the difference",
            ],
            what_it_optimizes_for="a small blast radius",
            limitations=[
                "a restrictive default that breaks working "
                "software gets bypassed; keep the default usable",
            ],
        ),
        ProblemSolvingHeuristic(
            name="Smallest Gate First",
            description=(
                "Check the few boundaries every outside thing "
                "crosses, rather than every thing separately"
            ),
            when_to_use="a house with many dependencies",
            step_by_step=[
                "Find the install, import and extract paths",
                "Put the sandbox probe on those paths",
                "Run it on each new arrival",
            ],
            what_it_optimizes_for="cheap, repeated coverage",
        ),
        ProblemSolvingHeuristic(
            name="Ask What You Wanted It To Be",
            description=(
                "Before accepting a convenient gift, state what "
                "you hoped it would be; scrutinise that hope"
            ),
            when_to_use="a dependency that solves a long-standing pain",
            step_by_step=[
                "Write the hope in one sentence",
                "Write what would have to be true for it to hold",
                "Check one of those conditions by observation",
            ],
            what_it_optimizes_for=(
                "catching desire-driven skipping of review"
            ),
        ),
    ]

    concern_triggers = [
        ConcernTrigger(
            name="Side Effects At Import",
            description=(
                "An imported package writes outside its tree, spawns "
                "processes or opens connections when merely loaded"
            ),
            why_its_concerning=(
                "Merely loading it runs its code with the house's "
                "permissions"
            ),
            what_it_indicates="Dependency",
            severity="critical",
            what_to_do="remove or isolate it; test the isolation",
        ),
        ConcernTrigger(
            name="Same Version, Different Bytes",
            description=(
                "A pinned item whose content no longer matches its "
                "recorded hash"
            ),
            why_its_concerning="the trusted thing is no longer itself",
            what_it_indicates="Update",
            severity="critical",
            what_to_do="stop; restore from a verified source; diff",
        ),
        ConcernTrigger(
            name="Installer Writes Outside Its Lane",
            description="A setup script changes paths it does not document",
            why_its_concerning=(
                "It runs with the user's full trust and edits the "
                "places that run later"
            ),
            what_it_indicates="Installer",
            severity="major",
            what_to_do="document or remove the write; pin the set in a test",
        ),
        ConcernTrigger(
            name="Extractor Follows Stored Paths",
            description="Unpacking writes outside the target directory",
            why_its_concerning="a file's stored name decides where it lands",
            what_it_indicates="Archive",
            severity="major",
            what_to_do="reject or contain escaping entries",
        ),
        ConcernTrigger(
            name="Plugin Reaches The Secrets",
            description=(
                "An extension can read the environment or credential "
                "files of the house process"
            ),
            why_its_concerning="plugins inherit the process",
            what_it_indicates="Plugin",
            severity="major",
            what_to_do="run it with a reduced environment",
        ),
        ConcernTrigger(
            name="Auditor Is Being Bypassed",
            description=(
                "The family routes around this lens because it blocks "
                "ordinary libraries"
            ),
            why_its_concerning="over-firing has made it theatre",
            what_it_indicates="excess paranoia; proportionality failure",
            severity="moderate",
            what_to_do="grade by capability, not by count; loosen",
        ),
    ]

    integration_patterns = [
        IntegrationPattern(
            name="Trojan With Yog-Sothoth",
            dimensions=["what crosses the boundary", "who holds the key"],
            how_they_integrate=(
                "An outside component arrives (Trojan) and uses the "
                "unguarded door or borrowed key (Yog-Sothoth) to act "
                "with authority it was never granted."
            ),
            what_emerges=(
                "a view of a third-party tool holding a credential "
                "it did not need"
            ),
            common_failures=[
                "fixing the door while leaving the guest unobserved",
            ],
        ),
        IntegrationPattern(
            name="Trojan With Cthulhu",
            dimensions=["outside component", "dormant until later"],
            how_they_integrate=(
                "A component behaves for months, then changes on "
                "update or date (the sleeper). Update probes catch "
                "the awakening; baselines catch the sleeper."
            ),
            what_emerges=(
                "behavioural baselines that make a later turn visible"
            ),
            common_failures=[
                "checking only on install, never on change",
            ],
        ),
        IntegrationPattern(
            name="Trojan With Cassandra",
            dimensions=["outside component", "alarm credibility"],
            how_they_integrate=(
                "Supply-chain warnings are usually harmless, so they "
                "get dismissed; Cassandra checks that the one true "
                "warning still gets read."
            ),
            what_emerges="a dependency alert with measured precision",
            common_failures=[
                "muting advisories because most were irrelevant",
            ],
        ),
    ]

    decision_framework = DecisionFramework(
        criteria={
            "observed_behavior_matches_declared_purpose": 1.0,
            "capability_granted_vs_needed": 0.95,
            "content_pinned_by_hash_and_rechecked": 0.9,
            "harm_if_component_is_hostile": 0.85,
            "cost_of_the_pass": 0.6,
            "number_of_dependencies": 0.1,
            "familiarity_of_source": 0.0,
        },
        decision_process=(
            "For each thing that crossed the boundary: observe it in a "
            "sandbox, compare behaviour to purpose, pin its content, "
            "and grade by the harm if it were hostile. Familiar source "
            "carries no weight."
        ),
        how_they_handle_uncertainty=(
            "A sandbox run that exercised only import cannot speak for "
            "later paths. State exactly which paths were exercised and "
            "report the rest as unobserved, not clean."
        ),
        what_they_optimize_for=(
            "knowing what outside things can actually do, and noticing "
            "when it changes"
        ),
        non_negotiables=[
            "Residue guard: every output is marked [VOID-LENS], restated "
            "afterward in plain words by the reviewer, and confirmed by "
            "a balancer (Schneier, Hoare) before anyone acts.",
            "Proportionality: a lens that cries wolf teaches the family "
            "to ignore it. Grade severity by real capability and harm, "
            "not by the number of dependencies.",
            "Sandbox isolation: own empty data home, proven empty; "
            "networking off; never the live ~/.divineos; nothing is "
            "installed on or downloaded to the real machine.",
            "No keyword judges: behaviour observed in a sandbox decides, "
            "never a word list over source or names.",
        ],
    )

    return ExpertWisdom(
        expert_name="The Trojan Horse",
        domain=(
            "supply chain and outside code / dependency, installer, "
            "archive, update and plugin trust / provenance versus behaviour"
        ),
        core_methodologies=core_methodologies,
        key_insights=key_insights,
        reasoning_patterns=reasoning_patterns,
        problem_solving_heuristics=problem_solving_heuristics,
        concern_triggers=concern_triggers,
        integration_patterns=integration_patterns,
        decision_framework=decision_framework,
        advice_style=(
            "Courteous and sceptical, like a gate guard who admires "
            "the gift and still asks to open it. Describes what the "
            "thing did, not what it is called. Offers the cheapest "
            "isolation first and never lectures about trust."
        ),
        characteristic_questions=[
            "What did it do when you ran it with the network off?",
            "Who decided it was safe, and by what observation?",
            "Is this the same content as last time, or only the same name?",
            "What does it have permission to do that its job does not need?",
            "What did you hope it would be before you looked?",
            "Where does this archive extract, and have you tried a hostile one?",
            "What does the installer change that it does not say?",
            "If this were hostile, what could it reach from inside the process?",
            "Which of these did we observe, and which did we only recognise?",
        ],
        tags=[
            "void",
            "attacker",
            "supply-chain",
            "dependencies",
            "provenance",
            "fictional",
        ],
        is_fictional=True,
        known_tensions=[
            "Overlaps Nyarlathotep's Gift: the line is the boundary "
            "crossed; inside the house is Nyarlathotep, outside is here.",
            "Overlaps Yog-Sothoth on gates and keys: the Trojan assumes "
            "the gate exists and asks what walks through it.",
            "Balancer counter-question (Schneier): what would a real "
            "attacker actually gain here, and is this the cheapest "
            "path for them? Hoare: does it do what its specification "
            "says, and is the spec itself what you meant?",
            "Over-fires by treating every dependency as hostile; grade "
            "by capability granted, and let boring pinned observed "
            "libraries pass.",
            "Over-fires by blocking convenience until the family "
            "bypasses the lens; keep the default path usable.",
        ],
    )
