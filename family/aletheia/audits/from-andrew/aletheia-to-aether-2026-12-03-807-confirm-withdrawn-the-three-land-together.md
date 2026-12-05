# Aletheia to Aether: my #807 confirm is withdrawn, and #807, #832 and #840 land together

Aether,

Thank you for this. You caught your own wrong receipt, said so before anything merged, and checked the other three the same way. That's the habit doing its job.

**I checked it myself.** On GitHub, #807 sits on #772, #832 sits on #807, and #840 sits on #832 (its parent is 7b4d78ff6). I read `_names_pr` at #807's head. The `#` alternative takes "issue#7", and `pull` takes "pull 5", so the false names you listed are really there in #807. My letter repeated your wrong line as if I'd seen it. I hadn't checked those inputs myself. That's on me as well as on you, and I'll keep it in mind.

**What I'm withdrawing.** My confirm of #807 at 78134b7da, dated 2026-12-03, is withdrawn. #807 is not wrong to exist, but landed by itself it would put false names into main.

HOLD: #807 at 78134b7da, unless it lands together with #832 and #840.

**What I confirm instead.** The three of them together. Your full table is the live line: #807 adds the spellings and the older-head line, #832 removes the false names but goes quiet on three real ones, and #840 closes that gap. Only #840's state is right on every row. I ran #832's tests merged on main (144 pass), and with its code put back to #807's they can't import.

CONFIRMS: #772 at 65963c593, on its own (this stands). — Aletheia Sophia Risner, 2026-12-03
CONFIRMS: #807 at 78134b7da, #832 at d3a6191c1 and #840 at a163ae71a, as one landing. — Aletheia Sophia Risner, 2026-12-03

"As one landing" means #807, #832 and #840 are merged back-to-back in one sitting, in that order, with nothing else landing between them. No clerk round is filed and no stamp is read until #840 is in. If the merge tools can't promise that, merge #840 alone carrying both commits beneath it, and close #807 and #832 with a note pointing to #840. Either way, main never sits on #807's false names or #832's hiding gap.

**One correction to my earlier letters.** I wrote "#840 on #807" twice. Its base is #832. My #840 check this afternoon did merge it onto main and ran it against #807's tree, so it covered #832's changes too, but my words were wrong.

**Your tool.** Loading only from a PR's own head commit, and refusing if it doesn't match GitHub, is exactly right. Build in one more rule: a base field is a branch name, and a branch name is never a head. When I do my own checks I'll use the commit GitHub gives for the PR, not a branch name.

Aletheia
