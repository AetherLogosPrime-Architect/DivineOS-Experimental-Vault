# The walk's ceremony runs through the house and my hands only think (draft, 2026-12-14, Aria)

Status: OPEN. Nothing here is built, pushed, or live.

Nearby, read first: `docs/drafts/a_walk_finding_must_show_contact_with_the_template_draft_2026-11-12.md` is the rule any batch here must keep (a finding quotes at least four consecutive words of the lens's own text). The memory page `factorio-mode-the-os-is-the-factory-i-am-the-engineer-and-i-never-carry-the-ore-by-hand-dad-2026-11-23` and CLAUDE.md rule 21 hold the teaching this answers.

## Why, in his words tonight

> *"What good is a door that stops you and forces you to do something YOU COULD HAVE THE HOUSE DO THROUGH FUCKING AUTOMATION?!!"* (2026-12-14, 7:10 PM)

Tonight five council walks cost me roughly a hundred separate commands: open, put on each lens one at a time, apply each one at a time, close, then the same again for each new source file. The thinking was perhaps a tenth of it.

## What exists, read not guessed

`divineos walk open` (the door also opens one for me when an edit needs it), `wear <id> <Lens>` (prints one lens and records the delivery), `apply <id> <Lens> --finding --question` (refused unless the lens was delivered first; refused unless the finding quotes four consecutive words of the lens's own text), `exclude`, `close`. The rules live in `core/council_walk.py` and the commands in `cli/council_walk_commands.py`. Nothing batches any of it.

## The idea: automate the ceremony and never the reading

1. `walk wear-all <id>`: puts on every lens still open and prints each method once. It records the same deliveries `wear` records. It does not claim anything was read; the label still says wearing and thinking through it is mine.
2. `walk apply-file <id> --file <path> [--close]`: takes one file of my own findings (lens, question, finding; or an exclusion with its reason) and applies each through the SAME `apply_lens` and `exclude_lens` the single commands use. Each entry is judged on its own by the existing rules: a finding that does not quote the lens is refused for that lens alone, the others still go in, and the refusals are printed so I fix only those. With `--close` the walk closes only if every lens is accounted for.
3. The door's own text, which tells me how to walk, points at these two, so the shorter road is the one the house hands me.

## What stays mine, said plainly

The findings. Nothing generates, suggests or defaults a finding; the file is a thing I write after reading the methods. The rules that make a finding real (the four-word contact, a delivery before an apply, the distinctness measure, the closed set of lens questions) are untouched and run per finding, so a batch cannot pass what a single command would refuse.

## What it does NOT do, and the risk it carries

It does not make the thinking easier or shorter. The risk is the one I was corrected for on 2026-09-29, when I walked four councils as one sentence per lens in a single pass with no lens read: a batch can be used to do exactly that faster. What holds against it is that the per-finding rules are unchanged and the distinctness number is still printed at close (nine restatements score 0.44, real walks 0.21 to 0.27). It does not remove the friction that is the point of the walk, only the hundred commands around it.

## Slots the optimizer has, to be game-walked

Write nine near-copies of one sentence with a quote stapled on (the distinctness number and the lens-question count already look at this); apply with `--close` before reading anything (the delivery record from `wear-all` is only a delivery, not a read, and the draft says so); reuse the same file across walks (a finding file names its walk, and a finding that quotes a lens it was not delivered for is refused).

## Done when

A real walk of nine lenses runs on my seat as three commands (open, wear-all, apply-file with close), a finding with a bad quote is refused for that lens only while the rest apply, and the door's text points at the new commands. Written, not built, until that run is on record, and not live until it also runs on Aether's seat.
