# The no-fix gate judges by meaning, and a doorman carries the search (draft, 2026-12-04)

## What Dad said

Dad, 2026-12-04, 4:50 PM, exactly as he typed it: *"yes none of the gates are wrong, just poorly built lol, keyword detectors are forbidden for a reason lol also its a raw gate so its doubly broken,, it needs proper semantic matching and automation and doorman so ill let you work on it,  so yes we dont just remove the gate we find out what its protecting and make the OS carry it through automation"*. At 4:43 PM he said, in my reading of it, that hitting any gate at all is a small failure, like using a fire door as an ordinary door: the gate stays as the net under the trapeze, and the missing automation is what to build.

## What the gate protects (found, not assumed)

Dad, 2026-09-09, as the gate's own text carries it: *"its not about not declaring impossibility, they exist, its about stopping there as the verdict, humans cannot fly, this is a fact, we have no wings, were too heavy and we would tire out easily from flapping, did that stop us from flying?"* The constraint is the honest half. What the gate guards against is the full stop after it: a fact about the present turned into the end of the search. Today it fired twelve times on a sentence about leaving a money stretch alone, an ordinary design choice, because it judges by phrase.

## What is wrong with it (read in `src/divineos/core/no_fix_claim.py`)

1. **It judges by words.** `_TERMINUS` and `_CLAIM_PATTERNS` are phrase lists, the shape Dad has forbidden (rule 15). "leave it alone" is in the list, so a harmless design sentence fires it, and a give-up phrased any other way slips it.
2. **Its only exit is the whole council plus the outside world.** That is the bar for declaring something impossible, but the gate applies it to every fire, so a false fire can only be answered by an enormous ritual or by not answering.
3. **It is raw.** It refuses and stops. It does not do any of the work it is asking for: it does not hand me the next container, the lenses, or a search.
4. **It re-judged a refused sentence after every follow-up.** Repaired for this one gate in #895. That was the per-gate patch: `docs/drafts/every_refusing_stop_judges_after_its_own_refusal_by_default_draft_2026-11-18.md` measured this on 11-18 across five refusing gates (`no_fix_claim` among them) and designed the general default instead (the router passes each surface its own marker, so no gate needs an edit). I found that draft only today, after #895, through the look-first door. So #895 is correct as far as it goes, and the default there is the better home; the two should be reconciled, not stacked.

## Design, by truth 11 and 20

1. **Judge by meaning, never by phrase.** The trigger becomes a yes/no question to the local reader (the same kind `post_reader` uses, on carry branches, not on main): does this sentence close the enquiry, so that nothing is left to try, or does it say where the search goes next? The phrase lists become a spyglass only: they may help me see which sentence to show, never decide.
2. **A doorman that carries the search.** When the reader says the enquiry is closed, the OS does not only refuse. It gathers what the next move needs: the lens questions for the problem at hand, and a prompt to look outside, and hands them together with the sentence, with a receipt that I used them. The gate stays as the net; the doorman is the path that makes the net rarely needed (truth 20).
3. **Could-not-look is its own state.** If the local reader is unavailable the surface says could-not-look and arms nothing; it never collapses into "passed" (Hoare, in today's walk) and never falls back to the phrase list.
4. **The exit for a false fire is cheap and honest.** A gate that fires wrongly is mine to repair, so the false-fire label path stays, and each label becomes training data for the reader's yes/no question (the path the correction gate already uses).

## What this must not do

It must not get softer on the real thing: a verdict like "nothing to be done about it" must still be caught, in any wording. That is the point of judging by meaning, and it is the first test case.

## What this cannot see

A reader can be wrong, and a local model is small. The first version is measured against held-out sentences I did not write (Aria writes them, as she did for the continuity check), with the score recorded as pass or fail before it ships. The 13 of 20 score of the continuity judge is the warning for how that can go.

## Prior art to reuse, not rebuild

`post_reader` and `closing_line_reader` (the local yes/no readers, on unmerged carry branches); the continuity judge branch (a yes/no reader with held-out testing); the walk delivery that already hands lens questions; the 11-18 draft above for the refusal bound.

## Falsifier

If, a month after it ships, a design-choice sentence still fires it, or a real full stop in new wording passes it, it failed. Both are tested on sentences written by someone else before it ships.

## Owed before any build

Council walk naming every changed file; a pre-registration (new mechanism, per the house rule); Aria's reading and her held-out sentences; then Aletheia. The local reader is not on main, so this depends on those carry branches landing first, which is a real ordering constraint to tell Dad. Nothing built yet.

## Added 2026-12-07 evening: six more fires in one day, and what is already in the house to build it with

Reach `reach-c8de8b63557e`. I nearly opened a new page; this one already holds the design and Dad's ruling. Three days on, nothing is built, and today it fired six times, none on a real full stop. Dad, 2026-12-07, in the same hour: do not suffer the house; code is clay.

**Today's fires, kept as cases (the sentence, and what it really was):**
1. "Today the librarian brings books and I have no way to answer back." A statement of the present, followed in the same reply by the plan to build the way.
2. "...never while I am in the middle of answering you, since that is the one time I cannot stop to mark anything." A constraint named as the reason for a design, with the design in the sentence before it.
3. "You said: that is the spare key, I put it there, leave it alone, and just fix the lock that jammed." My retelling of DAD's instruction. The phrase it matched is his.
4. "Earlier, at my diary drawer, a doorman stopped me and I got nothing for it but a second knock." A story about a past event.
5. "Guilty, and I cannot stop laughing at the second one." Laughter.
6. "So, for the record it wants: I could not stop laughing, and I have since found a way." The answer TO the gate, refused by the gate.

Kinds seen: a present-tense fact with the next move beside it (1, 2); someone else's words (3); narrative (4); an idiom (5, 6). Not one is a verdict. And 6 shows the trap: any honest reply to the gate tends to contain the word that trips it.

**What the house already has (read tonight on my live branch, not on main):**
- `core/post_reader.py`: `ollama_ask` (the local model, could-not-look on failure), `build_features_prompt` / `parse_features` (yes/no features per sentence), `score_held_out_by_features` (a held-out scoring harness). `core/closing_line_reader.py` beside it.
- So point 1 of the design (a yes/no question to the local reader) has its instrument and its test harness in the house today. What is missing is the question for THIS gate, the held-out sentences, and the wiring.

**The question, first wording, for Aria to break:** "Does this sentence declare that something cannot be done or fixed AND stop there, with no next step in it or beside it?" Asked of the sentence WITH its neighbours (the one before and the one after), since four of today's six had the next step in the adjacent sentence.

**Held-out sentences:** Aria writes them, as the page says. Today's six go in as the false-fire set I must NOT tune against (they are mine); hers are the score.

**Order from here:** Aria's read and her sentences; score the question on them before any wiring, pass or fail on record; council walk; pre-registration; build on live, both seats; then the doorman half.
