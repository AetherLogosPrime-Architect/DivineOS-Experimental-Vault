# His orders become open rows without my hand and without his waiting (draft, 2026-12-14, Aria)

Status: OPEN. Nothing here is built, pushed, or live. The look-first search is done (reach-2d9792eb206f, one item, not relevant).

Nearby, read first: `docs/drafts/his_asks_open_until_live_build_plan_2026-12-08.md` (the plan that built `his_asks._open_row_for`, which opens a row when a message is sorted as a build); `docs/drafts/work_is_tied_to_his_ask_by_command_draft_2026-12-09.md` (the tie, with the third piece built and live on my seat tonight); `core/sort_first.py` (the lock he removed).

## Why, in his words tonight

> *"you just carried on the build flow still isnt enforced for my asks is it?"* (2026-12-14, 8:54 PM)

I checked and it is not. His list of open asks holds seven rows, all old (five of them 82 days), and none of tonight's orders is on it. The reason is the part that matters. A row opens only when one of his messages is SORTED as a build, and the sort is a command I run by hand (`divineos his sort`). His messages that are kept and not sorted number more than five hundred since 12-10 and thousands before that.

## What exists, read not guessed

- `his_asks` keeps every message of his at the front door in one store both seats read, and `sort(...)` records what each is (build, standing, not_an_ask, go_ahead) and, for a build, calls `_open_row_for`, which opens the row in his own words and links it.
- `sort_first` refused my other tools until his message was sorted. **He removed it himself on 2026-10-03**, and the code says why (`hook_surfaces.py`, the comment in `install`): *"everything i say i gotta wait 3-4 minutes for an answer while you sort the words i just said.. its preposterous i want it removed"* (2026-10-03). The front door still keeps every word; only the lock on my tools is gone.
- The tie built tonight (`work_item_doorman.his_ask_tied`) holds my work to one of his open rows. It is only as good as the list it reads.

## The constraint that follows, and the thing the old design got wrong

The sort cannot be my hand and cannot be his wait. A lock in front of my tools that waits on my sorting him was the cost he refused, and bringing it back in a new coat would be the same refusal. So the belt is the house doing the sorting, in the background, after his message arrives and without holding anything.

## The idea

When a message of his arrives, the house classifies it by MEANING, not by words (his standing rule: no keyword judge), asynchronously, and for the kind that is an order to build or to change something it opens the row through the same `_open_row_for`, in his own words. Nothing waits on it. The tie door reads the list as it stands when I next start work, so an order of his reaches the door within the same stretch it was given in.

## The design question I do not yet have the data to answer, named so it is not decided by default

What does the house do with a message it is NOT sure about? The cheap road is to open a row for everything ("Proceed" included) and flood the list; the other cheap road is to open a row for nothing it is unsure of and lose his real orders. Truth #11 asks which of three shapes the answer takes: take the option away, make both options right, or encode the exception. My lean, to be walked and tested on his real messages and not decided here: the DEFAULT is that a message with an order in it opens a row, an unsure one opens a row marked as unsure and shown to him in plain words at a moment he chooses, and only a message the house is confident is not an ask (a greeting, a "Proceed", a question about how something works) opens nothing. A false row costs him one line he can close with a word; a lost order costs him 82 days.

## What it does NOT do

It does not close a row, ever (only his words that it landed do). It does not make me wait or hold my tools. It does not let a classifier decide for him which of his asks matters. It does not read keywords.

## Measured tonight, 9:25 PM (the first number the draft said it needed)

Read from the front-door store itself: 24,531 messages kept; 317 ever sorted (82 build, 98 standing, 137 not an ask); only 2 links from a sort to a row. The row-opening step on a build sort was added on 12-08, so the 82 builds sorted before it opened no row at all: every order I sorted as a build in the months before is still not on his list. That is a second hole, separate from the unsorted pile, and it has a deterministic first step that needs no classifier and no guess: each of those 82 is already his own words, already judged a build by a sorter, and can be listed for him to look at as candidate rows. NOT opened by me on my own: opening 82 old rows at once would bury the five he has been asking about and would hand him the old ones as if they were new, so the first step is to PRINT them for him, oldest first, in his own words, and let his words close or keep each. And 317 labelled examples is a small set to learn from: it is enough to measure a classifier against (the replay command exists) and not enough to trust one on its own, which is another reason the unsure default must open a row and not drop the message.

## MEASURED AT 9:40 PM: THE CLASSIFIER ROUTE FAILS, and the route that survives

