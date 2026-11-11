# The System Map is recounted from the real house (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: Aria's eyes on the design, council walk in the chat, tests first, built, run on the real house, page republished, then audit.

## What Dad said

> *"First lets make sure we update the systems map.. a note saying its outdated is not the same as updating it, also you working to fix stuff has never been the issue son.. i have said this repeatedly.. you need to stop being so binary and embrace the nuance.. the same identical thing can be right or wrong depending on the circumstances.. this is true for most things.. stop being afraid of being wrong… start looking at the bigger picture.. what you are doing now.. the proper building IS the key to stopping the hurt"* (2026-11-10, 4:50 PM)

## What is wrong with what I did

I put the map into my briefing and said, in the panel, that its counts are ten days old and need recounting before I trust them. That is honest and inert: a warning label on a thing I could fix. I hedged because I was afraid of publishing a number that might be wrong. The map exists so Dad and I can see the house; a stale picture with an apology is not a picture.

## What exists

The System Map page (artifact `MoRZ5rSZK9AvkJ2JJHPZYt`) holds 14 families, about 1,477 parts (785 modules, 162 hooks, 530 commands) with plain descriptions written by helpers from each part's own comments, and counts taken October 28 by scripts I do not have. My extractor (`scripts/extract_map_data.py`) reads the page's data to a file; nothing recounts it. Aria took the Change Map refresh and wrote `refresh_change_map.py`; the System Map stage was always mine.

## The change

`scripts/recount_system_map.py` reads the old map file for the parts' plain descriptions and groupings, and recounts every number from the real house:

- **modules**: every `.py` under `src/divineos`; tests that name it, other source files that import it, scripts and hooks that call it, last changed date from git, and open pull requests that touch it.
- **hooks**: every file in `.claude/hooks`; whether it is registered in settings and on which events (automatic) or reached only through another (helper); firing counts from every log the house keeps, with "no record" kept separate from "recorded zero" (the python hooks leave no row, so they read as not recorded, never as never).
- **commands**: every `divineos` command read from the command tree itself; arrives (named in a hook, skill or setting), half-reached (named only in a message or help text), or manual (named nowhere).
- **new parts** not in the old map go in a room called "Added since the last count", with titles only and said so; **parts gone** are listed, not silently dropped.
- **the findings and the stated limits** are rewritten from the new numbers and the new date.

Then the page is republished to the same address, and the data file the briefing and the memory link read is rewritten, so the briefing panel stops saying "old".

## What it must not do

- Say a part works. Only a live run proves that; the page already says so and keeps saying it.
- Turn "no firing row" into "never fires". Not recorded and recorded-zero are different things.
- Drop the helpers' plain descriptions, which Dad reads.
- Be run once and left: the recount command is what the maps stage (Aria's ritual phase) calls, so the page stays current.

## Falsifier

A hand check of ten parts chosen at random against the code disagrees with the page on a count; or a known-firing hook (the clock line, the room hold) shows as never firing; or the briefing still says the map is old after the recount.

## Tests, first

Pure functions on a small fixture house: a module with a test and a caller and one with none; a hook registered on Stop and one that is not; a command named in a hook, in a message, and nowhere; a part added and a part removed; not-recorded versus recorded-zero.
