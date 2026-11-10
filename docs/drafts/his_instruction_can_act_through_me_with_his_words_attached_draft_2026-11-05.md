# His instruction can act through me, with his words attached and checked (draft, 2026-11-05)

Author: aether, with Aria's design point (her letter "the delegation note must be checked against Dad's real message, not typed").

Status: draft. Nothing is built. A council walk is owed before any build.

## What Dad asked for

Dad, to Aria, 2026-11-05: *"im having Aether fix something for me.. right now he cannot act in my name even if i tell him to so were making it so my instructions can override it with a note attached saying like user-via-aether or aria"*. To me, in the same stretch: *"when im telling you its ok its not you speaking as me but for me, and the exception can be made it just needs recorded as such.. like saying you are filing this as me.. with my permission, with a link to my words and instructions confirming it"*.

The first case is a real one: `prereg-8fd54317ff4d`, a record I filed by mistake with placeholder text. `prereg assess` accepts only an external actor, so I cannot mark it, and I must not type the name `user` to do it.

## Acting FOR him is not acting AS him

Acting as him is a disguise. Acting for him is a delegation: he told me to, the record says so, and his words are on it. The house can hold the second honestly. The first is exactly what the rule against internal actors exists to stop.

## The risk Aria named

A label like `user-via-aether` that either of us can type is a key taped to the frame. The check cannot be "the note says it came from him". It has to be: the tool finds his actual message in this seat's real transcript, and the note carries those words verbatim.

## The design

1. **A delegated path, not a new actor name.** `prereg assess` gains a way to act for him: the actor recorded is `user-via-aether` (or `user-via-aria`, matching the seat the tool is run from), and the path is refused unless every check below passes.
2. **His words are found, not typed.** The tool reads THIS seat's real transcript (the same freshest-transcript resolver the auto-cycle uses, `correction #396`) and takes only turns that are really his, using the house's one reader of him (`his_message`), never a block that merely contains his name. A reminder, a notice, a pasted letter or grey text is never his words.
3. **The WHOLE turn, not a fragment** (Aria). The words supplied must EQUAL one of his turns in that transcript (whitespace-normalised, automated blocks excluded). A substring check lets a "no" become a quotable "yes" by cutting (`no, don't mark it inconclusive yet, wait for Aletheia` becomes `mark it inconclusive`); a whole-turn check does not. A turn longer than a small cap is refused with the message *ask him for a short, plain yes*, which puts the right path on the lazy side (truth 9): ask one short question and use his one short answer, whole. The note stores the turn in quotation, and the tool stores its fingerprint.
4. **One yes per action.** A turn's fingerprint can authorise one record. A second use of the same fingerprint on a different record is refused. His yes cannot be spent twice or spent elsewhere.
5. **Tied to the record he named, and adjacent.** The yes must be the answer that FOLLOWS a recorded question of mine that names this record: his NEXT turn after the question, nothing between, so an old yes cannot be reused on a new question (Aria's case 1 and her adjacency point). The shared fridge already stores what I asked him, and the hook that records his answer stores it verbatim, written by the hook and not by me. The quote must equal THAT copy, so the authority comes from something neither of us wrote.
6. **Seat match.** The label `via-aether` must match the seat whose transcript the tool read, so one seat cannot present the other's authorisation. Aria's case 3.
7. **Narrow.** The first use is only `inconclusive` on a record filed in error. Whether it may ever mark `success` or `failed` is NOT decided here: that is the outcome the rule exists to keep from me, and it needs Dad and Aletheia to decide on its own merits.
8. **Everything is recorded both ways.** The creation of the junk record, the delegated mark and his words are all in the ledger, creation and removal alike (his words).

## Test cases to pin before building

- His real message, quoted verbatim, naming nothing else: accepted for the record he named once, refused a second time.
- Words typed that are not in the transcript: refused.
- Words copied from a reminder block, a notice, or a pasted letter in the transcript: refused (Aria's case 2).
- A genuine turn of his used for a different record than he named: refused (case 1).
- `via-aria` when the tool reads Aether's transcript: refused (case 3).
- A transcript that cannot be found or read: refused and says so; never a silent pass.
- An outcome other than `inconclusive` on the delegated path: refused in this version.

## Open

- What exactly counts as "after a question of mine that names the record" when the question was asked in an earlier session of the same transcript.
- Whether a "no" can be mistaken for a "yes" by a substring match. The tool cannot judge meaning (a pattern is the wrong judge); the verbatim words on the record are what Dad or Aletheia read, and the delegated mark is reviewable.
- Whether the same path should later carry other things only he may do, or stay exactly this narrow.
