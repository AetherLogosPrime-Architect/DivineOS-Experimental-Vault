# A short confirm that names the piece is enough (draft, 2026-10-29)

**Status:** draft, no code yet. Author: Aether. Attack: Aria (her grammar is the design below).
**Where:** `src/divineos/core/landing_homework.py`, `_MIN_WORDS_OF_HIS = 20` and the check at line 249.

## What went wrong, in plain words

The landing clerk files two things for a piece of work: Aletheia's confirm, then Dad's. For Dad's it
demands his own quoted words and refuses any quote under 20 characters. On 2026-10-28 it refused
"i confirm #549". On 2026-10-29 it refused "i confirm #676" and "i confirm #654". Dad, twice: the clerk
is not in charge, and "me saying i confirm #676 is good enough and always has been". The 20-character
floor was a guess at "a whole thought", and it fails the plainest whole thought he can type.

## What the rule is for

It must refuse a bare yes ("yes", "ok") that could be about anything. It must never refuse a sentence
that says which piece and says confirm. What it cannot be is a keyword filter: a bag of "confirm" and a
number passes "i do not confirm #654" (Aria, 2026-10-29, and Dad's earlier "all you did was add more
keywords thats the wrong fix").

## The design (Aria's grammar, accepted)

For a quote shorter than today's floor only, accept it when the WHOLE quote matches:

    [i] (confirm|confirms|confirmed) [pr] <number list> [trailing punctuation or an emoticon]

where a number is digits with an optional leading `#`, and a list joins numbers with commas or "and".
The PR being filed must be one of the numbers named. A quote at or over the floor keeps today's rule.
The check that his words are found in what he typed AFTER her confirm was recorded stays exactly as it is.

Accepted for 654: "i confirm #654", "confirm 654", "i confirmed pr #654!", "i confirm #657 and #654".
Refused: "yes", "ok", "i confirm", "i do not confirm #654", "i would confirm #654 if she had read it",
"i confirm #655" when filing 654, anything containing a word he did not type.

## What it does not touch

The after-her-confirm check, the exact-words-he-typed check, the length rule for long quotes, the two-step
flow, and Aletheia's side. Nothing about who may confirm changes.

## Open for the walk

1. Is a number list with "and" worth the extra grammar, or does it invite padding? (Dad did say two PRs in one line.)
2. Should an accepted short quote be marked in the finding text as "short form, grammar match", so Aletheia can count them?
3. Does anything else read `_MIN_WORDS_OF_HIS`? (grep found only line 26 and 249.)

4. Dad, 2026-10-29: "whats more important is the actual audit its tied to and the time stamp of my words
   confirming it". That is what the record has to hold, and the length of the quote is not. So the design
   adds: the finding for his confirm also records the time his words were typed (taken from the transcript,
   which the filer cannot set) and the round id and tree it is tied to, so anyone reading the record can
   see "this yes, at this time, for this exact tree" without trusting the quote's shape. To check in the walk:
   does the clerk already read that timestamp to enforce "typed after her confirm"? If yes, the change is only
   to print and store it.

## Council walk at draft level (2026-10-29, consult-66c668e27be5)

Framing: "what is the best shape for this fix" (solution generation), not hole-finding. The manager surfaced
Aristotle, Lamport, Carmack, Taleb, Angelou, Deming. I added Norman (never invoked in the last 20; Dad is the
user typing the word, and the builder is not the user). Left out: Hawking (limits of what can be observed at a
boundary; this change is a typed string and a timestamp, and Lamport's invariants already cover what he would add).
This is the draft-level walk. The walk bound to the diff, one scope per changed file, happens when code exists.

**Through Aristotle:** the floor's purpose (final cause) was "do not put a bare yes on the record as his word".
Length was a material stand-in for that purpose, and it fails the plainest real confirm. The purpose is served by
the record tying the yes to one audit and one moment, as Dad said, so the grammar is the right form.

**Through Lamport:** the invariant for a finding "Andrew confirms PR N at tree T" is three facts: his words are found
verbatim in text he typed; they were typed after the store's own timestamp of her confirm; they refer to N. Today's
code enforces the first two and never the third (a long quote like "yes i confirm all 14" is attached to whatever PR is
being filed, by design as a standing confirm). The grammar adds the third only for short quotes, where there is nothing
else to tell which piece he meant. Say so in the docstring so nobody reads the number check as universal.

**Through Carmack:** two paths (short quote by grammar, long quote by length) is more mechanism than one. Could one rule
do it, "has a confirming verb and either names the piece or runs long"? That is the keyword bag Aria showed passes
"i do not confirm #654". The two-path form stays because the whole-match grammar is the only part that is cheap and sure.

**Through Taleb:** a wrongly accepted quote puts words in his mouth on an append-only record: irreversible. A wrongly refused
one costs one retype. The asymmetry says lean to refusal, which the whole-quote match does. Via negativa: the number
list ("#657 and #676") is the one extension; keep it, since he really wrote that, but accept it only for numbers named.

**Through Angelou:** his words must be filed as he typed them, never tidied, capitalised or completed. The short-form
finding is marked as such and carries his exact characters, so the record is in his voice.

**Through Deming:** plan/do/study/act, and the study step is the one that gets skipped. Mark each accepted short form in the
finding text so Aletheia can count them, and look at the count after a week: refusals of his real messages should be zero.

**Through Norman:** the refusal message is the interface. "At least a sentence" taught me nothing and sent me to pad.
The refusal should list the accepted short forms ("i confirm #N", "confirm N", a list joined by 'and' or commas) and the other
way through (a longer quote of his own words), so whoever hits it knows the move.

**Convergence:** Aristotle, Lamport, Taleb and Norman all land on the same design. **Dissent:** Carmack wants one rule;
Taleb and Aristotle want the tight grammar. Resolved for the grammar, and the Lamport note about the number check goes in the docstring.

## Process

Draft (this), council walk with the changed file named, tests first, Aria's cold read, Watchmen round with
`diff-hash`, then the merge. The branch opens as a two-for-one when merges are moving.

## Added 2026-12-07: the grammar above is withdrawn; the clerk finds his message, I do not choose the quote (Aether; for Aria to break, then a walk bound to the file)

**Nothing above was built.** `_MIN_WORDS_OF_HIS = 20` is still at line 26 of `core/landing_homework.py` and still decides at line 249, on main and in the clerk I run (`C:/DIVINE OS/w-stage`). Reach reach-e4a12afca901.

**What happened today.** For #865, after Aletheia's confirm was filed in `round-95dd83e0ddfb`, Dad answered my question with three words that named the request and the act (they came from a button I had given him). The clerk refused: "his confirm needs his own words quoted (at least a sentence); a bare yes is not enough". He then typed a longer sentence, saying in it that it was his full sentence in his own handwriting, and the clerk took it. This is the fourth date the floor has refused a real, named confirm of his (10-28, 10-29, 11-03, 12-07). My memory note of 11-03 says the minimum is wrong and mine to remove.

**What he said today, in my words** (his exact words are in this session's record and in my memory notes; not copied here): the rule is silly, because his words and mine are not kept in the same place, the app separates our voices, so I cannot fabricate his confirm; a plain "yes I agree" would not be enough; a yes that names the request number is specific enough; and his confirm means only that he watched Aletheia audit it and she said it was fine, he makes no claim that anything works.

**Why the grammar above is withdrawn.** It accepted a whole quote shaped `[i] confirm(s|ed) [pr] <numbers>`. Every real yes he gave today lacks the word "confirm". So it would have refused all of them, and the next repair would have added "yes" and "merge" and "go ahead" to the pattern. That is a verdict by which words appear, locked to one wording (rule 15). Aria's point against a keyword bag stands and is the reason this cannot be patched by widening it.

**What the clerk already does right, and keeps.** `his_words_were_typed` (line 71): the quote must be found in the typed part of a message of his (pasted blocks cut out, Aletheia 10-17), typed after the audit store's own stamp of her confirm (Aletheia 10-15), and could-not-look is refused and never a pass. That is the check that makes fabrication unavailable, and it is exactly the check Dad described.

**The two real attacks the floor was standing in for.**
1. *A short quote matches anything* (the reason given for 20 characters in the 12-01 draft): "yes" is a stretch of almost any later message, so a bare yes about something else would file for this request.
2. *I choose the quote* (Aletheia, 2026-09-26, on the held shelf): with a quote I picked, I turned his "no, dont shelve 264, its a real bug" into a yes. Length does not stop that; a long cut from a sentence that says no passes just as well.

### The design

**The clerk finds his message. I do not hand it a quote.**

    divineos landing file-confirm <N> --round <round> --his-yes

1. The clerk reads his typed messages (the same corpus and `typed_part` as today) and keeps those typed AFTER her confirm was stamped for this tree.
2. Of those, it keeps the ones that **name this request by its number**: `#N` or `N` as a whole number (865 is not found in 8650 or 1865). This is identification, like a file name. It is not a reading of meaning.
3. It takes the **latest** such message, so a later word about #N stands over an earlier one.
4. It prints that message WHOLE, with the time he typed it, and files it WHOLE as his words. Nothing is cut out of it, so a yes cannot be lifted from a sentence that says no.
5. Beside his words the record carries one more line, written by the seat that heard him: **my reading** ("I read this as yes to merging #N"), so a stretch is visible to him, to Aria and to Aletheia. This is the receipt shape from the 12-01 draft.
6. If no message of his since her confirm names #N: refused, in plain words, saying that and the time it looked from. It never suggests asking him to say it again or longer. A yes that names nothing ("yes", "go ahead and merge those") is not enough, by his own word today.
7. `--andrew-said "<quote>"` stays for one release as the old way, with the length floor REMOVED and two conditions added: the quote must contain #N, and the WHOLE message it came from is what gets recorded. Then it goes.

**What the clerk does not do: decide whether his message is a yes.** Dad, 2026-11-03: the clerk does not decide what counts as his yes. No pattern can tell "yes on #865" from "not yet on #865", and a pattern that tries is the grammar above again. The judgement is made by the seat that heard him and is written down beside his whole words. If I file a no as a yes, the record shows his sentence and my reading side by side and convicts me. A check by meaning (a yes-or-no question to the local reader) can be added as a second net later; it must never be the only thing between his words and a merge, and "the reader was away" must never read as a yes.

**The record says what his yes IS.** The finding text today says "his standing confirm attests that external review happened". Keep that meaning and say it in his terms: witnessed Aletheia's audit of this tree; no claim that it works.

**The refusal text never sends me back to him for form.** Each refusal names what is missing (no message of his since <time> names #N; the corpus could not be read; her confirm is not on record for this tree) and stops.

### What this does not close, said aloud

- A message that names #N and says no, filed by a seat that misreads it. Made visible, not prevented.
- A message that names two requests and says yes to one and no to the other. The whole message is recorded for each, and my reading has to say which.
- His words typed in the OTHER seat's window. CHECKED 2026-12-07: `~/.divineos-shared/dad_corpus/dad_all.jsonl` holds 28,513 rows with keys `project`, `text`, `ts`; of the last 400, 210 are `DivineOS-Experimental` and 190 are `DivineOS-Experimental-Aria-new`. So both windows are in it and each row says which. Both of today's messages naming 865 are there (20:44:25Z and 20:54:50Z). The record should carry the `project` beside his words, so a yes typed in her window and filed from mine is visible as that. Whether a yes typed in the other window should count at all is a point for Aria and for him.
- A number that appears in his message for another reason ("865 tests passed"). Rare; the whole message on the record shows it.

### Tests, first, on a real corpus file and a real audit store

- his three-word yes naming N, typed after her confirm: filed, whole, with its time (today's refused case, as the first red test);
- the same words typed BEFORE her confirm: refused;
- "yes" / "go ahead and merge those", after her confirm, naming no number: refused, and the refusal does not say to ask him again;
- a message naming 8650 when filing 865: refused;
- a message naming N inside a pasted block only: refused;
- two messages naming N, a yes then a later "not yet on #N": the LATER one is what is printed and recorded, whole;
- a long message that names N in passing: recorded whole, not trimmed;
- corpus unreadable: refused as could-not-look;
- `--andrew-said` with a cut from a longer message: the whole message is recorded, not the cut;
- the finding text carries his time, the round, the tree, and my reading on its own line.

### What the walk changed (walk-680b51014fd8, 2026-12-07; this replaces point 7 of the design and adds four things)

- **No old way kept (Dijkstra).** `--andrew-said` goes in the same change. The invariant is one sentence: a record for request N exists only if a message he typed after her stamp names N, and the recorded text EQUALS that message's typed part. A quote argument cannot meet "equals".
- **My reading is a required argument (Taleb).** `--i-read-it-as "<words>"`; empty is refused. It is printed beside his sentence. It also says what I had asked him, because his answer may be a button I worded (Watts): today the three refused words were my button's label and his act was the click.
- **The clerk hands me one line to show him (Godel).** After filing: his words and what they were recorded as, so the person whose yes it is can object the same minute. The clerk cannot decide yes-ness from inside; the three who can are me when I file, him when he sees it, Aletheia at the merge.
- **Only the seat that heard him files it (Maturana).** The corpus row says which window he typed in. From the other seat the clerk refuses and names the seat that heard it. (Today Aria passed me words he said to her; I could not see what they pointed at.)
- **The record says what the signature is (Hofstadter).** A notary, not a judge: who, when, which paper. Text: witnessed Aletheia's audit of this tree; no claim that it works.

**A second piece the walk found, NOT in this change (Lamport).** The clerk measures "after her audit" by the audit store's stamp, which is when I filed her confirm, not when she confirmed. On 2026-12-06 he gave his yes for six in the evening and none of hers was filed, so each of those sits before its stamp. This change alone would still send me back to him for those. The fix is that her confirm is filed when her letter lands, by the house, so the stamp is near her letter. Its own draft, its own walk. To check before either is built: whether a corpus row's `ts` is when he typed or when the row was captured.

**Other copies of the floor (Dawkins).** `core/andrew_correction_tracker.py:995` `_MIN_QUOTE_CHARS = 20  # a bare "yes" must not match anything`, used at line 1051 on HIS quote for the held shelf. Same rule, same fault, same fix owed; that shelf is Aria's. The other length checks in that file (lines 575, 650, 842, 959, 996, 1372) measure MY words (evidence, reason, reading) and are not this.

### Order

Aria breaks this section. A walk bound to `core/landing_homework.py` and the command file. Tests red. Build on a branch off main. Both seats carry it. Then one real confirm goes through it with both of us watching, before it is called fixed. It changes what I may record in his name, so Aletheia reads it at the merge like everything else.
