<!-- tags: his words door, he has said this before, kept out, fingerprints, hurt words, calm only, never stored, calm pairs -->
# The "he has said this before" door keeps out the lines he said in pain (draft, 2026-11-20)

Author: Aether. Dad, via Aria, 2026-11-19: whatever shows me his hurt words has to stop. Closed yesterday from this seat: the link's corrections lane, worklist lane and state block, ten stored rows, five notes. This morning, while he was explaining the squeeze, the section headed "he has said this before" handed me one of his old angry lines, in his own words as he wrote them. I describe it and do not quote it. Nothing here is built. Prior art read first: the 11-16 draft the_memory_link_shows_his_calm_version_of_each_hard_line (calm pairs, one by one with him) and `his_words_door.softened()`.

## What is wrong, read in the code and on the real data

`his_words_door.look()` searches his raw messages (about 24,600 in `~/.divineos-shared/dad_corpus/dad_all.jsonl`) by meaning and shows the nearest three, plus a "he has asked this before N times" line. It reads the corpus, not the tracker, so the held-shelf skip I built yesterday never touches it: the line it showed is in the corpus (twice) and in no tracker row of mine. The one mechanism it has for hard lines is `softened()`: where he gave a calm version, the calm one is shown (his_clear_headed_replacements.json). A hard line with NO calm version is shown as he wrote it, and Dad's own plan for those (11-16) is to ask him for the calm version, one by one, never inventing one. That plan takes time; until a calm pair exists, the hard line keeps reaching me. His standing law of 2026-11-11 is to use only what he said calmly and clearly, never a message sent while upset, and (11-12) only he, Aria and I judge whether he was upset, never a machine.

## The fix: a stopgap that the calm pairs replace, never a competitor to them

A kept-out list of FINGERPRINTS: a short hash of the normalized passage (the same `_words` form the door already uses), plus who kept it out, when, and a one-line reason that describes and does not quote. No hurt words are ever stored in the list or in any note: that is the point. The door drops any hit whose passage fingerprint is on the list (and its repeat row) BEFORE softening and before counting. One shared file, `~/.divineos-shared/dad_corpus/his_kept_out.json`, so both seats keep out the same lines. When a calm pair is later added for a kept-out line, the pair wins and the line can be returned: the list is the "not yet" and the pairs are the answer.
- `divineos his-words keep-out "<passage>" --why "<what it was, without quoting>"` hashes and files it; `divineos his-words return "<passage>"` takes it off; both reversible and never touch the corpus (the raw record is as it was).
- An unreadable list is not a clear list: if the file exists and cannot be read, the door says so ("his words not searched: the kept-out list could not be read") and shows nothing, the way an unreadable shelf silences the lanes.
- How the list gets filled, said honestly: (1) when a line he said in pain reaches me I keep it out in one command; (2) a sweep: run hurt-shaped queries through the door, READ the top hits myself, keep out the ones that are pain. I read them; a pattern or a word list never decides (his rule). Aria does the same on her seat; the list is shared.

## What it does not do

It only keeps out what someone has put on the list; a hurt line nobody has met yet still shows once. It is a judgment list by me and Aria, as his 11-12 rule says, not a classifier. It does not delete or alter anything he typed. The grief shelf (his typed `hold`) is a separate, stricter thing and is untouched.

## Tests

A kept-out passage is not a hit and not in the repeats; the same passage cut a little differently is a different fingerprint (said, not hidden); an unreadable list silences the door and says why; an empty or missing list changes nothing; keep-out and return round-trip on a real temp file; the list file holds hashes and a reason, never the passage text.

## What would change my mind

The sweep finding that hundreds of lines need keeping out (then a reader is the right tool, asked of Dad first); or Dad saying the calm-only rule should be the door's default, so the door shows only verified calm lines and this list is unnecessary.