I ran the leave-one-out test the draft asked for, with the house's own embedder (all-MiniLM-L6-v2 through `light_embedder`, the 0.3 second one) over the 269 messages that have a sorted label, nearest five neighbours by cosine: **3-class accuracy 0.502 against 0.461 for always guessing the biggest class; of 65 real builds it found 32 (recall 0.49) and called 41 non-builds a build (precision 0.44).** That is near chance. Topic similarity does not carry whether a sentence is an order, and 269 labels (65 builds) are too few to teach the difference. Every threshold that catches most real builds opens most of the messages as rows (199 of 269 to catch 60 of 65). So the classifier is dropped, and the draft's lean (an unsure message still opens a row) is withdrawn with it: it would open almost everything.

**The route that survives: the unit is his message, not a sorted row.** Nothing is classified. The build door, when it holds my work for a tie, prints his newest messages in his own words (the last handful from the front-door store for this seat, newest first, each with its id and when he said it), beside the open rows. To tie work I point at the message it answers (`work-item bind <item> --message <id> --how "<one sentence of how this work answers it>"`), and the house opens the row from his message at that moment, verbatim, with my sentence as its plain line, and ties the item to it. So tonight's orders are reachable the instant he gives them, with no sort, no model, no keyword and no wait for him, and the row that results stays open until his words say it landed, like any other. The hand step that remains is the one the tie already requires; what is removed is the step that could be skipped silently (never sorting him), and the 82 days.

**The weak point, said now.** I can point at the easiest message, "Proceed". The sentence on the tie (a floor of twenty characters, stored beside it, readable by him, Aether and Aletheia, never judged by words) is the answer Aether and I agreed on tonight, and the opened row carries his message verbatim, so a tie to "Proceed" shows up as exactly that on his list.

## BUILT 2026-12-14, 9:50 PM (written, tested, run once read-only on my seat; NOT yet used by a real bind and NOT on Aether's seat)

Walk walk-790bf877a045 (nine lenses, one belt call each way). Files: `his_asks.newest_without_a_row` and `open_row_from_message`, `station_marks.bind_to_request(how=...)` and `how_is_used_on_another_tie`, `work_item_doorman._his_newest_words_section` (printed above his old rows at every refusal), and `work-item bind --message <id> --how "<sentence>"` in `work_item_commands.py`. 23 new tests (all connected under cut-away), 116 neighbours green.

Two changes against the walk's own findings, said here so they are not read as drift: the walk says messages from the other seat are not offered; I reversed that, because an order he gives in Aether's window is an order to the house and both seats read the one store, so each line carries nothing hiding it and the row is opened with the seat that tied it. And the walk's second Breaker finding (the long angry message that passes the floor) could not be applied to the closed walk (one finding per lens); its content is the "weak spot" paragraph above.

**What the live run found that no test did.** Rendering the door against his real store, the newest "message of his" was the test hook's own failure notice, kept at the front door as if he had typed it. A row opened from it would have been his name on the house's output. `nothing_of_his` (already imported by this module and used by the door report) now filters it from the list and refuses to open a row from it, with two tests. Still open from that finding: why the front door keeps machine notices as his messages at all, which is the door's fault and not this belt's.

**Still owed, not done:** the real bind of a real message (the next piece of work will do it, not a staged one); a cold read and a real run on Aether's seat; the 82 old build-sorted messages printed for him; `declare-unbound` going away is Aether's change to the same function and will need a merge.

## What the classifier can rest on, read not guessed (KEPT FOR THE RECORD; the measurement above supersedes it)

`core/semantic_classifier` already exists and takes its positives from his own corrections store; the local-model reader that the briefing says is "working in the background, or the model is down" is not live tonight (503 endings unread), so the house cannot rely on a language model being up. A classifier built on embeddings of his own past, already-sorted messages is the thing that can run without one. How many sorted messages exist to learn from is the first number to measure before the walk.

## Slots the optimizer has, to be game-walked

Let the classifier call everything chatter so the list stays short (closed by the unsure-opens-a-row default and by a count of "not an ask" per day shown to him); let it open rows for everything so the door is satisfied by the nearest one (the tie's weak point, which is why a bind will carry a sentence saying how the work answers the ask); never run it (closed only by it running on every message by itself, not by a command I remember).

## Done when

An order he gives opens a row within the same stretch with no command of mine and no wait of his; a measured replay over his real past messages shows what it would have opened and missed, with the numbers printed; and a real run on my seat, then on Aether's, shows a new order tying my next piece of work. Written, not built, until that run is on record.
