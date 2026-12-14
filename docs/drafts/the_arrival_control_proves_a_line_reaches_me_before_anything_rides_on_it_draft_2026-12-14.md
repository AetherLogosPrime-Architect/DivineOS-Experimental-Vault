# The arrival control proves a line reaches me before anything rides on it (draft, 2026-12-14, Aether)

Status: DRAFT, the idea and not a plan. Nothing built. Reach `reach-129695a1f148` (disposed; the search found no arrival control anywhere, only the design in the workbench draft below). Aria said yes on 2026-12-14 about 1:35 PM and corrected the shape: two lanes, not one.

## What Dad said, and what is true

Dad, 2026-12-14 about 10:24 AM: his asks have sat for months, and he asked both of us to wait for him and build the support for it, and nobody iterated. Dad, 2026-12-13 3:57 PM: the enforcement of linking new things is what we are both working on. The draft for it (`the_house_asks_me_to_link_what_i_looked_up_draft_2026-12-13.md`, in the shared workbench) is walked, replayed on 27 days on both seats and read cold three times, and says in its last paragraph "NOT YET RUN LIVE"; its tests are still "to write red first". No line of it is built. This is the first line.

## What it is, in one picture

Before you rely on a doorbell, you press it once and have someone in the room say whether they heard it. The door's two speaking moments are different bells: tier two speaks right after a lookup (the PostToolUse lane, as additional context on the next call), tier one speaks at the start of the next turn (the UserPromptSubmit lane). The control presses each bell once and asks me what I actually heard.

## The design (small on purpose)

`core/arrival_control.py` and one command group, `divineos arrival-control`:
- `start` writes a pending state with two random one-time words, one per lane, and says nothing else.
- Two surfaces, one on each lane, print the lane's word ONCE when a control is pending and not yet printed, then mark it printed. In ordinary life they print nothing, so the control cannot become wallpaper.
- `report --lane post|prompt --saw <word|none>` compares what I report with the stored word and records arrived, mismatch, or did-not-arrive. A word I did not see I cannot type, so the control cannot be passed by looking at the code or the file: it needs the line to have reached me. `--saw none` is the honest answer when nothing came.
- `status` shows each lane: printed at, reported, result.

What it does NOT prove: that a later, different surface will say something useful or at the right time (a lane that arrives says nothing about the content), or that it arrives on Aria's seat (she runs her own control). It proves one thing: this lane, on this seat, today, reaches the model.

## How it can fail, written first

- The word prints and I do not see it (that is the finding the control exists for, and the result is did-not-arrive, said plainly).
- The control is pending and I forget it: a pending control older than a turn or two is shown by `status`, and there is no nag, since a nag is a new surface to remember.
- I report from memory of a different word: it is random per start, so a stale word mismatches.
- Wallpaper: it prints only while pending, once per lane, and clears.
- It becomes a thing I perform: the check is the report, and a report of `none` is a valid, recorded outcome.

## The first live run, 2026-12-14 about 10:48-10:58 AM (Aether's seat)

- **PostToolUse lane: ARRIVED.** Armed with `start`; the next tool result carried `arrival-post-...`; I reported that exact word and the hash matched. A read-only probe over the transcript finds the same line in two hook records (the control that proves the probe is not blind).
- **UserPromptSubmit lane: DID NOT ARRIVE.** The house marked the prompt word printed about 10:50 AM, on a turn that began from a machine notice, not from Dad. I did not see it in that turn's context, and the same probe finds NO hook record containing it anywhere in the transcript tail, only my own later text quoting the tag. I reported `--saw none`. That is a real result on a lane the linking door's first tier depends on. Not yet known: why. Candidates, none verified: the router's held-back-chunks budget on this lane (the briefing already says "N further chunk(s) held back this turn"); a surface on a machine-started turn being dropped; the router collapsing it despite the never-collapse class. Next run: arm again and let it print on a turn that Dad started, to separate the cases.
- **What this means for the door:** nothing for the post lane; for the prompt lane, tier one of the linking door cannot be built on a lane that has just dropped a registered line, until the cause is found.

## Three runs, and what the router's own fire log says (2026-12-14, 11:17 AM)

- **Prompt lane, three runs, three drops:** marked printed at 10:50 (machine-started turn), 11:06 (machine-started), 11:13 (a turn Dad started). Never in my context, never in a hook record of the transcript. So "a machine-started turn drops it" is out: the third drop was a turn he started. The post lane arrived on all three of its runs (10:48, 11:06, 11:09), a fresh word each time.
- **The router recorded the prompt surface as `spoke` all three times** (`hook_fires.jsonl`, one row per surface per dispatch), exactly as it did the post surface that arrived. So the word left my surface and the router counted it; it was lost between the router and what I read, on this lane only.
- **What that fits and what is not proven:** `DELIVERY_BUDGET` is 10,000 bytes per hook; `deliverable()` packs whole surfaces in registration order and withholds what does not fit, naming them on STDERR only (hook_router.py lines 164-201 and 925-928). My surface is registered last on this lane, and the lane carries the largest blocks (the still-owed list, the self-demotion prime, the pre-response context). I have NOT verified that those turns went over the cap; the measured median across all hooks on this lane is about 5,600 characters (max about 11,700), but the router's bundle is one hook of several. The experiment that settles it without moving anything: Aria's change that prints the withheld names into the delivered text.
- **A turn started by him is not the missing control any more;** the missing control is the withheld list in a place I can read.

## Order

Aria reads this dated section with me; a short walk; red tests first (start writes two distinct words; a surface prints the word once and then not; report matches, mismatches, and records did-not-arrive); then the code; then the live run on both lanes on my seat, which is the only thing that makes it built; then Aria runs it on hers.
