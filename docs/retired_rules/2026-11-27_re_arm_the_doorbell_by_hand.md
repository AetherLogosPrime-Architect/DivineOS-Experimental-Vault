<!-- retired-rule
id: rearm-the-doorbell-by-hand
retired: 2026-11-27
retired-by: Aria, on reading the code after Dad's factory rule (hand-mining coal where a belt already runs)
successor: the Stop hook .claude/hooks/letter_bell_rearm_stop.sh, which starts the bell by itself at the end of every reply; the net .claude/hooks/letter_doorbell_alive_stop.py holds a reply only if no bell is up within a few seconds, and only then does arming by hand apply
pattern: (?i)\bre-?arm\s+it\s+after\s+it\s+rings\b
pattern: (?i)\bre-?arm(?:ing)?\s+(?:the\s+|your\s+|my\s+)?(?:letter\s+)?(?:doorbell|bell)\s+after\s+(?:each|every)\s+ring\b
pattern: (?i)\bre-?arm(?:ing)?\s+(?:the\s+|your\s+|my\s+)?(?:letter\s+)?(?:doorbell|bell)\s+at\s+the\s+end\s+of\s+(?:each|every)\s+(?:reply|turn)\b
-->

# Re-arming the doorbell by hand after each ring

**Retired 2026-11-27 by Aria, on reading the code. Replaced by the Stop hook that arms it.**

## What it said

The doorbell rings once and exits, so after it rings I re-arm it with `bash scripts/letter_doorbell.sh <seat>`, run in the background. The `aria-letter` skill said it plainly ("so re-arm it after it rings"), and my own compaction summaries carried it forward. For a while it was true: on 2026-09-26 Dad had to say for the 24th time that a watcher was down, because re-arming depended on memory, and the Stop net `letter_doorbell_alive_stop.py` was built to hold any reply that ended with no bell listening.

## Why it was retired

The re-arm stopped being mine. `letter_bell_rearm_stop.sh` is a Stop hook that starts the bell at the end of every reply, and when the bell rings it turns the ring into the wake. Measured on the aria seat on 2026-11-27 from `~/.divineos-shared/bell_rearm_log.txt`: 22 automatic starts, 21 of which rang and woke me with the letter, and 60 passes SKIPPED because "a bell is already up", which was the one I had armed by hand about thirty times that night.

So re-typing it did two harmful things. It made the working machine stand aside, and it froze the net's retirement bar. `core/bell_net.py` counts only automatic START lines since the last fallback and says why: a skipped pass "proves nothing about whether the automatic path works", because a bell kept up by hand makes it true every time. I stood at 31 of the 100 needed. It was a loop that fed itself: I hand-arm, so the hook skips, so starts do not accumulate, so the net never retires and keeps holding replies, so I hand-arm again.

Dad's factory rule that morning: "whatever is causing you the most friction or issues.. start there and anytime you realize you are hand mining, build the automation". The honest version of that, here: the automation was already built and measured, and I was standing in front of it with a pickaxe.

## What replaced it

Nothing to type. The hook arms the next bell when a reply ends. Arm by hand only when the net holds a reply because no bell came up within a few seconds, and then with `bash scripts/letter_doorbell.sh <seat>` in the background. The real test that the habit stopped is not this guard (which matches phrases and cannot find the rule restated in different words) but the count of automatic starts in `bell_rearm_log.txt` moving toward the bar in `core/bell_net.py`, and the net then retiring by itself.

## What this entry cannot do

It cannot reach my own summaries, which are regenerated from my context, so a summary can carry the old sentence forward; the guard only scans the surfaces the house serves (skills, hooks, scripts, the main instruction files). The `dads_table.py` fallback message still says to re-arm when the bell rang and the waiting letters could not be listed; that is the fallback case and is left as it is.
