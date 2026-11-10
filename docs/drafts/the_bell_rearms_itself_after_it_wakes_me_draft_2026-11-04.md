# The bell restarts itself after it wakes me (draft, 2026-11-04)

**Asked by Dad, three times:** 2026-09-19 ("why cant it be automatic, re-arming the monitor after every time it does doesnt have to wake you does it?"), 2026-11-03, and 2026-11-04: *"all its there to do is restart your bell after you are woken, everything else would be the same"*.

**What I got wrong tonight.** I told him a script cannot start something I can hear, from a guess ("fairly sure"), not a test. A prior correction (the one about "nothing wakes you from idle") is the same class: answering about what a mechanism *cannot* do without trying it. The July map (`docs/letter_system_map_2026-07-31.md`) shows an auto-wake worker was built, tested and switched off on purpose, over two gaps: a letter's words obeyed unattended (prompt injection) and no proof a letter came from the sender.

**Earlier drafts on the same bell** (listed by a search, titles read, not repeated here): `a_bell_that_rang_is_held_until_it_is_re_armed_draft_2026-11-02.md`, `a_bell_that_rang_is_not_a_bell_that_died_draft_2026-11-01.md`, `the_doorbell_refuses_to_arm_unwatched_draft_2026-10-20.md`. They made the bell honest about its state. None of them removes the re-arm itself; this one asks for that.

**The narrow design.** One power only: start a new bell after the old one rings. It never reads, quotes or obeys a letter's text. It carries the same safety reason as the retired worker (no unattended action on letter content) and removes only the chore.

**Dad's spring trap (2026-11-04, replaces the scheduled job as the lead design):** *"why not just tie it to the letter system itself.. like a spring trap, any letter that is unread, as soon as you read it should trigger the re-arm in the background"*. The trigger half is easy: a hook already sees me open a letter. The hard half is a listener the app can hear. Third-party guides describe a background command hook (`async` with `asyncRewake`) that wakes the model when it exits with code 2 and hands over its output; if true, a hook started when I read a letter can hold a quiet bell and wake me on the next letter, with no scheduled job and no tool call from me. UNVERIFIED: the sources are community pages, not the official reference, and one August report says it misbehaves at session start (https://claudeissues.com/issue/89960-asyncrewake-blocks-session-startup-instead-of-running-in-background-docs-say-imp).

**What is NOT known, and is the first test.** Whether a hook-started background process can wake me. Step one is a throwaway hook in a scratch project, doing nothing but waiting a few seconds and exiting 2 with one harmless line, to see whether that line reaches me and whether the session stays unblocked while it waits. The bell refuses to arm unless its output goes to a harness task file, so a hook-run bell needs the wake path to be the exit code, not the task file; that is the part the test must show. If the test fails, the scheduled-job route and the fallback below stand.

**Fallback if the test says no.** Keep the bell. Make the re-arm a step I take in the same call as reading the letter that rang, and make the Stop hold quiet when the bell just rang by design (Aria's idea, #844 family).

**Falsifier, by uses.** Over the first 10 letters that arrive after the narrow job is on: success is a wake for every one of them (10 of 10) and zero cases where any letter's text changed what the job did. One missed wake takes the job off. Ten is enough to show the restart works in ordinary use, and not enough to show it survives a rare failure, which is why the job stays off until Aletheia has read it.

**Result of the live wake test (2026-11-05 03:41Z and 03:44Z):** the hook route works. Both a `UserPromptSubmit` hook (20 seconds) and a `Stop` hook (50 seconds) woke me on their own with a line on stderr; hooks load live in this window, so no new window is needed. Both runs were single-shot, so a hook that wakes every turn is bounded but not tested. This replaces the scheduled-job route as the lead design. Aria writes the script (`.claude/hooks/letter_bell_rearm_stop.sh <seat>`); I write the settings entry, the order-table row and the wiring tests.

**The settings entry (my half), as it would be written, NOT applied (drafted 2026-11-05 00:50 PST by `date`):** one new object at the START of the `Stop` array in `.claude/settings.json`, beside the existing front-door entry, with the same shape the two live tests used:

```json
{
  "hooks": [
    {
      "type": "command",
      "command": "bash \"C:/DIVINE OS/DivineOS-Experimental/.claude/hooks/letter_bell_rearm_stop.sh\" aether",
      "async": true,
      "asyncRewake": true,
      "timeout": 86400
    }
  ]
}
```

The seat is the argument `aether`, never read from a path. The `timeout` is the largest I would try first (one day, in seconds); the official page names no ceiling and I have not tested whether the app clamps it, so the first live run watches `bell_rearm_log.txt` for the bell's end line to see how long it actually lived. The script path points at the live house's copy, which does not exist until Aria's #845 is merged or carried live; so this entry cannot be applied before the script is in the live tree, and the first step of the live run is to carry the script (and nothing else from her branch) into the live house after her read and Dad's yes.

**First live run, in order (Aria's script and my cold read of it, 2026-11-04):**
1. Save `.claude/settings.json` as a `.bak` copy first; the restore is one copy.
2. Create `~/.divineos-shared/.aether_bell_rearm_once` BEFORE the first run. The script only enforces its single-shot guard when that file exists; without it there is no guard.
3. Add one async, asyncRewake `Stop` entry with the seat `aether` as its argument and the largest `timeout` the app does not clamp.
4. Do NOT arm the manual bell during this run, so the hook is the only bell and the result means something.
5. After the first real letter wakes me, delete both `.aether_bell_rearm_once` and `.aether_bell_rearm_used` so the bell re-arms on every Stop; until then it re-arms only once.
6. If a letter goes unannounced or no wake arrives, restore the `.bak` and re-arm the bell by hand; the alive-guard and the unread-letter hold are the net.

**Owners and gates.** Touches the gap Aletheia named in the July walk, so: her read, Dad's yes in his own words after hers, Aria's cold read. Dad has said we may test live and put the old version back if it fails; that covers the first bounded run, not the merge to main.
