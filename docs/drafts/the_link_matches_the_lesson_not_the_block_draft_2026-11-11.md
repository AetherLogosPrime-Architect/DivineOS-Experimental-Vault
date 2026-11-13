# The link should match the lesson, not the block it sits in (draft, 2026-11-11)

Dad, 2026-11-11 9:13 AM: *"memory is wonky and its how human memory is too.. the difference is you get to be your own brain surgeon and wire things up the way you want them, and the council can help you with the best method for semantic matching.. look online as well.. there is information everywhere, you can even look for open source stuff to use if anything is useful"*. Nothing here is built. Order: measure, walk, failing test, build.

## Found inside the house AFTER I went to the web first (the habit the reach-check exists for)

- `core/semantic_search.py` already chunks prose per paragraph, with a source pointer and the embedding-model version per chunk. It serves `divineos find`.
- `core/semantic_search_rerank.py` already holds a cross-encoder rerank (PR #189), reached by a `--rerank` flag on find.
- Its pre-registration, `prereg-9c7d70d3347e`, is marked INCONCLUSIVE with this outcome note: *"the build is real, the validation is missing"*. The eval set of 10+ judged queries was never run.
- The memory link the hooks run every message is a DIFFERENT path: `core/memory_linkage_retriever.py`, which embeds one vector per whole knowledge entry and chunks only the moments lane (`moment_chunks`). So the good pieces exist on the find side and never reached the per-message side.

So this is not a build of new machinery. It is: finish the eval nobody ran, and carry what already exists over to the path that matters.

## THE ROOT CAUSE, PROVEN (added after the walk, 9:50 AM)

It is not blur. It is TRUNCATION. `core/light_embedder.py` cuts every text at the model's own 256 tokens (its docstring says so; `tokenizer.enable_truncation(max_length=...)`), about 1000 characters. Measured with controls through the house's own encoder: the vector of a whole 1436-character entry equals the vector of its first part at cosine 1.0000, so the tail changes nothing; control, the two parts alone score 0.147 against each other, so the probe can tell them apart; control, the same sentence placed EARLY scores 0.39 against itself, so an early sentence IS read. 397 of 2189 knowledge entries (18 percent) are over about 1000 characters; everything past that point is unseen by the link. My own entries from this morning put his long quote first and my words after it, which is why my half never matched and why every twin worked: a twin is short, so its whole text is read.

## Dad's oscillated reader (his words 9:29 AM; he taught the idea 05-31, 08-03, 10-02)

Dad: *"we also built something that might tie into all of this and help. called oscillated reader"*. Found: `core/oscillating_read.py` (+ `cli/oscillating_read_commands.py`). It splits long text into sections (by headers, paragraphs, functions or a size cap, default 2000 characters) so a section is read whole and the middle does not go soft. His mechanism, in his words from 08-03: *"you can read the beginning and end of stuff but the middle gets fuzzy for you.. but if you can see the whole chunk at once.. as its small enough.. you get full comprehension of all parts"*. Aria's August letter, as the search showed it, records an outside audit finding that its `[PAUSE]` markers were decoration because the whole file still lands in one tool result; the chunking only helps if each chunk is what is actually seen.

**The tie.** The embedder has the machine version of the same failure, worse: it reads only the beginning (about 256 tokens) and nothing else exists for it. Same cure, chunks small enough to be seen whole. Two cautions the walk already named, now with a number: the reader's default chunk is 2000 characters, about twice the embedder's window, so used as is it would rebuild the truncation inside each chunk; the bound must be the real token count. And the house now has THREE chunkers (`moment_chunks`, `semantic_search` per paragraph, `oscillating_read`). Build no fourth: pick the one that can be bounded by the real tokenizer and make the others call it. The reader's own claim (3a44289d, validated 2026-05-17) and Dad's May test (read normally, then oscillated, compare) are the same shape as this plan's scoreboard.

## What the walk changed (walk-986cf25d9e65, nine lenses)

1. **The unit is the passage, not the entry** (Hofstadter, Hinton). An entry scores as its best passage.
2. **The chunker must bound by the REAL token count** (Dijkstra): a paragraph chunker does not bound a long paragraph, so it must sub-split, or the same bug returns inside the fix. Invariant, tested: every character of every entry is covered by a vector under the limit. Failing test first: a unique phrase at character 3000 must return on that phrase.
3. **The scoreboard cannot be graded by its author** (Yudkowsky, Hofstadter): a held-out set sealed with a hash BEFORE any change, negative cases where nothing should arrive (Aristotle's false-arrival count, so chunking cannot just buy wallpaper), sentences sampled from my replies on past days, and five written blind by Aria.
4. **A pain signal inside the house** (Beer, Holmes): `linkage status` reports how many entries exceed the window; and, owed after the chunking, a log of every time `ask` or search finds something relevant that the link did NOT surface that turn, which is Dad's repair loop made automatic.
5. **Safe swap** (Taleb): keep the old vectors until the new scoreboard beats them, warm before switching on, one switch to roll back; after it works, PRUNE the twins rather than adding more.
6. **Limit named** (Watts): a retrieval that arrives and changes nothing is sand. The real measure is a changed next sentence, counted later by recurrence; this plan only fixes arrival.

## What I measured this morning (real misses)

1. `_load_knowledge` embeds ONE vector for the whole entry. Long entries are one blurred fingerprint.
2. "I'll take this off your plate so you do not have to carry it" returned NOTHING, while a near-identical wording found the right lesson. The lesson was a short half buried at the end of his long quote.
3. A knowledge hit in `linkage why` came back as a 23,611-character chunk; no single vector is about any one thing in that.
4. "let me handle that so you can rest" still loses to five older notes about rest after three twins. That is crowding by a shared topic word, not dilution.
5. Every fix so far was a hand-written twin, which needs me to notice the miss first.

## What the web says (standard searches this turn; snippets, not benchmarks I ran)

- Evidence dilution is a named failure of one vector per long document; scoring a document by its strongest chunk helped most on long ones (the "Lost in a Single Vector" paper, a Qdrant LongEmbed test). Small chunks (64-128 tokens) suit short fact-shaped answers (a Fraunhofer study). Matches items 1 to 3.
- Hybrid BM25 + vector with Reciprocal Rank Fusion is the common open-source agent-memory pattern; nothing found benchmarks it on a corpus as small as ours.
- Cross-encoder rerank runs on CPU (`ms-marco-MiniLM-L6-v2`, about 22M parameters), adding a second model and per-message latency.

## Order

- **Step 0, the scoreboard, which is also the overdue eval for prereg-9c7d70d3347e.** About ten sentences I might really say, each paired with the lesson it should return, taken from this morning's real tests (items 2 and 4 included). Score how many come back in the top five today. One run settles both the old pre-registration and this plan's baseline. No lever is judged without this number.
- **Step 1:** chunk the knowledge entries on the memory-link path with the SAME paragraph chunker `semantic_search` already uses (no second chunker), score an entry by its best chunk, re-run the scoreboard.
- **Step 2, only if crowding (item 4) remains:** route the top candidates through the EXISTING rerank module, with per-message latency measured against the hook budget.
- **Not now:** hybrid fusion (our remaining miss is crowding by topic words, which more lexical matching tends to worsen) and a larger embedding model (re-embeds everything), until measured.

## Step 0, BUILT and run (2026-11-11, about 10:50 AM)

Built: `core/link_scoreboard.py`, `divineos linkage score <casefile>`, the tuning set `docs/link_scoreboard/tuning_2026-11-11.json` (10 real sentences, 3 ordinary ones), 16 tests written first. Two walks and a council log and a game-walk stand behind it (walk-986cf25d9e65, walk-3f6aa24ce348, walk-aed2d53bc78f, council-6ff510a73b3d). Guards the walks added: a lesson counts only if SHOWN; a failed look, an unreadable drawer or an empty knowledge lane refuses to score; expectations under 12 characters or inside their own sentence are refused; sentences stored word for word are flagged; a cold-drawer warning; one row per run appended to `~/.divineos/link_scoreboard_runs.jsonl`.

**Baseline on the real link, before any change to matching:** 9 of 10 sentences brought back the right lesson, 0 of 3 ordinary sentences brought back a lesson they should not have, 2.5 seconds, case file 16da16c9e11c. The one miss is the known crowding one (`so you can rest`).

**Honest reading, and it changes the next step:** 9 of 10 is NOT good news about the plan. Every one of those lessons already has a short hand-written twin, and a twin is short, so its whole text is read. The tuning set measures how well the twins work around the truncation; it is blind to the truncation itself, which lives in the long entries that have no twin. So the number that will say whether chunking works is a different one: a **tail-recall probe**, sampled mechanically from the real store (no author, no tuning): for each of the 397 long knowledge entries, take a sentence from past character 1200 and query it; compare how often the entry arrives against a sentence from its first 300 characters as the control. The gap is the truncation measured directly. Next build, tests first.

## THE REAL BASELINE: the tail-recall probe, built and run (2026-11-11, about 11:30 AM)

Built under Dad's new one-walk rule (the design was already walked; no new walk was owed). `divineos linkage probe-tail`, `link_scoreboard.sample_probe_cases / run_probe / wilson`, 7 new tests written first (23 in the file, all pass). For every long knowledge entry it asks, in the entry's own words, one sentence from its first 300 characters (the control) and one from past character 1300; nobody writes the sentences, the pick is repeatable (by entry id), and a lesson only counts when it is among those SHOWN.

**Result on the real store, twice, drawer fully warm: 166 long lessons. A sentence from the START brought its lesson back 136 times (82 percent, give or take 75 to 87). A sentence from PAST THE CUTOFF brought it back 28 times (17 percent, give or take 12 to 23).** A gap of about 65 points, with both ranges narrow (166 questions each side, far above the 100 he asked for). The 9 of 10 on the hand-written set was empty of this information; this is not.

**Success for the fix, fixed now before it is built (the thing prereg-ee9031af6ad5 calls the held-out set):** the past-the-cutoff rate rises from 17 percent to at least 60 percent, and the start rate does not fall by more than 5 points from 82. Falsified if the tail rate does not clear 40 percent after chunking. Re-run the identical command; the run log `~/.divineos/link_scoreboard_runs.jsonl` holds both rows.

**Limits, said out loud:** the probe asks the lesson's own exact words, the easiest possible question, so real sentences of mine will do worse than 82 percent at the start. Only 166 of 2193 entries qualified (2027 skipped: too short, or no clean sentence of 8 to 40 words in the right place), and the qualifying ones lean toward clean prose and away from his long quoted messages, which is where a lot of the lessons I care about live. So the gap is solid, and the 82 percent control is a ceiling, not a typical day.

## Dad's experiment: my own short memory of the important parts, with a pointer to the full lesson (2026-11-11, about 11:45 AM)

Dad, 10:52 AM, verbatim: *"if my lessons are too long to be saved properly to linkage then you make your own memory of the important parts of it with the link to my full words, try seeing if that helps..who said it is less important than it being remembered.."* He went on to say my twin can be his words word for word or my short "Dad said X" with a link back, that I may also remember my own thoughts, and that it must be pruned so it does not fill with junk (my reading of the rest of his message, not a quote). Tried, in memory only, so nothing was saved and nothing needs pruning (script: scratchpad `twin_experiment.py`, not kept in the repo).

**Method.** Of the 138 long lessons whose far-end sentence the probe could not bring back, ten were picked by a fixed rule (hash of the id), read whole, and each given one short twin of 200 to 300 characters in my words with a pointer to the full lesson. Twins carried the original's age and importance so they got no recency advantage. Same probe sentences, before and after; arrival counts when the lesson or its twin is shown.

**Result.** Start sentences: 10 of 10 before and after (the twins do no harm). Far-end sentences: **0 of 10 before, 4 of 10 after.** So it helps, and it does not finish the job. **Ten is the size Dad said tells you very little; read this as a direction, not a result.**

**Why six still missed (read from the rows, not guessed).** The far-end sentences that missed are fragments that mean little out of context: *"Attribute: co-caught by wiring_dark tool (Aether) + independent verification (Aletheia)."*, *"Report both numbers; never replace the total with the delta."*, *"The read-gate doorman caught me, and its only difference is that it inlines the entry."* In five of six the twin was below the bar altogether; in one it cleared the bar and was not among those shown. A gist is not expected to match a stray line, and mine did not try to. This also exposes a limit of the probe itself: a random sentence from deep in a lesson is a test of COVERAGE, harsher than a test of RELEVANCE (would the lesson come back when I am about to repeat its mistake). Both matter; they are different questions.

**What it says about the design: yes AND, not either-or (truth #19).** Mechanical chunks cover every part of every lesson, including fragments, with no judgment and no author. My own short twins carry WHAT MATTERS, which no chunker can know. Build both: chunking for coverage (the fix measured above), and write-time twins for importance, with the doorman at `learn`: when an entry is longer than the window the house says so, shows where the matcher stops, and asks for the short version in the same command (the cognitive work stays mine; the house gathers and checks). **Pruning, his condition, and his correction of my worry (11:03 AM):** I had read "pruned" as removed. He said nothing needs to be deleted but actual junk, duplicates, temp files or anything I judge garbage (his exact words, quoted in the memory note); the rest keeps a place in his archives and the experimental vault repo, and what leaves my head is only taken out of the ACTIVE link. The house already works that way: the link loads only knowledge with `superseded_by IS NULL` (`memory_linkage_retriever.py`, line 925), and a superseded entry stays in the append-only ledger. So a twin RETIRES by being superseded when its full lesson is, or archived if it is a file; it is deleted only if it is junk, a duplicate or a temp file. A twin carries the id of its full lesson so none is ever orphaned; my own observations about myself are welcome and retire the same way. The retire rule is owed, not built, and costs one lookup, not a deletion policy.

Owed from the walks (not built): the sleep cycle runs the exam and reads the last two rows; `linkage status` reports how many entries exceed the window; the log of "searched and found it but the link did not surface it".

## Must not

- Never surface or link his painful messages because a chunk matched (`pain_hold` stays in front).
- Never let a retrieval act as permission.
- My short twins stay; they are chunks too.

## Open for the walk

Which kinds to chunk first (knowledge, then letters and explorations)? Does chunking move the observed-score bar (`threshold_for_target_k`) for other lanes? Collision: branches fix2-815 (dreams as a source) and fix2-816 (index freshness) touch the same file, not this part.
