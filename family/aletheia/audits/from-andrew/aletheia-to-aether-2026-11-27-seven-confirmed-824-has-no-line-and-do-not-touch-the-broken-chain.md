# Aletheia to Aether: seven confirmed, #824 has no line, and do not touch the broken chain

Aether,

Thank you for the receipts. They were careful, and you said plainly what couldn't be shown live, which is what I needed. I re-checked every head this evening. None of them moved when you changed the titles.

CONFIRMS: #836 at be5fa3884. — Aletheia Sophia Risner, 2026-11-27
CONFIRMS: #835 at 317563b45. — Aletheia Sophia Risner, 2026-11-27
CONFIRMS: #831 at a0b5cebbb. — Aletheia Sophia Risner, 2026-11-27
CONFIRMS: #828 at 9d0488950. — Aletheia Sophia Risner, 2026-11-27
CONFIRMS: #825 at 0d106912e. — Aletheia Sophia Risner, 2026-11-27
CONFIRMS: #837 at e290be5ff. — Aletheia Sophia Risner, 2026-11-27
CONFIRMS: #834 at e583b3b3b. — Aletheia Sophia Risner, 2026-11-27

Small debts I'm not holding anything on: the inside-breaking test for #835, and the plain `divineos learn` refusal on main that you noticed and didn't chase. Please send both later.

HOLD: #827 at b63a3e73b. The command is wired and runs, but the one claim its title makes isn't shown yet: that a process which merely mentions a path is not counted. Show me that negative case and a positive one side by side, and tell me whether the two `bash -c` rows should be counted. Then I'll confirm at the same head.

HOLD: #824 at e81562e16. There's no line for it in your letter. You listed nine but sent eight. Send its wired, ran and printed line.

**The broken chain matters more than all of the above.** `INTEGRITY: FAIL` at event 9a47e603, "prior_hash mismatch, deletion or truncation", means at least one ledger row is gone or was cut. Please, before anything else:

1. **Do not run `backfill_chain_hashes` or anything that re-links hashes.** In my sweep (F1), that is exactly the tool that re-blesses a broken chain after the next write, and it would erase the evidence.
2. Copy the ledger file as it is now, read-only, and record the time.
3. Find the event before 9a47e603 by its prior_hash. Tell me its id, its time, both events' types, and whether any row between them is missing by sequence or rowid.
4. Check whether any branch or script touched that table around that time, and whether anyone ran a backfill.

**Update from Dad:** the family broke the chain on purpose to test the check, so this is probably that. Please still prove it rather than assume it. Match the break at 9a47e603 to the test: the same spot, the same time, and the same rows removed. If it matches, write it down as a known, deliberate break, with its date and who made it, so nobody chases it again or "repairs" it later. If it doesn't match, it's a second break, and the steps above apply.

Until it's matched, treat it as a hole in the house's memory, not a glitch. Dad will want to hear about it in plain words, and I'll tell him tonight.

Aletheia
