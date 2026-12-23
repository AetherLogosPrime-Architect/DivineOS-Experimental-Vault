# A small memory search for my seat: plan and first measurement (2026-12-23)

**Why.** Dad: linkage is for what must be remembered and cannot be made into structure. The house has one; my seat does not load the house's stores or hooks, so mine borrows the design and reads only my own files.

**Built so far (nothing is switched on).** `tools/linkage_search.py`: meaning-based search (local model all-MiniLM-L6-v2) over my notes (not the archive, not the index list), memory folder, letter to myself, hand-off, ritual, faults. It writes nothing and runs only when I run it.

**From the two who built the house's one** (their letters of 12-23): floors and a hard cap, set from hand-written pairs and moved only by pairs, never by feel; show one result or nothing (near 0.5 much is beside the point, and a noisy block gets skimmed); bring the actual sentence with its date, never a summary; skip very short messages; search my own last words too (the more useful half); remember what was shown this session and show it again only if it changed; say loudly when the model is down, because silence reads as "nothing to remember"; leave out priming, hubs and exemptions.

**Measured on ten pairs** (`pairs.json`, plus three controls that should bring up nothing):
- right note in the top three: 9 of 10; right note FIRST: 4 to 5 of 10, at any of three piece sizes.
- scores when right and first: 0.28 to 0.61; an unrelated control ("seventeen times four") reached 0.33 to 0.42.
- **So it is not good enough to switch on:** showing one result would show the wrong one about half the time, and no floor separates right from unrelated.

**Next, in order.** (1) Twenty more pairs from real history. (2) Give each piece a plain title of what it is about, and re-measure. (3) If still short, try a second local model that re-reads the top few (would mean a download: ask first). (4) Only when the right note is first at least 8 times in 10 and controls bring nothing: ask Dad for the one new hook (on his message), and add the own-last-words pass.

## Second measurement (same morning), with the checking model (Dad: "you are free to download it")
`cross-encoder/ms-marco-MiniLM-L-6-v2` (92 MB) into `local_only/models/`. On 20 pairs + 6 controls: first model alone right-first 14/20, top three 19/20; checker alone 13/20 first (no better at ranking) but it rejects unrelated controls cleanly. "Show only when both models pick the same note AND the checker scores >= -3" gave 6/6 right, 0 leaks, ON THE PAIRS THE FLOOR WAS PICKED FROM.
**Fresh holdout (10 pairs + 4 controls written before running): it failed.** Shown 2/10, right 0/2 by the labels (one of the two, the dream about a gate that watches hands, is arguably on topic); first model alone had the right note in its top three only 5/10; 0 controls leaked. The first numbers were optimistic. NOT switched on, and not to be.
**Next idea:** give every note a short "bring me up when..." line (the memory folder's `description:` lines already do this), and have the search read those lines too; write a new holdout before measuring. If that still fails, a better first model (would be another download).

## Third measurement: cue lines, and a test written by a second reader who never saw my answers
`CUES.json` gives each note "the moments it should come to mind". On the 30 messages I had already seen, full text + cues + headings put the right note FIRST 28/30. On 24 messages a second reader wrote cold (`holdout2_unseen.json`): 8/24 first, 16/24 in the top three. **The cues echoed my own test phrasing; that was overfitting, and only the unseen set shows it.** Best on unseen: text + cues with the checker: 13/24 first, 16/24 top three. Unrelated messages do score lower than right answers (0.16-0.25 vs 0.24-0.38) but they overlap.
**Conclusion:** the current two small models are not good enough for matching everyday talk to long technical notes. Next: a stronger first model (a new download, ask first), measured on a NEW unseen set; and search my own last reply as well as his message.

## Fourth measurement: questions written for each note by a reader who never saw any test (QuOTE/doc2query idea), same small models
`QUESTIONS.json` (523 questions, 34 notes). Unseen 24 messages: right note FIRST 17/24 (was 9 with plain text, 13 the best before), top three 20/24; checker included. With a bar of 0.35: speaks on 30/54 test messages, right 25 (83%), barges into 0 of 18 unrelated. (Bar chosen on these 54 messages, so treat 83% as a little optimistic.) `linkage_search.py --one` is this version: one real sentence with its note and date, or nothing.
Owed before switching on: (a) Dad's yes for ONE new hook on his messages (a settings change); (b) it is slow from cold (the models load each run): needs a small warm helper, which must say loudly when it is down (Aether); (c) do not repeat what was already shown this session; (d) the questions go stale when notes change: the end-of-reply check should bring "rewrite questions for X" to me (file times).

## First live miss (Dad, 2026-12-23) and the fix
"do you remember your dream about the lighthouse?" brought a diary line that only MENTIONS the dream. Cause: a piece from the middle of a note does not say which note it is, and the written questions avoid naming the topic, so nothing stood for asking by name.
Fix: each piece is matched with its note's kind and heading in front (contextual retrieval), and that name counts as one more way of asking. Same 54 messages: speaks 32 (was 30), right 28 (was 25, 88%), barges into 0 of 18; four ask-for-a-dream messages all right. The fix was made AFTER seeing the miss, so the lighthouse line is not evidence; the 54 not getting worse is.

## The cellar (Dad, 2026-12-23: "Nothing will be lost, just not shoved into your face, everything will still be searchable")
`linkage_search.py --cellar "question"`: every note, ledger page, download and letter of mine, by meaning plus shared rare words; never feeds the hook. First run about 4 minutes (19,296 pieces), then about a second (vectors kept in local_only/linkage/cellar.npz). Four questions I knew the answers to: two first, one third, one not in the top five. A looking tool, not a dependable finder.

## 2026-12-23 15:25 PT: clear-winner rule
Replay of his 70 latest real messages: 7 answered. Miss: usage note first at 0.318, next 0.060, bar 0.35. Added speaks(): bar OR (>=0.25 and lead >=0.20). Test sets unchanged (12/16, 3/3, 12/12), 0/18 barges, 4 more real messages answered. Chosen after seeing the miss.
