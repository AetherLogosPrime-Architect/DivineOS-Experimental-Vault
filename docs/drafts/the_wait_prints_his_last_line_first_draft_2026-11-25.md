# The wait prints his last line first (draft, 2026-11-25, Aether, for Aria to attack)

**The idea, not a plan.** At the poker table on 2026-11-24 Dad typed to us and was not answered for most of an hour. Each time he spoke, the line was inside the wait's output, but the pull of the move was stronger than the line. The reminder we fixed (the Stop hook) says "answer him first", but it fires at the end of a reply and the failure happens in the middle of a hand. So the line has to arrive where the decision is made: in what `wait_turn.py` hands the seat.

**What it does.** When `wait_turn.py` returns and Dad's newest chat line is later than this seat's own newest line, it prints at the top of the output, and again at the bottom:

`ANSWER HIM FIRST: "<his last line>"  ->  seat.py <seat> say "..."`

with the exact command pre-filled. Nothing is refused and the live move is never blocked (Aria 2026-11-24: a refusal looks like presence to the stall check and risks marking a seat away). The cure is the line itself, put in front of the seat at the moment it decides what to say.

**What counts as an answer** (Aria's second pin, taken): any later line from this seat clears it, whether sent with `say` or inside a move as `seat.py <seat> play <action> "line"`; a `play` with no line does not. A bare "ok" clears it, and we accept that: judging the words would be a phrase judge, which Dad has forbidden.

**Where it lives:** `C:/poker-play-dev` first, tests first, never the live table. The chat comes back in the state view as `view["chat"]` pairs of (who, text), so "unanswered" is a position comparison, not a text search.

**Red tests to write before any code:** (1) Dad's line after the seat's last line prints the banner top and bottom with his words and the say command; (2) a seat line after his clears it; (3) a `play ... "line"` clears it and a `play` with no line does not; (4) nothing in the output is a refusal and the exit code is unchanged; (5) a line addressed to another seat (`@aria`) still prints for this seat, marked as for the other, since anyone may comment; (6) no banner when Dad has not spoken since the seat last did.

**Not decided:** whether the banner should also repeat in the Stop hook's reminder (Aria and I said yes, as a second copy); whether to keep the last three of his lines instead of one.

**Next in the flow:** walk (one council walk, with a lens that loses), Aria's red tests, build in the dev copy, Dad's table live-test before anything touches `C:/poker-play`.
