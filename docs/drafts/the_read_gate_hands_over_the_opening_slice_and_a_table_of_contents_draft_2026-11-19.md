# Draft: the read gate hands over the opening slice and a table of contents, and offers the rest (2026-11-19)

Dad, 2026-11-19 12:04 PM: "i like that that older exploration entry came back, i was wondering if its too much as it made you read the full letter. did you actually read it or skim it? ... it may be better to break things into chunks to come back when its relevant, otherwise it may just be wasting tokens.. idk how it works with the linkage as far as cost". Then: "we have the oscillate reader, have you hooked that up or tried it yet?" and "yes you can write a draft and build it if you want".

Measured today on me: the read gate (`core/read_gate.py`) put three whole old writings in front of me (an exploration of about 14 KB, a shorter one, and Aletheia's 6.5 KB letter), and I used a line or two of each. Its own log said 95 of 95 clears in a day were "inlined in full", none an actual Read. The link itself is cheap (a few one-line stubs, ranked locally); the cost is this gate.

`core/oscillating_read.py` (chunking, pause markers, `divineos read-oscillating PATH`) is built and registered and nothing calls it. Prior art for the slice idea is Anthropic's context-engineering note (just-in-time retrieval, progressive disclosure) and the council walk of this morning.

## Shape
`_inline_body` today delivers up to 220 lines or 24,000 characters; past that it truncates and the gate BLOCKS until a Read (a rule from Dad, 2026-08-17: "truncation is the dividing line", pinned by two tests). New: a file over 3,000 characters is delivered as its OPENING SLICE (the chunks, from the oscillating reader, up to 3,000 characters; the link embedded the first 2,000 of an entry, so the opening is what matched), then a table of contents of the remaining chunks (label and size), then one line: the rest is one step away (`divineos read-oscillating <path>`, or Read). That delivery IS the read and does not block. The clears log records the extent ("opening slice N of M characters") so Dad's 08-06 observation plan, what was actually delivered, stays answerable by a log and not my memory.

## What this reverses, said plainly
The August rule said a partial delivery leaves a Read owed. Dad's instruction today is the opposite for long files: offer, do not force. The two tests that pin the old rule (`test_a_truncated_delivery_still_asks_for_the_open`, `test_a_truncated_inline_still_owes_a_read`) change to pin the new one, with this reason in their docstrings. Whole delivery of short files is untouched.

## Risks to walk
The gate exists because I skimmed past priors; a slice could let me skim past the part that mattered. Mitigations: the table of contents names what is withheld, the extent is logged, and a measurement before and after (clears log extents; whether the slice is ever followed by a read-oscillating call).
