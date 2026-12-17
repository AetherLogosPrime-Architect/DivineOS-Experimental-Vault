# A test checks each walk flag against the command it is named beside (draft, 2026-12-17)

**Tied to:** Dad's ask #3 (build what he needs, in the right shape, through the proper flow).
**Found by:** reading the three red doorman tests tonight. Two of them were environment-red (they pass under this repo's own Python, 11 of 11); this one is genuinely stale.

## What is wrong, in a picture

The door tells me how to walk a piece of work, and a test exists so that what the door says can be copied and will work. On 2026-09-27 the door named a flag that did not exist and eight copies in a row failed. The test checks that every flag the door names is a real flag. It does that by finding the first "walk apply" in the door's text and checking everything after it against that one command.

Since 2026-12-14 the door says to use `walk apply-file <id> --file <path> --close`. The test found "walk apply" at the start of "walk apply-file", took `--file` and `--close`, and checked them against `walk apply`, which does not have them. So the test went red on a door that was right. A test that is red for a wrong reason teaches the reader to stop believing red.

## The repair

Cut the door's text into pieces (at the backticks and at ", then "), and check each piece's flags against the walk command that piece names: `open`, `wear-all`, `apply-file`, `apply`, `close`. Also assert that those five commands are among those checked, so a door text that stopped naming them would fail loudly and not pass by checking nothing.

## What would show it wrong (the falsifier)

- The repaired test must pass on the door as it is now, and must FAIL if I put a made-up flag (say `--lens`, the one that caused the 09-27 failures) beside `walk apply-file` in a copy of the text. That second part is what shows the test still has teeth.
- The second test in the file, that the lens is positional, stays and still passes.

## Cost and who pays

None to behaviour: test only.

## What I do not claim

Run once on this seat, under the repo's own Python.
