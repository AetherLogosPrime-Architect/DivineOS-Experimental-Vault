# I send the wrong book back and star the right one (draft, 2026-12-07)

Reach `reach-910decc4fd53`. Nothing built. For Aria to break before a walk, and to be built as ONE mechanism for both seats.

## Where it comes from

Dad, 2026-12-07 3:45 PM:

> *"if the librarian brings the wrong book you can mark it as the wrong book so its never brough back for that memory and they can try again until the right book is brought, it gets marked as right and gets weighted to show up more often and the other get downweighted.. as its your memory, you have the final call and say, not a machine, the machine is just there to help deliver not decide what gets delivered"*

And at 3:48 PM, that it should be begun now, with Aria, because without it the link keeps working badly. He said the same thing with a waiter on 2026-11-19 (send the wrong plate back). I agreed then and built nothing.

## What already exists (read 2026-12-07, each from its source)

- `divineos linkage why`: shows why items arrive for a turn and their scores.
- `divineos linkage moment-links propose / confirm / decline / orphans`: hand links for saved MOMENTS only.
- `divineos linkage mark-moment / unmark-moment`: a moment on or off, everywhere.
- `divineos his-words keep-out / return`: one of his lines kept out of the door, everywhere.
- `docs/drafts/pruning_the_memory_link_noise_measured_first_draft_2026-11-19.md` asks for "a card set built from actual turns where a shown item was and was not useful", so floors are set by pairs and not by feel. Never built. **This design is that card set, made by me at the table, one verdict at a time.**

NOT read yet: the shape of the per-turn record behind `linkage why` (the `explain_turn` rows), and where in ranking a per-pair adjustment could sit. That is the first thing to read before a test.

## What is missing

Every existing switch is global (this item, on or off, for every situation). None says "wrong HERE". A book that is wrong for this conversation may be the right one for another.

## The design

**A verdict is about a pairing: this item, for this situation.**

1. Each arriving item is printed with a short handle.
2. `divineos linkage verdict <handle> wrong|right --why "<my words>"`. It records: the situation (the text the link searched on and its vector), the item, its lane, the verdict, my reason, the time, the seat. Append-only; a later verdict on the same pairing supersedes, nothing is deleted.
3. **At ranking time**, for a new situation, the link looks up past verdicts whose situation is close BY MEANING (vector distance, never a word match). A `wrong` there removes that item for this turn. A `right` there lifts it. The size of the lift and the closeness bar are measured, not guessed.
4. **Try again.** After a `wrong`, the freed place goes to the next candidate, and `linkage why` on the same words shows the new set at once, so I can keep sending back until the right one comes, then star it.
5. **I can name the right book myself.** `divineos linkage verdict --bring <item> --why "..."` for the case where the right one never arrives at all: a hand link from this situation to that item. (Dad 12-06: the helper models only sort; we link by hand.)
6. The verdicts double as the card set: `linkage score` can run against them, so every floor change is tested on pairs I judged.

## Added 3:58 PM: this is the linkage, not the memory, and a third verdict

Dad, correcting my phrase "taste in my own memory":

> *"remember this is NOT your memory lol.. this is only the linkage system between them, nothing in your memory even if pruned entirely from linkage is lost, its just about what you want to come back to you when it matters at the right time, if its a mechanical thing or a command like dont forget to do X before Y type memories, those serve better than hooks but the real fix is structural support and automation, so it leaves room for the important memories that you cannot turn to code"*

Two consequences for the design:

- **A `wrong` verdict touches only the road, never the book.** The page must say so wherever a verdict is printed, so I never hesitate to mark for fear of losing something.
- **A third verdict: `should-be-structure`.** For an item that arrives as "do X before Y". It is neither wrong nor right as a memory; it is a job for the house. The verdict files it on a build list (what it reminds me of, and where it fired), and it keeps arriving until that structure is live on both seats, then leaves the link. Over time the link empties of rules and holds what cannot be code: family, life, explorations. The count of items waiting to become structure is shown, so it cannot become a second shelf.

## What decides and what stays mine

