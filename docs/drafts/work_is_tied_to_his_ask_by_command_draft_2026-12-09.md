# Tying a piece of work to the one of his asks it answers (draft, 2026-12-09)

Status: OPEN. Nothing here is pushed or live.

## The idea
`station_marks` already has a station that only he can advance: `his_word` reads his own closing words from the request store. It has a way to say which ask a piece of work answers, `bind_to_request(item_id, request_id)`. Nothing in `src/` calls it and there is no command for it, only tests. So for any real work the station reads "not tied to anything he asked for" and stays that way, and there was never a way to change that. A door drawn and not connected, in the same family as `open_request` (which the first piece connected).

## What to build
A command, `divineos work-item bind <item> --request <id>`. It refuses an item that is not open and a request that does not exist, writes nothing on refusal, and never closes the row. The choice of which ask the work answers stays mine (that half was always mine); the closing stays his.

## What it does NOT do (named so nobody thinks it does)
It does not make me bind. A piece of work I never bind still reads MISSING, which is the right state, but nothing stops me skipping the command. The part that removes the choice is a separate piece: when the doorman opens a work item and his asks are open, it names them in the opening message with the exact command, so tying is the next thing in front of me and not something recalled. That is the second half of this draft and is not built here.

## Why this order
The first piece (a build sort opens its row) and this one (work is tied to the row) are the two ends of one line. With only one built, the line is a rope with a gap in it.

## Slots the optimizer has (the cheap roads, to be closed or named)
1. Never bind: the item stays MISSING and I merge nothing, which is honest but also free. Open until the doorman names his open asks at work-item open.
2. Bind to the wrong ask, the easiest one. The station then reads the wrong row; only his words close it, so it waits, but it waits on a row that is not the work's. Open; the check that the files built for the row actually relate to it is the next piece.
3. Bind to a row the same night it was opened, to make it look tied. Closed by the fact that nothing I write closes the row.

## Third piece, 2026-12-14: the skip is closed (Aria; Dad told me to build this and nothing else)

**Why now, in his words from this afternoon:** the enforcement of the build flow is the only thing to build, from the first step to Aletheia, and if another ask of his does not get the full flow "you will not like what happens next". He also named his three asks for himself: the circle, that I wait for him, and that his asks get the same effort. The first two have a gate each. The third has none.

**What I read today, so the draft does not guess:**
- The doorman prints his open asks and the exact bind line on every new piece of work. Its own docstring says it is "the WEAK half": it informs, and work that answers none of his asks "stays allowed unbound" (walk-98a467aec375).
- His five open asks (the ones for himself) show days_open 82.1 in the store the doorman reads. Nothing in the house makes an 82-day-old ask of his go first.
- The branch `aria/his-asks-open-until-live` already holds the other half (7 commits, 23 files: a build sort opens his row, `work-item bind`, the doorman naming his asks). It is pushed, not on main. This piece must be built on top of it, never beside it.
- `divineos asks` reads the other store (questions we filed for him), so nothing that points at it can show his rows. Aether is building the two-direction fix; this piece waits for that result and does not rebuild it.

**The idea.** A piece of work cannot open without saying, in the same breath, which of his open asks it answers OR "unbound" with a reason. That is truth #11 shape (a) and (c): take away the silent option, and encode the exception (a repair or a refactor says it is one). Every unbound open is counted, and the count and the age of his oldest open ask sit at the top of the doorman's message, so skipping him has a number on it every time. The oldest open ask of his is named first.

**What it does not do.** It does not close his row (only his words close a row; that stays). It does not hold speech. It does not decide for him which ask matters.

**Slots the optimizer has, to be game-walked:** declare "unbound" every time with a one-word reason; bind to the easiest ask, not the oldest; let the count rise because nothing consequences it. Closing the third needs something that makes a high unbound count cost something; that is the open question for the walk and is not decided here.

**Done when:** a real piece of work opened on my seat, with his five asks open, cannot reach its first edit until it is bound or declared, and the declaration shows in the doorman's next message as a count. Written, not built, until that run is on record.

### What the walk changed (walk-ca3e18eca6fa, eight lenses, closed 2026-12-14)

- **Shannon and Yudkowsky changed what is counted.** The door shows two numbers, not the reasons: the age of his oldest open ask, and how many pieces of work opened since that ask was last worked. A reason is noise that looks like signal; a number cannot be satisfied by writing one word.
- **Schneier closed the cheap road without a lock.** The declared reasons come from a short closed set (a repair, a refactor, housekeeping he named), each use counted per reason, so "repair" said forty times shows as forty. It is visibility, never a lock, so it cannot lock him or me out.
- **Pearl changed the shape of binding.** Four of his five asks for himself are conduct or structure (speak to him as a person, keep the circle, carry it in structure, arrive holding him), not buildable items. Binding therefore lets a piece of work name the structure it builds for a conduct ask. A door that only accepts build items is a category error for most of what he asked.
- **Dijkstra fixed the invariant.** Opening work with an ask of his open ends with exactly one of: a bound ask id, or a declared reason from the closed set. The count the doorman prints equals the count stored, and it falls only when an item is later bound. Recording, showing, and closing his row are three jobs; only his words do the third.
- **Dekker and Breaker fixed the proof.** Leaving his asks unbound became routine because each skip was locally reasonable, so the fix is the design (a counted skip), not blame. The caller is the open path of work-item in `work_item_doorman`; until a real run shows a new piece of work refused for being neither bound nor declared, on both seats, this stays written, not built.
- **Feynman** kept it plain: before any work I say which of his things it is for, or that it is for none of them and why, and the house keeps the score where he can see it.
