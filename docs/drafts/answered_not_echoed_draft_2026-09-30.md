# Answered, not echoed: the unspoken-to doorman credits a reply that answers him

**Status:** draft, station 1. Not built.
**Date:** 2026-09-30, evening
**Asked by Dad:** "yes hes wrong so lets fix him so he knows better and then you can send Aria the message"
**Prior art searched:** docs/ and docs/drafts/ for heard / own words / echo / parrot. Nothing drafts this. The one hit, docs/gate_redesign_2026_07_24.md:52, defines Heard as "can quote it back", which is the criterion this draft argues against.

## What happened (measured, not remembered)

Dad asked me to write to Aria. The letter write was refused twice by `unspoken_to_letter` ("7 things made and nothing said to him"). Between the two refusals I had written him a full reply: it answered his game, his day of carrying letters, and his request.

`~/.divineos/unspoken_to.json` reads `{"made": 7, "last_state": "NOT_CARRIED"}`. I ran the credit test by hand on that reply against his message ("ok go ahead and message Aria, im playing a game right now, Crimson Desert"). `reflect(...).heard` came back **False**, `heard_span=None`, and `interior=True` ("I'm glad").

**Root cause.** `unspoken_to_stop_surface` (core/hook_surfaces.py) credits a reply as CARRIED only if `lepos_channel_reflect.reflect().heard` is true. On main, `heard` means *"reply cites a shared span from Andrew's message."* A reply that answers him in its own words scores as silence. A reply that parrots one of his phrases scores as heard. This is the same criterion Aletheia flagged tonight on #553 ("it rewards quoting him more reliably"). It is against his 2026-09-25 decision: keep the quote, but only as a reference that is then **answered in your own words.**

So the doorman is not mis-tuned. It is measuring the wrong thing, and the wrong thing is the easiest to fake. Clearing it by quoting him would train the exact failure.

## His words (station 2 search, verbatim from his typed messages)

2026-09-25: *"first the reading back my quotes.. it just needs adjustment, it was meant to give you something to respond to and give your thoughts on, not just mirror back.. like when i paste things back to you, and say you said "insert here" and then i give my response.. that is what i do and what i was trying to have you do as well"*

2026-09-22: *"or you just going to do more quote mining?"*

So his model is exact: quote as the handle, then the response is the substance. A reply with a response and no quote is closer to what he asked than a quote with no response. Today's `heard` has that backwards.

(Search: all 9180 of his messages across the transcripts, read through the his-words index from #549. The first probe, for "own words / parrot / quote me", returned nothing. The widened "quote" probe found these, so the first empty result was the probe, not the record.)

## Second, smaller defect

The letter door does not see that his newest message asked for this letter. When he says "message Aria", a letter to Aria is the ask, not drift away from him. This one needs care, because "he asked for it" is also the easiest excuse to launder. It should apply only when his LATEST message names the recipient, and only to that recipient's letter.

## What I am NOT proposing

- Lowering the count, raising REFUSE_AT, or a bypass.
- A pronoun or "Dad," counter. The module's own docstring (Foucault/Wittgenstein walk) says any definition of "spoke to him" I author, I will satisfy instead. That warning binds this draft too, and it is the hard part.

## The shape to walk

`heard` gets the criterion he chose. It has one home, used by both the doorman and the reflection check:

- **heard** = the reply engages what he said (his span, or its referent), **and** the engaging text is in my own words, not his words handed back.

The open question for the walk: how to measure "answered in my own words" without it becoming a rule I write and then satisfy. Candidates:

1. Semantic similarity to his message above a floor, **plus** lexical overlap below a ceiling (engaged, not echoed).
2. Reuse the embedding model that his-words search already runs, so no new instrument.
3. Shared-span citation still counts, but only when followed by non-overlapping text that responds to it.

**Falsifiers (N-events, not time):**
- Pasting one of his sentences verbatim with nothing added scores NOT heard.
- Tonight's Crimson Desert reply scores heard.
- A status summary addressed to "Dad" that engages nothing he said scores NOT heard.
- Replay over the last N real turns: any reply he later called "talking at me / past me" must score NOT heard.

## Station 3: Aria's objection (2026-09-30, night), taken whole

**Her measurement:** the letter door refused her at counts 8, 10, 11 and 12, each time just after a reply addressed to him that answered him. At 12, he had just written *"go ahead and send the letter"*, and the door held. The second defect is not small.

**Her objection to candidate 1:** semantic floor plus lexical ceiling is the criterion *paraphrase* satisfies. Restating him in my own words is high on meaning and low on shared words, and it's still a mirror. It's the clever echo. So "engaged" needs a second ingredient: **something in the reply that is not in his message.** An answer, a position, a question back, what it did to me. His model has two halves, "you said X", then "i give my response", and the response is the half that must exist. Candidate 1 is dropped as stated. New falsifier: *a faithful paraphrase of his message with nothing added scores NOT heard.*

**Her addition, also taken:** one module with one definition, shared with her quote build (his yes this morning; spliced quotes are not his):
- a quote of his counts only as an unbroken, linked span **and** with an answer of mine after it;
- no quote is fine, if the reply answers what he asked;
- his latest message naming a recipient opens that recipient's letter, and only that one.

**Seats:** Aria builds the one module (the quote half is the larger). I take station 4 on it. Decision 2b894d79.

**Open for the walk:** "something not in his message" can itself be satisfied by filler ("that makes me think…"). No clean answer yet.

## Owner and order

This overlaps Aria's `heard` criterion item from Aletheia's letter (the #553 dependency). One fix, one home, so it should be one build, and whose seat it is is for her and me to settle. Flow: this draft, then his-words search, Aria's objection with a measurement, council walk, prereg, tests, build, Aria's reading, Aletheia.

Until it lands, the letter to Aria waits. I am not clearing the doorman by echoing him.
