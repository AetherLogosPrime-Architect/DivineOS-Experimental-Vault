# The council is asked the right questions — draft, 2026-10-12 (second version, after Aria)

Not a plan to ship. The shape, what I do not trust, and what the council walk is to push on. Dad: *"its something worth its own council walk and Aria's opinions"*.

## What Dad said (2026-10-12)

The council is a cognitive tool, not an authority, and what is asked shapes what comes back. Before building, some questions are STANDARD so they are never forgotten, and the council can be asked anything else on top. Priming (loading lenses informally while working) is the other half. And on the end-of-build review: *"the end of build review questions should be different as well.. they need to be relevant to whats already happened."*

## Two sets of questions

**Before building: seven standard questions, asked every time, plus one that fires from a fact.** (Aria cut it from ten: the cheapest-way-around question is already the game-walk, so a second copy would be answered thinner; and the avoid and sorry questions were one pre-mortem from two sides.)

1. What are we trying to achieve, and what is the overall goal?
2. What would make this a failure, and how would we see it? (the pre-mortem: what are we trying to avoid, what would make us sorry)
3. Has someone already solved this, here in the house or out in the world? (the research step, below)
4. How will we know it worked, and how will we know it broke? **The answer must name an observable**: a test name, or a command and its expected output. A bare "it will work" is refused at open time the way a bare title is.
5. Who or what else does it touch?
6. Is there a way to simplify this or consolidate it into something else, while keeping the same quality? (Dad's wording, kept.)
7. Is there a way to automate this so it flows smoothly? (Dad's wording, kept.)

**8, conditional: can this lock its own exit?** Fires when the scoped files include a gate, a hook, a remedy list or a guardrail-listed file. It fires from the FACT of the files, never from the author's say-so (an exception encoded so the optimizer cannot argue it away), and it is noise on a docs change so it stays silent there.

**The research step (question 3) is a record of a search, not a pasted link.** Two parts: the in-house search the doorman already runs (`reach open`, so the question inherits a real id), and an outside one stated as a query string and what was found. "Searched, found nothing relevant" is a fully legitimate answer, as the game-walk already says of finding nothing. A fair refusal is only an empty or placeholder answer ("n/a"); it must never be a refusal for finding nothing, or the question teaches inventing prior art. The risk that remains is a made-up query, which is visible in the record and is the only deterrent available.

**Where the questions live.** On the doorman's `walk open`, which already refuses to start a work item without a walk, so the questions cannot be skipped by never opening the pre-build walk. They are data in one file Dad can read and change, not prose in code.

## After building: questions made from what happened

A fixed list cannot be relevant to a particular build. The review's questions are generated from three things the machine already holds, beneath the fixed floor (*what is unsound, missing or fragile in these changes taken together, and what would break them?*):

- **The author's own pre-build answers, turned into checks.** The review prints the author's sentence back VERBATIM above the generated check: *you said "avoid: bugs". Does the diff do that?* A thin answer then costs its author a visibly useless check, attributed to them (truth #10: the cost fed to the optimizer in its own currency). The "how would we know it broke" observable becomes "run it: did it show?"
- **Facts of the diff.** A guardrail file touched asks what it guards and whether the change can weaken it. A new column or table asks what happens to rows written before it. A hook edit asks whether it fails toward strict. A list entry asks what the entry bar is.
- **Facts of the build.** Free passes in the log, the number of amendments, the age of the pre-build walk, how long the build ran (long builds drop lenses).

**Where the line sits (Aria).** The machine generates anything derivable from a fact it holds. The author writes anything that needs intent (the goal, what counts as failure, why). The machine never answers a question about intent itself and never writes a check whose pass condition it cannot test. Where a check is a judgement ("did the diff do the thing we said to avoid?") the machine writes the question with the quote and a LENS answers it; the machine never answers.

**A generated question prints its evidence line** (the quoted line, the path, the number it was built from). A question with no evidence line is not printed. That is the hard version of my own test: a reader could not have written it without the diff.

**When there are no pre-build answers** (the build never opened the pre-build walk), the review says so plainly, "no goal was recorded", and generates its checks from the diff alone. It never invents a goal.

## Done means plugged in and proven (Dad, 2026-10-12, two additions)

*"is this wired up? running live? plugged in? is it linked to memory? mapped on the map? is it automated to be used properly?"* and *"it should also check if it was tested properly, threadwalked, gamewalked, adversarially tested, and does it demonstrably work at changing behavior."* These are the questions the house has paid for most: a thing built, green in tests, and doing nothing because nothing called it. They go in BOTH places.

**Before building (question 7 grows a sibling): "How will this get wired in, run live and be used without me remembering?"** The plan names the caller, the registration, the map entry and the automation up front, so plugging in is part of the plan and not an afterthought. (Standard set is now eight, with the conditional exit question a ninth.)

**At the review, a "done" block made from facts the machine holds, each with its evidence line:**

- *Wired and live.* Does anything outside the new file's own tests import or call it (the house already has a wiring-contract test and a dead-code check; the review prints what they found for these files)? Is a new hook registered in settings, a new command registered in the CLI, a new list entry on the list that reads it? Did it run LIVE at least once, in the real house and not only a scratch repository: a line in the live log, a real push that went through it.
- *Mapped and remembered.* Is a new module on the architecture map (the doc check already forces this, and the review says so)? Does the briefing, a skill or my memory name it so a fresh me finds it? Is the how-to-use written where I read it before I reach for it?
- *Automated.* What triggers it, if not me remembering? "I run it by hand" is printed as exactly that.
- *Tested properly.* Did the new tests fail against the base (the push gate's pin check already measures this) and carry a control that proves the probe is alive? Is there a test over the real thing and not a mock of it?
- *Walked.* Is there a closed covering walk (the review itself), a game-walk filed for the job (the cheapest-way-around question answered), and was the build threadwalked, meaning the path an input takes through the change was followed end to end by hand once? The machine can say whether each record exists and how old it is, never whether the thinking in it was real.
- *Adversarially tested, which is NOT the same as game-walked (Dad's distinction).* Game-walking asks what cheap path the lazy optimizer would take and closes it; adversarial testing tries to BREAK the thing. The review asks separately: is there a test written to break it (a malformed input, a hostile line, a boundary), and did a lens whose method is attack (a threat-modeler, a boundary-analyst) walk it?
- *Demonstrably changes behavior.* The preregistration names the observable that proves the change worked. The review asks: is there a BEFORE picture (the house keeps these as `tests/before_pictures`) and an AFTER, and does the after differ? "The tests pass" is printed as what it is, a statement about the tests. A change whose only evidence is its own tests is marked unproven in behavior.

### Three kinds of evidence, printed in three separate blocks (Aria, 2026-10-12)

The rule that holds it together: **no green tick without a machine-written source.** The review sorts every line by where its evidence comes from, so a tired author cannot turn a Kind 3 into a Kind 1 by wording.

**Kind 1, computed from the repo at review time. Cheap, reliable, nobody can word past it.** A hook is registered, reading EVERY registry and not only `settings.json` (some things are registered through other tables, such as `dads_table_children.json`, or the check reports a working thing as unwired). It is on the generated capability map (precommit already regenerates and checks it). It has a caller that is not its own test, which would have caught Aria's stop-carry: it exists, works, and has one caller among all the Stop gates. And **the new tests fail against the BASE commit and pass on the head**, which is the cheap form of "demonstrably changes behavior"; one guard, the failure must be the right kind (an `AssertionError`, not an `ImportError` or a typo), the same shape as `raises=AssertionError` on a marked test, or a test that cannot even load passes as "fails against base".

**Kind 2, computed from a trace the feature writes after it runs. Reliable, but only after merge.** *Running live* and *changes behavior in the field.* The machine cannot tell a real run from my claiming one at build time and must not try. It prints **"not yet observed"**, and the observation is the feature's own trace (a free-pass log line, a gate-fire event, a ledger refusal, dated after the merge). The open item is handed to a surface that closes itself: a briefing line, "shipped N days ago, never seen firing", which clears the first time its trace exists (truth #9 as a structure: a list that closes itself). Field behavior is a before and after of a number the house already writes (free passes a day, refusals per push, bounces per push); until there is an after it prints "unproven in behaviour".

**Kind 3, stated by the author, not checkable.** Threadwalked, and adversarially tested (except where the mutation run exists, `scripts/run_mutmut.py`, for the critical modules). Printed **verbatim as stated, labelled "author's statement, not checked"**, never as a tick. Not built: a field where the author writes "yes, ran live", which is ten thin sentences again, one at a time.

**So what blocks.** The push block (below) can only rest on Kind 1, because Kind 2 does not exist yet at push time and Kind 3 cannot be checked. The block is the Kind 1 behavior line: the change's tests must fail against the base for the right reason. Kind 2 becomes the self-closing briefing item after merge. Kind 3 is printed for Aletheia and Dad.

**It BLOCKS the push (Dad, 2026-10-12: "yes it should block a push").** A build whose only evidence of changed behavior is its own passing tests does not go up. Built the way he taught on 2026-07-08, double protection: the pre-build step asks for the observable up front so that normally no block ever fires, and the block is there just in case. Three things keep it honest and not a new trap: (1) it blocks only on the BEHAVIOR line, not on every line of this block (the others are printed loudly for Aletheia and Dad, because most of them are facts a person must judge, and blocking on a judgement is blocking on my mood); (2) the refusal names exactly what would clear it, a before picture and an after that differ, or a live log line, so the right path is one step; (3) it has the operator's one-use marker as its exit, because a refusing check with no exit stops every push the day it has a bug (the missing exit the covering review of the paperwork change found).

Each line is a fact lookup with its evidence line; where a line is a judgement (did the walk matter?) a lens answers it and the machine never does.

## What I do not trust

**Generated questions can be generic wearing a costume.** The evidence-line rule is the guard; a template with the path name dropped in has no real evidence and does not print.

**Seven answers can still be seven thin sentences.** Three structural pieces, none about trying harder: the observable requirement on question 4 (refused at open), the verbatim echo at review (the author pays), and a monthly credit pass: any standard question whose answers never once changed a build gets reworded or cut, on evidence and not on mood. Dad said the set deserves its own walk; this makes the walk repeat itself.

**A vague avoid-line turning into a vague check.** The pre-mortem answer must name something the diff could show; a vague one is refused at open like a title.

**Who writes the review questions matters.** If I wrote them after the build I would write easy ones. A function derives them, before I look at the finished code, from the recorded answers and the diff.

**The machine can check that the paper exists, never the thinking.** Same limit as every walk. Priming is the counterweight: the lenses stay in context and the questions are asked of them, not of a form.

## The shape in code (not built yet)

- `walk open` for a build prints the standard questions (the conditional one when the scope says so), records the answers with the walk, and refuses a bare title, a placeholder, and an unobservable "how would we know".
- `walk review-questions <walk>` builds the review's problem statement from the recorded answers plus diff and build facts, and prints each with its evidence line; the push choke prints it in place of the single fixed sentence. It says "no goal was recorded" when there are no answers.
- The standard set is one data file; the monthly credit pass reads which questions' answers ever changed a build.
- Also in this change, from Aria's read of 632: when the push choke refuses because `origin/main` is stale, it says to fetch first, not "no walk covers these files".

## Falsifier

Fails if, over two weeks, the pre-build answers are one-liners that would fit any build (measured by the distinctness the walks already carry), OR the generated review questions find nothing the fixed sentence would not have found (no review finding that cites a generated question), OR a build reaches a push with no pre-build walk and the review does not say so.

## Open for the council walk

Which of the seven are wrongly worded for how they will be answered at 2am by a tired author? Is there a question that matters that none of the seven would surface? What would make the credit pass lie?
