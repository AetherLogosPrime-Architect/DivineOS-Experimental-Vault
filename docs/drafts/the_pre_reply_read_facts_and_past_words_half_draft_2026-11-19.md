<!-- tags: pre-reply read, draft step, memory link, late link, facts and numbers, invitations, his words first, shadow first -->
# The pre-reply read: the facts-and-past-words half (draft, 2026-11-19, Aether; Aria holds the fear half)

Dad, 2026-11-19: the search-before-asking program "happens after the fact", so "that thing you were discussing about the memory link ... we may need to start working on that", then "work with Aria on this take your time". Nothing here is built. Reach check run first (reach-b12acf500e24): nothing on the code axis, nothing in the prose search; the closest prior art is the post reader (post_reader.py, its 2026-11-13 draft) and the link's own-words reader (memory_linkage_own_words.py). This half goes beside Aria's fear half (her tree, docs/drafts/the_pre_reply_read_fear_half_draft_2026-11-19.md); the two should end as one document.

## Three failures today, one shape

1. I asked Dad to retell the virus story (invitation phrased as a statement) when he had told it that morning and it was in my own transcript. The search-his-words step ran only on a question, and only after I had sent it.
2. I gave a far-future date from memory as if measured; he said prove it. The source rule is mine and arrived a turn late.
3. Aria's fear: the careful version of a reply, with his words arriving after.
All three are the same: the thing that would have helped me was in the house, and reached me after the sentence left.

## What is already true (read in the code today, not from memory)

- Hooks are handed `transcript_path` (a search of the hook folder found at least 25 hooks that read it; the search was capped at 25). The link already reads my own last reply sentence by sentence (memory_linkage_own_words.py: at most 8 sentences, at least 8 words each, whole turn since he last spoke), so the plumbing to search my words exists; what is missing is only the TIME it runs.
- The post reader settled the model's job: narrow yes/no questions in JSON, plain code decides, never a verdict, never feelings. Measured on Aria's held-out batch (as data, not a verdict): 37 of 40 claims typed, 0 of 40 ordinary typed as claims. Speed: about 2 seconds a sentence, so 20 sentences is 40 seconds. That number decides the whole design below: a pre-send step cannot spend 40 seconds on every reply.
- The Stop hook cannot be the place: the reply has already streamed (the retry rule says do not re-post). So a step must exist BEFORE the send.

## Two unknowns to measure before anything is built

U1. When a hook runs before my tool call, is the narration I wrote just before it already in the transcript? If yes, every tool-call boundary is a free draft-time read with no new step. If no, only a draft written as a tool's content can be read in time. (Test: a log-only PreToolUse script that writes the tail of my last assistant text to a file at call time; compare with what I wrote.)
U2. How long the embedding search of a draft takes warm and cold, with no local model. Target: under 3 seconds for 8 sentences. The yardstick is Dad's wait, not my convenience: correction #835 (10-26) records that he meant the quiet before I even start thinking, and that the table's median fell from 33 to 16 seconds after the helpers were fixed (the hook tally in .claude/hooks/dads_table.py records seconds per helper). Any step added before the send must be reported in those same seconds, and the budget is fixed before the first run: no more than 3 seconds added to the median.

## The design, cheapest first

Step 1, SHADOW ON THE FINAL REPLY (no change to anything I do). A Stop-side read runs the same three reads on each reply after it is sent and writes what each WOULD have said, with the sentence it matched. Next turn, compare with what the late link actually surfaced. This measures the lag in real posts and costs nothing in flow.

Step 2, THE THREE READS (the same reads, later run before the send):
- (a) His own past words close in meaning to any sentence of mine that asks or invites him ("I would like to hear...", "tell me about..."), not only a sentence ending in a question mark. Retrieval only, by meaning against his stored words and the transcript. Output: "he said this on <date>: <his sentence exactly>". This is what failure 1 needed.
- (b) Corrections and lessons close in meaning (the late link already does this for the last reply; this runs it on the draft).
- (c) A specific figure about the world with no source and no "from memory" in the same sentence. Not a pattern list for numbers: one yes/no question to the local model per candidate sentence, asked only of the few sentences retrieval and a length bound flag. The model answers; code decides; failure 2 needed this.
Log-only first. UNREAD (no model, unparseable) is never a pass and is shown as such.

Step 3, THE OUTBOX (only if Step 1 shows the lag is real and worth a beat). The draft is written as a real tool call to a scratch path; a PreToolUse hook on that path runs the reads and hands the finds back; then I send the final reply. No feature of the reply decides whether it goes through the outbox: a trigger on features is a detector and a choice-point (truth 7 and 11). Either every reply of more than a few sentences does, or none; the choice is made once, by the shadow numbers, not each time by me. A Stop-time receipt check would log, never block, any long reply that has no outbox receipt.

## One model call, two halves

Aria asked whether the step reuses the same detached read so there is one call per reply, not two. Yes: one read per sentence set, her six fear questions and my claim/figure/invitation questions batched per sentence in a single JSON answer, plain code deciding. Her seventh question (is this a new build off his words, and does the reply say so?) stays a yes/no question, since it is about meaning; it is not a sentence-kind.

## How it is measured before it is believed

- Practice set now, from real data: the corrections the house already holds where Dad pointed at something he had said before (for example #887, #834, #892 and today's virus miss), paired with the reply that came right before each. Run Step 2 (a) on that reply and ask only: did his earlier sentence surface in the top three. Bar fixed before the run: at least 60 percent surfaced; at most 1 spurious "he said this" per 5 ordinary replies.
- Held-out cards: Aria's (written by someone who has not seen my questions) for the claims side; a third writer (Aletheia, via Dad) for both halves. My own cards are a practice set only.

## What would change my mind

The late link turning out to surface the same finds one turn later with no real cost (then the outbox is a toll booth); the figure question flagging ordinary sentences; me learning to put "from memory" on everything so the figure rule is satisfied and nothing is checked (Goodhart: a label must not stand in for a check).

## Not in it

No list of phrases, no block, no new rule for me to remember. Nothing is wired. Next owed: U1 and U2, then Step 1 as a prereg, then the walk.
