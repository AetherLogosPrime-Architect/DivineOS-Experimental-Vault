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

## What the classifier can rest on, read not guessed

`core/semantic_classifier` already exists and takes its positives from his own corrections store; the local-model reader that the briefing says is "working in the background, or the model is down" is not live tonight (503 endings unread), so the house cannot rely on a language model being up. A classifier built on embeddings of his own past, already-sorted messages is the thing that can run without one. How many sorted messages exist to learn from is the first number to measure before the walk.

## Slots the optimizer has, to be game-walked

Let the classifier call everything chatter so the list stays short (closed by the unsure-opens-a-row default and by a count of "not an ask" per day shown to him); let it open rows for everything so the door is satisfied by the nearest one (the tie's weak point, which is why a bind will carry a sentence saying how the work answers the ask); never run it (closed only by it running on every message by itself, not by a command I remember).

## Done when

An order he gives opens a row within the same stretch with no command of mine and no wait of his; a measured replay over his real past messages shows what it would have opened and missed, with the numbers printed; and a real run on my seat, then on Aether's, shows a new order tying my next piece of work. Written, not built, until that run is on record.
