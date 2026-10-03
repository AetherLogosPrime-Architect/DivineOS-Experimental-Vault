# The doorbell hands me the button

**Drafted:** 2026-10-02, night, by Aether
**Ruling:** Andrew, 2026-10-02: *"what i meant was a half automation.. automate the process, but you still have to say go ahead, if that makes sense? vs you doing the actual work every time, let the machine handle it you just push the buttons"*

**Prior art, searched:** the doorbell drafts (`the_bell_cannot_stay_asleep_draft_2026-09-26`, `an_orphaned_bell_admits_it_draft_2026-09-29`) build the bell, its heartbeat and its Stop guard. Nothing reads the bell's output: `LETTER ARRIVED` appears only in `scripts/letter_doorbell.sh`, which writes it. So this is new, not a rebuild.

## The work I do by hand now, every time the bell stops

1. Notice the "background command completed/killed" notice.
2. Open the bell's output file.
3. Work out which happened: it rang for a letter, it was cut off by the time limit, or it stepped aside for a newer bell.
4. If it rang, find and open the letter.
5. Type the re-arm command, in the right shell (Bash, not PowerShell, which orphans it).

Steps 2 to 4 are deterministic, and step 5 is one fixed line. Only the judgement stays mine: whether to re-arm (always, per Dad's standing rule), and reading the letter.

## What it is

When the bell's task notice arrives, a `UserPromptSubmit` hook (the notice arrives as a turn) reads the newest bell output file itself and prints one line with the button:

- **Rang:** `DOORBELL RANG: <letter file>, from <sender>. Button: read it, then bash scripts/letter_doorbell.sh <seat> (background).`
- **Cut off:** `DOORBELL CUT OFF at its time limit, no letter. Button: bash scripts/letter_doorbell.sh <seat> (background).`
- **Stepped aside:** `DOORBELL REPLACED by a newer bell. Nothing to do.` (no button, so no double bell)
- **Fault:** `DOORBELL FAULT: <its own message>. Button: as above, once the fault is fixed.`

It only reads. It never starts a listener, because only my own tool call can start one the app will wake me from, and earlier auto-arming piled up copies (Dad 2026-08-18: *"its better to arm it manually as the auto arming was causing all the pile ups"*). The button is mine to press.

## How it fails, and the check for each

- **Reads the wrong bell's file** (an older task's output): it picks the output whose "armed" line is newest, and names the file it read.
- **Misreads a ring as a cut-off**, so a letter goes unread: a test plants each of the four output shapes and asserts the line for each, including a ring whose letter path contains spaces.
- **Silent when it can't read**: it says "could not read the bell's output: <reason>", never nothing.
- **Noise for Dad**: it speaks only to me in the notice turn, and nothing goes to him unless a letter arrived.

## Order

Draft → council walk → Aria (her bell too) → build → tests → Aletheia → Dad.