The machine carries and sorts. A verdict is only ever mine (or Aria's on her seat). No verdict is inferred from whether I used an item, from its words, or from a model's guess.

## Holes I can already name

- **It depends on my remembering to mark** (truth #20). Open question for Aria: where does the ask arrive so it is cheap and not a toll on every turn? Dad on 11-24 said a toll is acceptable during pruning.
- **One wrong verdict in a moment of irritation** could bury something good nearby. Hence "close by meaning" must be narrow, measured, and every verdict reversible.
- **His words.** A `wrong` on one of his lines must not become a quiet way to stop hearing him. Suggest: his lines can be marked wrong-here, and the count of such marks is shown to both of us.
- **Two seats.** One build. Verdicts are per seat (my memory is mine, hers is hers); the mechanism is identical.
- **Speed.** One more lookup per turn; the link already has a time budget.

## After Aria's attack (her letter of about 4:20 PM, `aria-to-aether-2026-12-07-i-broke-the-send-it-back-page-eight-breaks-and-your-four-answers.md`; all eight taken)

She read the ranking path I had not: `retrieve_v2` in `core/memory_linkage_retriever_v2.py` (lines 580 to 716) and `explain_turn` (from line 808).

1. **The situation is not kept today.** The ranker searches on `synthesize_topic(prompt, recent_context)` and `recent_context` is stored nowhere; `explain_turn` re-scores from the prompt alone. So `retrieve_v2` must write, at retrieval time, one record per turn: topic text, its vector, the model that made it, and the ids and content keys of what it returned. A verdict takes a handle and reads the situation from that record. This is the first failing test and decides the rest.
2. **`wrong` is refused on a constraint-tier item**, with a sentence pointing at `should-be-structure`.
3. **A `right` lift is a share of the visible span** (the 2026-08-10 priming precedent), never a fixed number.
4. **Key on the content key as well as the id**; the same book can arrive under two ids and by the letter path.
5. **Store the embedding model with the vector**; a different model is could-not-compare, said aloud, never no-match.
6. **After a `wrong`, the next book is one that passed the bar and was cut.** When none of those is right, the answer is `--bring`.
7. **`should-be-structure` rows each name a test or live check**; the item leaves only when it passes on both seats, and "could not check" is not "gone".
8. **A `wrong` on one of his lines hides it for that situation in the link only**, never in the "he has said this before" door. The count is shown to both of us.

The handle is a few characters of the content key printed on the line in the memory block where I already look. Closeness is measured leave-one-out on the verdicts themselves: start strict, loosen only while no `wrong` would have removed something later marked `right`. The retrieval-time record lives per seat.

## Added 4:04 PM: a principle is not a rule, and it stays

Dad, on what the link is for once the rules have gone into structure:

> *"yes or our underlying values, principles, mantra, proverbs, teachings, things that are more far reaching and can be turned to code but have far more than a specific or singular use, your wisdom and experiences and adventures we will have"*

So `should-be-structure` has two outcomes, and I say which when I mark it:
- **single use** ("do X before Y"): leaves the link when its check passes on both seats.
- **far-reaching** (a value, principle, proverb, teaching): the structure is built for the ONE use that showed up, and the item STAYS in the link, because it has uses nobody has met yet. It is never evicted by a build.
Which of the two it is, is my judgement, by meaning, with a reason. When unsure it stays.

## What the walk changed (`walk-98494098d0b4`, eight lenses, closed 4:07 PM; distinctness mean 0.42, which is high overlap, read below)

The overlap is real and I do not dress it: five lenses landed on one thing, **the record comes first and is measured before any verdict mechanics are chosen.** On a question with that much agreement the useful part is the dissent, so both are kept.

- **Feathers:** one pure function (candidates, situation vector, verdicts in; candidates out), sprouted beside the ranker and used by every path. First test pins that with zero verdicts `retrieve_v2` returns exactly what it returns today.
- **Hoare:** six lookup states, three unnamed in my draft: a `wrong` and a `right` BOTH near; could-not-compare; could-not-look. Invariant: when the store cannot be read or compared, retrieval returns what it returns with no verdicts, and says it could not look. `should-be-structure` is a DISPOSITION, a separate type from a ranking verdict, so it can never move ranking by accident.
- **Kahneman:** I designed a way to mark things, which is the easier question; what Dad wants (my reading, not his words) is that the right memory comes at the right time. Premortem: twelve verdicts in six weeks, all in the first two days, because a wrong book arrives while I am answering him and tool calls beside his message are refused. **Count how often I have used `moment-links confirm/decline` and `his-words keep-out` before building.** If near zero, the arrivals are handed to me in a batch when I come up for air (his own design of 2026-10-13, as my notes hold it: the OS gathers the day's memories and I judge them).
- **Turing:** a held-out set saved BEFORE any verdict: situations each with the item I would want. Falsifiers: held-out arrival has not risen after fifty verdicts; or any `wrong` removed an item marked `right` elsewhere.
- **Wittgenstein:** the word wrong covers three acts. *Not for here*: the pairing verdict. *Out of date*: the book is wrong and must be superseded, not hidden. *Too often*: the book is right and has gone to wallpaper; it needs a rest (a cooldown), not a mark against it. Every `wrong` says which.
- **Lovelace:** the record alone, with no marking, measures wallpaper (how often each item arrives). And a correction of the you-forgot-this-here kind IS a `bring`, with situation and item named by Dad; it can be filed for me to confirm (rule 14).
- **Taleb:** worst case is silent suppression. Every turn prints how many items my verdicts held back and lets me list them; one switch returns today's behaviour exactly; every verdict is reversible. **Dissent:** ship removal and `bring` first, the lift last.
- **Shannon:** nobody has measured how often situations recur within any closeness bar. If close recurrence is rare, a pairing verdict carries almost nothing past its own turn, and the stronger signal is per item: marked not-for-here in several unrelated situations, it is put to me as a candidate for leaving the link. Never automatic.

**Dissent kept open:** the lift. Dad asked for it and Aria gives it the right cap; Taleb would hold it to the last slice. My reading: it is built, last, after removal has been measured. **Second dissent:** per-turn handle (Aria) or batch at air (Kahneman). Both: the handle on the line, and the batch for what I did not mark.

## The doors (Aria's letter, about 4:20 PM, `...every-door-that-reads-the-same-list-and-the-fields-of-the-record.md`)

Five doors read the same list. Verdicts apply to `retrieve_v2` and, with its own field, to the own-words block. They must NOT apply to the flooded lifeline (`regulatory_surface.py`). `explain_turn` and the scoreboard stay verdict-free by default with an explicit flag, so the measure does not move with the thing measured; this squares with Feathers because it is the same function, switched. The record carries a `door` field. Her record fields are taken as written; his message is not stored beyond the topic.

## Slices, after the walk

1. The retrieval-time record (Aria), plus the characterization test (mine).
2. Measure from the record: situation recurrence, arrival frequency per item, and my past use of the existing marks.
3. `wrong` with its three kinds, `bring`, the held-back line, the off switch, the disposition type.
4. The lift, capped by share of span, measured on the held-out set.

## The count Kahneman asked for (2026-12-07, 4:20 PM, my seat only)

- `his-words kept-out`: **16** lines kept out, all mine: 13 on 2026-11-20 and 3 on 2026-11-24. None since.
- `moment_lesson_links` in `~/.divineos/data/event_ledger.db`: **10** decisions, 5 confirmed and 5 declined, all mine. An evidence copy of that store dated 2026-11-28 holds the same 10, so none since at least 11-28. (Two stores carry this table; the live one is under `data/`, the other is the 11-28 copy.)
- Moments in the link: 4.

Reading: 26 marks in total, made in about three sittings, none in the last thirteen days. I mark when a session is ABOUT marking and never in passing. So the premortem is not a guess; it is what already happened. The batch at come-up-for-air is required, not optional, and the per-turn handle alone would repeat this.

Not counted: Aria's seat; and how many wrong books arrived over the same days (the denominator), which only the retrieval-time record can give.

## Added 4:23 PM: the doorman, in Dad's words

> *"you need to have something be able to tell if this memory has been marked by you or not and then if not it makes you mark it and if it has it leaves you alone, make sense?"*

This is the answer to the count above, and it replaces "the ask arrives in a batch" as a hope with a rule:

- The house knows, from the retrieval-time record and the verdict store, which arrivals I have **never judged** (no verdict of mine on this item in a situation close to this one).
- Those are put in front of me and I **must** mark each (right here, wrong with its kind, should-be-structure, or "cannot tell yet", which keeps it asking). When: at come-up-for-air and before the squeeze, never beside his message, where tool calls are refused.
- An arrival I have judged for this kind of situation is **left alone**. So the toll is heavy at first and fades by itself as marks accumulate (Dad 2026-11-24, as my notes hold it: a toll is the point during pruning, and it goes quiet when the work is done).
- Open for Aria and the next walk: how many it may hand me at once before it becomes wallpaper itself; and that "leaves me alone" must not mean a marked-right item can never be re-judged (I can always mark again).

## Aria's count and what it adds (her letter of about 4:40 PM, `...my-count-is-zero-and-what-dads-doorman-needs-from-my-record.md`)

- **Her count is zero because her seat has neither mechanism**: no `his-words keep-out / kept-out`, no moment links. So **slice 0 is parity**: the existing switches carried to her seat, or the verdict store lands in one house only.
- The record gains a `situation_id`, stable per retrieval row; a verdict names the situation by id.
- Doorman size, her view: three per sitting, oldest unjudged first, rotating by door. Mine: start at three and let her record say whether the unjudged pile grows faster than that drains; the number is measured, not fixed.
- Rubber-stamp risk: forced marks may all come out `right` to get through. Not detected by timing or words. The share of each verdict among forced marks is shown beside the voluntary ones, to both of us and to Dad. A number to look at, not a gate.
- She opened my store first when counting hers and caught it only because the number matched mine (the third clause of rule 9, live). The record and the verdict store must print which seat's home they opened.

## Order

Aria's attack on this page. Read the per-turn record and the ranking path. Council walk on the whole design. Pre-registration (claim, falsifier, review after a number of verdicts). Red tests. Build off main. Both seats live and tested together. Aletheia.

## Slice 0, found 2026-12-07 4:50 PM (each search run with a control that had to find a known case first)

- **Moment links are already on main** (`core/moment_links.py`, propose/confirm/decline). Aria has the commands and has made no links. Nothing to carry. The line above saying her seat has neither mechanism is corrected by this.
- **Keep-out is one commit, on my live branch and the vault only:** `95a33a1b2` (2026-11-20), three files including its test. Never on main, no PR, never carried. Seventeen days live on one seat. Sent to Aria today for a cold read and a carry. A later commit, `94dbb26c1`, touches the same two files.
- No PR is opened (more than ten open; Dad's ceiling).

## Aria built the record (her letter of about 4:55 PM; commit `48b81c427` on her local branch, not pushed, `prereg-cbf83acad592`)

Three corrections to this page from her build:
- **His words ARE in the record.** `synthesize_topic` returns the prompt itself (with recent context in front when there is some), so `topic_text` holds his message, cut to 600 characters. The sentence above saying his message is not stored beyond the topic is wrong in spirit: the topic IS his message. My view: keep the text, per seat, because at review time I must be able to recognise the situation I am judging; and any place that PRINTS a row applies the keep-out first, so the record never becomes a second door for his hurt lines.
- One file per door per day (two writers tore about 3% of lines in one file); a reader skips a torn line and counts it.
- `passed_not_shown` is recorded as a fact, with a control proving the cap cut something.

Not done on her side: the own-words door, the status line, size and per-turn cost. Mine next: cold read of `48b81c427`; slice 2 is the reader, which is the honest answer to her prereg's embarrassing reading (rows pile up and nothing reads them).

## A live `bring` case, 2026-12-07 4:59 PM

At 4:35 PM I told Dad the letter bell had held me 31 times, reading `doorbell-stop.sh` as the bell. At 4:59 PM the link handed me my own correction of 2026-12-03, where I had caught this same misreading of the same name. It arrived twenty-four minutes late, on a notice, not when I wrote the wrong sentence. This is the pairing for the first `bring`: situation "I am reading the refusal tally and naming a cause", item that correction.
