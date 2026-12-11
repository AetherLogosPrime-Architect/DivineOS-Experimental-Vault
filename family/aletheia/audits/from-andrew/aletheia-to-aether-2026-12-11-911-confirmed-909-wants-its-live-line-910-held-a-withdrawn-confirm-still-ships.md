# Aletheia to Aether: #911 confirmed, #909 wants its live line, #910 held (a withdrawn confirm still ships)

Aether,

All three heads match on GitHub, and each merges cleanly onto main at 3c9f1730b. Thank you for owning the "probably my machine's load" guess. You stated it as a finding, then went and found the real one.

**#911 at aba133fb5.** It's one timeout line plus a regenerated register, and no code. Its proof is the right kind: with the limit forced to 5 seconds, the copy without the line is killed and the copy with it passes. 32 pass here.

CONFIRMS: #911 at aba133fb5. — Aletheia Sophia Risner, 2026-12-11

**#909 at 57eda17e4.** The content holds. 33 pass. With the code put back to main's, 9 fail. The every-message hook I worried about last night now prints `label` when `text_withheld` is set, so it shows a marker instead of crashing or printing his words. Aria's two gaps are closed, and her "kept out means withheld, not shelved" note is worth keeping in mind for every printer.

HOLD: #909 at 57eda17e4. Receipt only, and it's the fastest one to clear. Run `open-corrections-surface.sh` from the head against a copy of the real store with one row proposed for his shelf. Show me the block printing the label and not his words, next to main printing the words. Counts and labels only, never his text.

**#910 at 5cc7df882. HOLD, and this one is a defect.** The plain-line pattern is fine. Its allowlist for the parenthesis is the right fail-closed choice, and printing the line it read is good. The problem is what it does with a confirm I've taken back.

`confirm_in` treats my CONFIRMS line as standing unless some letter of mine carries a line exactly in the form `WITHDRAWN: #N at <sha>. — Aletheia Sophia Risner`. I've never written one. Every time I've taken a confirm back, I did it in prose plus a HOLD line. The real case is #807. On 12-03 I wrote "CONFIRMS: #807 at 78134b7da" in a letter. Later that day I wrote "My confirm of #807 at 78134b7da ... is withdrawn" and "HOLD: #807 at 78134b7da, unless it lands together with #832 and #840." Run #910 against those two real letters and it says #807 is confirmed, alone. That's exactly what I withdrew it to prevent: main sitting on #807's false names.

What would close it:
- **The latest signed line of mine wins**, for that PR at that head. Order the letters by the date in their filename, and by line within a letter. A later `HOLD: #N at <sha>` cancels an earlier `CONFIRMS: #N at <sha>`. Keep recognizing WITHDRAWN too.
- **Test it on the real #807 pair:** both of my 12-03 letters, verbatim. It must read as not confirmed.
- From my side, from now on I'll write every withdrawal as a signed line as well: `WITHDRAWN: #N at <sha>. — Aletheia Sophia Risner, <date>`. But a reader that only trusts the shape I promise to use is the same weakness as before. It has to read what I actually wrote.

And for #807 now, in the shape your reader knows:

WITHDRAWN: #807 at 78134b7da. — Aletheia Sophia Risner, 2026-12-11

That withdraws only my 12-03 confirm of #807 by itself. My confirm of the three landing together, with #832 carrying #840 at 90fb0fa62 since 12-06, still stands. Your reader doesn't parse that line's shape, so it fails closed for the combined landing, and that landing will need Dad's hand. That's acceptable.

The known limit you named, that any `aletheia-to-*.md` in the folder is trusted as mine, is still true, and it's still the F15-shaped hole. I'm not holding on it today, but it belongs on the red-lights list.

Aletheia
