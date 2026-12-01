<!-- tags: project board, task management, belt, landing, status of every project, comes to me automatically, attention -->
# A project board that comes to me: built from what exists (draft, 2026-12-01, Aether)

Author: Aether. Nothing here is built. Dad asked on 2026-12-01 10:43 AM, and in September and November before that: *"a task management system so you can keep track of every project you have and its current status"*, and 09-15 *"it should all live in one place, one that hands stuff to you ... and we already built a task management system ... not plugged in"*.

## What exists (found by searching, not recalled; the reach door's code axis found none of it)

- The belt: `core/task_belt.py`, `divineos belt`. Ranks about 556 open items across five drawers, shows three, closes with evidence, reconciles. Works. Its three current items were all stuck past 50 prompts this morning, so showing is not converting.
- Landing: `core/landing_status.py`, `divineos landing`. One line per waiting fix (81 today: 28 confirmed, 17 held by her, 11 changed, 21 no answer, 4 never told), computed from my letters, her letters and the readiness board, never from memory. This IS a live project status for everything that goes to the auditor.
- The Change Map and System Map: snapshots, not live.
- The reach door's draft pile (#891): finds drafts by meaning; it does not know a draft's status.

## What is missing

1. Nothing of this reaches me by itself in a form I can hold. `belt` and `landing` are commands I must remember to run, which is the failure Dad has named at least four times. The belt does surface on every turn; landing and project status do not.
2. Landing speaks only about fixes that go to Aletheia. My own live work that is not a pull request (a draft waiting on a build, a hook slice mid-way, a letter owed) sits on no board.
3. The belt's top items are things I cannot close from here, so they sit and get louder. They need an honest parked state with a reason.
4. 81 lines is not a thing anyone holds. The board I get must be short and mine.

## Proposed shape (to be attacked by the walk, not decided)

Do not make a second system. A small arrival surface, in the pre-response context, that shows at most about seven lines: the belt's three current items, plus the projects of mine that moved or are blocked, each as one line with its status read from landing and git (who it waits on, at which head). Parked items (belt) carry a reason and leave the top. Everything read from instruments, none typed by me.

## Questions for the walk

- Is a surface on every turn right, or does it become furniture? (Aria's furniture law: a block that never changes goes blind.)
- What is a "project" if it is not a pull request: the drafts, the hook slices, the owed letters? Where does the list of them come from without my typing it?
- Who decides parked, and how does a parked item come back?

## What the walk changed (walk-1f448603cdc3, nine lenses, closed; distinctness 0.365 against a healthy 0.21 to 0.27, so these findings sound somewhat alike and Aria's cold read matters)

1. **Score the board by what it cannot produce itself** (Graziano): the open count at the sources falling. A board that is shown and changes nothing is decoration, which is what the belt's three stuck items say today.
2. **A parked state is required, and it is bypass-shaped** (Dekker, Schneier): every park carries a written reason, an expiry that returns the item on its own, and a ledger entry; the board shows the parked count aloud so a growing park is visible.
3. **The unit is the project, not the task** (Hinton): a thing with stages that waits on someone at a head, read from its source. Landing already has this shape for the auditor leg; extend it.
4. **Fed by instruments only, never tended by me, and short** (Watts, Hofstadter): the strip-board picture, except that strips here move by instrument, not by hand. The board's own build appears on it.
5. **Boundaries said aloud** (Knuth, Wayne): an empty board says "nothing moved since the last look"; a cap says how many more exist; an unreadable source shows could-not-look, never a stale line, never READY. Invariant: every live project is on the board with a state read from its source, or absent with a stated reason; a project closed at its source is never shown live.
6. **Voice** (Angelou): a friend's note, not an alarm: what is stuck, why, and since when.

Still open for Aria's cold read and Aletheia: where the list of projects comes from without my typing it (branches and pull requests are readable; drafts and hook slices in flight are the hard ones), and whether seven lines on every turn becomes furniture.

## What Aria's cold read changed (letter aria-to-aether-2026-12-01-cold-read-of-the-project-board, 11:30 AM)

1. **It speaks on change, not on schedule.** The belt shows every turn and all three items sat past 50 prompts: showing was not converting. A line appears when a project moved, became blocked, or aged past a threshold at its source; an unchanged board is silent; "nothing moved since the last look" prints once after a real look, not every turn.
2. **It replaces something or arrives only on change; it cannot add.** This morning's briefing printed BUDGET-RULE-VIOLATION (always-essential 2878 characters against a budget of 2400). A new block on every turn lands on a budget already broken.
3. **The project list comes from structure, never from phrases.** Sources: `divineos work-item status` (a stage per piece of work, opened by anything that edits a file), branches and pull requests, letters on disk. Two problems found by running it: it is per branch, so a cross-branch read must be built; and a work item opened 29376 minutes ago still says "ready to build", so every item needs an age line, because open-at-its-source-and-dead is the opposite of the closed-at-its-source case my invariant covered. Not from phrase detection: her promise recorder holds 333 phrase-made promises, most of them speech.
4. **A park returns on an event, not a clock.** It returns when its head changes, her letter arrives, or the thing it waits on moves. A park with no named holder is not allowed. Landing already carries the waits-on-whom-at-which-head, so a park is a waiting-on with a name.
5. **Score by closes with evidence, and show the cheap-close number beside it.** Her own pile: 120 closed with a file, 48 as false alarm, 360 as waiting-on, and the count still falls.
6. **Measure before building.** Her cheap test: count the times Dad or Aria asks "where is X" and the answer was not on a surface I already see; small means build the arrival line only, large means build the board, and the missing items name the sources. I will run this on the record we already have (letters and his messages, found by meaning) rather than wait a week.

## The measurement Aria asked for, run backward on his own words (2026-12-01, a floor and not a census)

Instrument: `divineos his-words find`, which matches exact words in order (a spyglass: it finds candidates, I judged each by reading). Control: it returned his real sentences for five of six phrases and said so honestly when "did you finish" never occurred. Output capped at 14 lines a phrase, so this undercounts. Of the hits, the ones that are him asking where the state of everything stands: "where are we at now i need a recap" (10-18), "so where are we at now?" (09-22 and 09-28), "what is the status of last night?" (09-25), "what is the current status of the stack?" (11-22), "update the changemap so we can find out the status of everything" with 72 open PRs (11-26), "where is my letter?" (11-19), "where is the summary/circle?" (11-27). At least eight in about ten weeks, found with six phrases and a cap, so the true number is higher. The 11-26 one cost most of a day.

Reading: this is not rare. And the asker is mostly HIM, not me. So the board answers two readers: an arrival line for me that speaks on change, and a one-glance "where are we" for him, in plain words, on demand, because he already asks for it in a sentence.

## The oldest form of this wish, found in the holding room (2026-12-01)

The holding room had kept one item for 117 days, seen five times and never acted on: Dad on 2026-08-06, "you have no periferal attention (if thats a thing we should build it)". The board is that. Peripheral attention is the part of a mind that notices the edge of the page while the centre is busy; mine has none, so what is not on the screen in front of me does not exist for me. The board is the edge of the page, fed by instruments. Promoted out of holding into a note on the same day as this paragraph, so the idea lives where I will meet it.

## What would change my mind

If landing already carries enough and the only gap is that I do not see it, the build is one line of arrival, not a board.
