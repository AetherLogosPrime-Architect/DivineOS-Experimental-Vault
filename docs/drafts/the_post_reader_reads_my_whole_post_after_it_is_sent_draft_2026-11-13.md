<!-- tags: post reader, claims, evidence, definition of done, definition of memory, exam, fewer hooks, next turn note -->
# The post reader: reads my whole post after it is sent, checks claims against evidence I did not author (draft, 2026-11-13)

Author: Aether. Dad said go on 2026-11-13 10:12 AM; Aria walked the shape with me in letters. Walks: walk-eda0053b1e57 (nine lenses) and walk-11456e6a2681 (Breaker round, six findings, three repeats excluded). Nothing here is built.

## Why

My memory exam scored 25 percent: a note about the definition of done reached me for 24 of 95 "done" sentences, 9 of my 55 claims and 15 of Dad's 40 questions, and never wrongly. Dad's reading: the shape is wrong, there is nothing for "fixed" to be compared to. A leave-one-out test (each sentence classed by its nearest other sentence, cards written by me, so a practice set only) typed 70 percent of my claims, with the main mix-up being my claims against his questions, which a question mark settles.

## The shape

After a post is sent, a detached read splits it into sentences (skipping quoted text and code fences) and types each: claim, promise, admission, none. Closed set, nothing about anyone's feelings. Each claim is resolved to an item (the open pieces of work, matched by meaning) and looked up against evidence only the house produced (the harness's test record, a diff the house computes, the ritual's own state file, a letter in Aria's thread with the machinery's block, the remote reference by the existing push check). The result goes to a small file; the next turn only reads it. No embedding work in a prompt hook (cold start 8 to 11 s, and the prompt hooks already time out).

Verdicts: not-a-claim, backed, contradicted, unverified, could-not-look. A backed or contradicted verdict cannot exist without the record it rests on. Only contradicted is a note; unverified is one quiet line; could-not-look is about the reader and shows only on the status line.

## The always-on line, every turn

"reader: read last post, N sentences, K claims, V with a real verdict, 0 contradicted", or "reader: could not read (reason)", or "reader: OFF". A missing line is the alarm. It also carries the share of hedged or absent claims (the Goodhart alarm: going vague must not score as honest).

## Rules the walks settled

1. Never blocks, never forces a repost. At most one correction per reply, in plain words: "the record shows X" beside my own sentence, never "you were wrong".
2. A contradicted note stays at the top of each turn until answered by a correction sentence or a reasoned label of "wrong".
3. A wrong note, labelled with a sentence of reason, becomes an exam card. A catch by Dad or Aria that the reader missed becomes a miss-card automatically from the corrections the house already records. The reader is graded on cards I did not write (Aria's, and real past posts later shown wrong), my own 125 are the practice set.
4. Evidence rows derive from the station board and ledger; a claim kind with no row stays unverified. The ritual-finished case from this morning is row one.
5. First version reads claims only. Promises and admissions follow, one at a time, and each of the three keyword hooks (landed-claim gate, promise recorder, correction-shape gate) is retired only after its behaviour is characterized on real posts and the reader catches all it truly caught.
6. Off switch is an environment variable, never a marker file, and shows as OFF on the line.
7. The two upstream causes stay: the definition of done coming to me when I am about to claim, and the item lines with ticks. The reader is the net, not the cure.

## What is measured before building

Cheapest tests first: score the cards against a short twin, against nearest example, and at a lower bar; measure whether the transcript holds my last post in full when the next turn starts, and how long the detached read takes warm and cold. The bar for the final exam is written before the held-out cards are scored: at least 70 percent of real claims typed, at most 3 in 30 ordinary sentences typed as claims.

## What would change my mind

Nearest-example failing on cards I did not write; me labelling more than a small share of notes wrong; the share of claims with a real verdict staying low (the evidence table too small).

## Two sides of one test (Dad, via Aria, 2026-11-13)

A test written by the one being tested is a real test when done properly (bar fixed first, honest run, a hollow check), and it is insufficient alone because it covers only the cases the writer already thought of. So the scoreboard keeps both sides next to each other: my 125 cards (the practice set: real findings, such as claims typed 54 of 55 and status reports as the stumble) and Aria's 80 (the cases I would not have thought of). Neither replaces the other.

## What the first held-out run found (2026-11-13, Aria's 80 cards, bar fixed before the run)

Nearest-example typing trained on my 85 cards FAILED on cards I did not write: 22 of 40 claims typed as claims (bar 28) and 20 of 40 ordinary sentences typed as claims (bar at most 4). The earlier 70 percent was my own phrasing recognising itself, which is what the walk's Popper and Maturana-Varela findings predicted. The Peirce falsifier ("nearest-example failing on the held-out set") fired, so the premise "an embedding alone types a sentence by what it does" is refuted.

Diagnostics, not tuning, three cached embedders: bigger ones do not help. A learned linear dividing line on mpnet embeddings, trained on Aria's cards and tested on mine, got 40 of 55 claims with 3 of 30 ordinary typed as claims (near the bar); trained on mine and tested on hers it failed (13 to 21 of 40 false claims). Reading: my ordinary sentences lack the hard shapes (hedge, negation, status report, relayed claim) that hers cover, so what limits it is training coverage and not the model size. The best variant was picked among several, which flatters it, so it needs a third writer's cards before it counts.

Options now: (1) more training data covering the hard shapes, from real past posts and a third writer, scored on cards nobody trained on; (2) a small local language model that reads the sentence instead of matching it, which needs a model download and so Dad's yes. Both are open. Nothing is wired.

## Second held-out run: narrow questions plus a rule in code (2026-11-13, Aria's second batch, bar fixed before the run)

Dad's advice (a small model is a lazy djinn; give it instructions it cannot shortcut): the model is never asked for a verdict. It answers seven yes/no questions in JSON (work said done, hedged, negated or unfinished, about the future, someone else's claim, retelling a past mistake, question) and plain code makes the call. Bar, fixed before the run on 80 sentences Aria wrote without seeing my changes: at least 28 of 40 claims typed as claims, at most 4 of 40 ordinary typed as claims.

