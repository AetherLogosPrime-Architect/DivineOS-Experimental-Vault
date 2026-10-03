# Review is blanket again — draft, 2026-09-29

**Status:** draft. Next: council walk, build, test, Aria, Aletheia.

## Why

#536 (merged this morning) rewrote rule 8 so that anything listed in `scripts/review_exempt_paths.txt` (letters, exploration, dreams, Aria's explorations, Aletheia's audits, memory, drafts) needs no review before merge. Andrew ruled the same evening that this is wrong:

> *"the correct version is version B not A, version A gives the optimizer an incentive to take that route as it costs less than getting an audit, so everything is checked, even the mundane stuff"*

This matches what he said on 09-19, quoted in #519: *"yes we made it blanket review, because otherwise it just leaves a big hole."* Aletheia accepted the ruling (09-29: *"The list itself is wrong. I'll review the reversal as its own request"*). Her confirm of #536 stands for its other half, the merge gate that had still been asking the retired protected-list question.

## What changes

The exempt list is the lever the ruling names: any file on it is the cheaper route. So the change removes the lever, not only today's entries.

- **Rule 8 and the kiln line in CLAUDE.md** go back to blanket wording, the same text #519 carries.
- **`scripts/review_exempt_paths.txt`** moves to `archive/superseded/2026-09-29_review_exempt_list/`, with a README saying what it was, why it went, and his words. That follows his rule: when something is replaced, the old one goes to the archive.
- **Its three readers** stop treating any path as exempt:
  - `scripts/ci_check_guardrail_trailer.sh` (lines 85, 396, 585): the "no code lands, so no review is owed" branch goes. Every merge needs the trailer.
  - `scripts/ci_merge_review_check.py:328`: exempt paths no longer subtract from what must be reviewed.
  - `src/divineos/core/work_item_doorman.py`: see the walk below. It keeps its exemption, renamed to its own list.
- **Tests** that pin exemption (`test_ci_check_guardrail_trailer.py:171,286`, `test_work_item_doorman.py:29`) are rewritten to pin the opposite: a letters-only merge still needs review.

## Changed by the council walk (9 lenses, recorded)

- **Dijkstra: two policies share one list.** The two CI checks use it to decide review. `work_item_doorman.py` uses it to decide whether an edit needs a registered work item, which is why writing a letter doesn't open one. Andrew ruled on review only. So **the doorman keeps its exemption, under its own list and name** (`scripts/work_item_exempt_paths.txt`), and only the review path loses it. That way changing one policy can never again silently change the other.
- **Hoare and Schneier: remove the branch, don't empty the list.** All readers already treat a missing list as "review everything". But an empty list is one edit away from refilling, and that edit would itself be letters-sized. So the exemption branch comes out of both review checks.
- **Holmes: the old quote in the code must go.** `ci_check_guardrail_trailer.sh` quotes his 09-07 words (*"the only exception are docs like letters and explorations etc"*) as the current rule. His 09-19 and 09-29 rulings supersede it. It gets replaced with the current ruling and dates, so it can't be served as current again.
- **Knuth: zero files.** An empty net diff must not start demanding a trailer it cannot have. That gets its own test.
- **Feathers: rewritten tests must fail on today's code first.**
- **Shannon:** the "every file is exempt prose" PASS message goes.

## What does not change

#536's fix to the merge-review gate, which asks the current question instead of the retired protected-list one, stays.

## Falsifier (counted in events)

After this lands, one merge to main whose only changes are letters, dreams or explorations, with no External-Review trailer, passes CI. If one does, this failed.
