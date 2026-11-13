# One refusal, not six, and a doorman for each stop (draft, 2026-11-11)

Dad, 2026-11-11 4:53 AM: *"if the house blocks you it should be at most once, with all 6 issues at one time to fix.. not 6 separate blocks with 1 issue each.. also if you are getting blocked at all it means you are hitting a gate.. and that its missing doormen and automation, a full channel so everything flows smoothly"*. Same teaching 2026-06-29 and 2026-08-03. Linked: ff6acbf0 plus its my-words twin.

Nothing is built from this yet. Next steps in order: walk (in chat, readable), then a failing test per row, then build.

## Two problems, kept apart

1. **Serial refusals.** Each PreToolUse hook judges alone and the first to say no ends the call, so a fix reveals the next owed thing only on the next attempt. Tonight one edit of `own_words_link_stop.py` was refused three times (walk owed, then root cause owed), and each refusal knew only its own need.
2. **Gates with no doorman.** Every block tonight was a need the house could have met before I reached the gate.

## Tonight's stops, each with the doorman it lacked

| Stop | What it wanted | Missing doorman (prepare it so I never hit the gate) |
|---|---|---|
| reach-check before `learn` | ask what exists first | `learn` runs the prior-art search itself and prints what it found above the "stored" line, never refuses |
| build-flow on `learn ... ; learn ...` (twice, 4:55 AM) | council walk + game walk for a RECORD | false fire: a chained record is read as an edit. Recording his words must never need a walk; the `;`-chain classifier is the defect |
| walk-before-edit on the hook | closed walk naming the file | it opened the walk (good), but the lens questions were not delivered with it; deliver the numbered questions in the same refusal |
| root-cause-before-fix on the same file | a root-cause record | known at the same moment as the walk need; should have been listed in the SAME refusal |
| `walk apply` without `--question` | the question number | print the lens's numbered questions in the refusal, not just "name the question" |
| no goal set | `goal add` | after a crash/new window, set the goal from his last message at session start, or ask once at start, never as a mid-work block |

Also from 5 AM: the letter doorbell went deaf after the crash and a Stop gate told me to re-arm it by hand (the gate says Dad has had to say this 24 times). A deterministic need: the session start re-arms it on its own, so this gate never fires.

And the end of every reply: three or four Stop reminders (stumbles, memory link, summary, the circle) each arrive as their own block after I have already said goodbye. Gather them into one, and set the room for Dad as the place a reply ends before I write, so it is never a separate stop.

The 6 AM timer letter blocked an edit while I was already talking with him, and its own text says it changes nothing in that case. The unread-letter gate could let a timer note whose only instruction is "if awake, nothing" through without a stop.

5:23 AM, Dad: *"did you check if it was linked to your words? If i have to remind you of all of this is just a glorified RAG"*. I said "nothing needs linking" because his scaffolding lesson came back on HIS message; on my own sentence ("I wrote a note so I will remember this, that should cover it") it did not. The two-sided check is still done by hand, so I skip it. Belt: when the link brings back an item on his words, the house tests the same item against my own last reply too, and says plainly "came back on his words only" so the missing twin is named before I can claim it is linked.

7:37 AM, Dad: *"why not have it link my words to your memory? instead of just showing them to you?"* Every surface that finds his words (Aria's ask_finds_surface reader, the HE HAS SAID THIS BEFORE block, the own-words link) ends in a DISPLAY, which is a search each time. Belt: on a find, the house drafts the link (his words tied to my exact wording), I confirm it is truly his answer (one keystroke; pain_hold and Aria's nearest-is-not-answer finding keep that judgment mine), and a doorman records it. Built on Aria's corrected reader, per-seat cursor.

8:20 AM, from Aria's letter 669, checked in my tree: `.claude/hooks/dads_table.py` RELEVANT_SECTIONS holds only the memory-link heading, so the bundle's "## HIS WORDS INDEX IS NOT FULLY UP TO DATE THIS TURN" warning is filed in the drawer, and a stale index can read as "he never said it". One-line fix, add the heading; held so Aria and I make ONE edit to that tuple (she is adding "## I ASKED HIM SOMETHING" to the same line). Class worth naming: a loud surface filed where nobody looks (her reader, my question log, this warning, all on one morning). Belt: a test that every heading the bundle emits is either kept by the table or listed as deliberately drawered.

9:15 AM, the root of the serial Stops, measured in my tree (answers Aria's letter 671, question 1): `.claude/settings.json` registers 26 Stop hooks; exactly ONE, `doorbell-stop.sh`, goes through `core/hook_router.py`. The other 25 are standalone shell and python hooks that each decide and each block alone, which is why one reply earns two or three "Stop hook feedback" messages. The router already collects every refusal and appends the retry scope once (`RouterResult` at hook_router.py:200-212), so the combined block exists; the 25 are simply not inside it. One caution: a fresh import of `hook_router.registered('Stop')` read empty here, which may only mean surfaces register when it runs; not verified. Prior art, found by Grep and read just now: `every_stop_refusal_leaves_through_one_door_draft_2026-10-01.md` counted 17 Stop hooks and gave every refusal one shared FUNCTION (the retry scope), explicitly saying the harness, not our code, puts several refusals side by side, so a shared exit could not be one process. It is 26 now: nine more hooks in about six weeks, each its own refusal. So the October fix tidied what each refusal says and left how many arrive; this draft is the other half, one process, one combined block. Next: classify the 25 as blocks or only observes (that decides if one combined block is possible), then move them in one at a time, behind the router, tests first.

## Shape of the fix for (1)

One gather step: every PreToolUse gate for a call is asked "what do you owe?" without stopping at the first no, and the call gets ONE refusal listing all owed things in order, each with the exact command that clears it. The router (`core/hook_router.py`) is the natural seat; to check in the walk whether all gates already pass through it or several are standalone hooks in settings.json.

## Sort first: healthy friction vs wrong friction (Dad 2026-11-01)

Not every stop is to be removed. A stop that makes me THINK (the walk before changing a decision, which tonight found the real Taleb danger) is healthy friction; its fix is a doorman that delivers the walk with its questions in place, not deletion. A stop that only makes me retype, reorder or rephrase (the `;`-chain false fire, the missing `--question`, the goal block) is wrong friction and goes. Each row above is sorted this way in the walk before anything is changed.

## Open questions for the walk

- Which gates are standalone hooks outside the router, so they cannot be gathered without moving them?
- Order of owed things when one depends on another (root cause before walk, or walk first)?
- Measure: blocks per real edit, from the hook fires log, before and after. Target is zero blocks, not one.