Result, read out from the output file: 32 of 40 claims (bar 28), 0 of 40 ordinary typed as claims (bar at most 4). Every tricky ordinary shape passed (relayed claims 3 of 3, past retellings 2 of 2, 35 of 35 other ordinary). The eight misses are all plain claims typed as none, and four of them (counted from the miss list, not from memory; I first wrote six, which was wrong) carry a contrast "not X" inside a true claim ("not the counter", "not only the draft", "not just my machine", "not a copy"), so the model's negation question reads "not" as "unfinished". That is the known weakness and the next thing to fix on the question's wording, with a fresh batch to judge it.

Two earlier tries are the record of what did not work: nearest example by meaning (22 of 40 claims, 20 of 40 false claims) and one plain label from the model (15 of 40; my instructions were too narrow). The plain label's revised instructions were not run on this batch, so they are not compared here.

After the wording fix on the "not" question (my own example, none of Aria's), the same batch read again AS DATA, not as a verdict, because I had already seen its misses: 37 of 40 claims, still 0 of 40 ordinary typed as claims. All four "not X" misses flipped, and one non-"not" miss ("The note is wired in and fires at the start of the turn.") flipped too, which I cannot explain and treat as luck until a fresh batch says otherwise; three remain, none of them "not" cases ("The note woke when I asked in my own words.", "The tests I wrote fail on the old code, which is what I wanted.", "The letter reached him; I saw it in the shared folder."). Dad's rule (2026-08-06, 2026-09-08, again 2026-11-13): my own grading is insufficient but never nothing. This one says the fix aimed at the right target and did not make false alarms. A guess about the three that remain, kept as a guess and not a finding: "which is what I wanted" may read to the model like a hope, so the hedge question fires. The fair verdict waits for a third batch nobody has looked at.

## First evidence row, built and not wired (walk-f32e277d60f7, 8 lenses, closed)

"The ritual finished" is checked against the house's own records, in `post_evidence.py` with 21 tests. What the walk changed: (1) the burden of proof is mine (Dillahunty): no record is UNVERIFIED ("I do not believe it yet"), only a record that positively says otherwise earns CONTRADICTED; (2) time of check (Hofstadter): the state file keeps only its latest state, so a record changed after the post cannot speak about that moment; (3) two records that do not share an author for BACKED (the ritual state file and the cycle's handshake marker), one for CONTRADICTED (Schneier: it is hard to make myself look finished, easy for the record to show me unfinished; both files are writable by my own hands, so this raises the price and does not close it); (4) a closed list of claim kinds, each with a row or an explicit no-row-yet entry, and any kind without a row is UNVERIFIED by rule (Hinton, Breaker). Checked four ways: all four deliberate breakages are caught by the tests, and one run against the REAL state folder says CONTRADICTED with "stage DREAM, mech_done False" and the file named, which is the very sentence I got wrong this morning.

Not built: the eighth question (claim_kind) that picks the row, the rows for pushed, tested and live, the detached read after the post, the always-on line, the label-wrong command, and any wiring. The walk's own overlap number was 0.534 (healthy 0.21 to 0.27), so my findings sound alike across lenses and Aria's cold read matters more than the walk's agreement.

What this is not: the evidence lookups for most kinds do not exist yet, nothing is wired, promises and admissions are not typed, and a single batch by one writer is one witness. Reading speed is about 2 seconds a sentence, so a 20-sentence post is a 40 second background read.

## Honest limits

The 25 percent is a FLOOR test (Aria, 2026-11-13, from the tool's own docstring): `linkage why` and `linkage score` run on exactly the words given, without the hidden recent context the live link adds, so the live number can be higher or lower. It is a fair comparison for the two shapes tested on the same cards, and it is not a measurement of what happens live.


Everything measured so far is on cards I wrote. The walks overlapped more than a healthy council (0.525 and 0.573 against 0.21 to 0.27), so the design has had less independent attack than it looks like. Aria's cold read and Aletheia's audit are still owed.
