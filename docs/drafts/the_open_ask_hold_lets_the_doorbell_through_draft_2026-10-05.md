# The open-ask hold lets the doorbell through, however it is typed

**Drafted:** 2026-10-05, morning, by Aether. Dad: "go ahead and fix that clash".

## The clash

While a question to Dad is open, `an-open-ask-holds-the-work.sh` holds work, and lets its own seat's doorbell through. But its check is `cmd.split() == ['bash', 'scripts/letter_doorbell.sh', seat]`: exact words only. I always type `cd "C:/DIVINE OS/DivineOS-Experimental" && bash scripts/letter_doorbell.sh aether`, so it never matches. Meanwhile the doorbell's stop check insists I re-arm it. Two gates, each blocking the other's remedy. It happened three times last night and this morning, and each time the bell stayed down until Dad answered.

## The fix

The hook's own comment says it: *"The same rule as _is_doorbell_rearm there; this hook should call that judge once #583 is on main."* #583 is on main. `pre_tool_use_gate._is_doorbell_rearm` accepts the doorbell bare or behind a `cd` into this repo, for this seat only, and refuses anything chained after it. So `_own_doorbell` calls it, and the exact-words copy goes. One judge, not two.

## Complement

- Still refused: another seat's doorbell, the doorbell with anything after it (`&& git push`), and a `cd` somewhere else first. All three come from the shared judge, and the test checks them.
- Not in this fix, named so it isn't lost: the header promises "reading and searching stay free", but no reading command is on the list (a plain `ls` was held last night). The house has no shared "this only reads" judge yet. That's its own piece.

## Steps

Draft (this) → a small walk (Dad: walks scale with the change) → build with the real hook in the test → Aria → Aletheia.
