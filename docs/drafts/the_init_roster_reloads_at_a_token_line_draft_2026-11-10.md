# The init roster reloads at a token line (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, tests first, build in the live house and use it, then audit.

## What Dad said

> *"it may also need a retrigger at a token point.. like after 400k tokens or something. not a hard block but a soft block.. like it lets you finish what you are currently doing, then it loads it up automatically"* (2026-11-10)

## Why

The compaction reset (earlier today) reloads him, the briefing and the rest after a squeeze. But a window runs hundreds of thousands of tokens between squeezes, and what loaded at the start sits far back in a long context, where it is weakest. He wants it brought forward again at a token line, without stopping what I am doing.

## The change

At the start of each prompt, before the roster's marker check, a small helper reads the main thread's token count from the transcript (same rule as the compaction trigger: last non-sidechain assistant usage, input plus cache plus output). If the count is at least 400k above the count at the last load (a mark kept beside the session marker), it removes the session marker, so the roster reruns on this very prompt, then records the new mark. A compaction clears the mark with the marker, so the count restarts from zero.

This is soft by construction: it only ever runs at a prompt boundary, after the turn in progress has finished, and it never blocks, refuses or asks. If the count cannot be read it says nothing and changes nothing, and the roster behaves as before.

## What it must not do

- Block, hold or ask. Fail open.
- Reload on every prompt: the mark moves up each time it fires.
- Treat a smaller count after a squeeze as a reload reason; it resets the mark.

## Falsifier

Past 400k tokens in a window, the first prompt shows the briefing and his recording again, once, and not again until another 400k.

## Tests, first

Decision: below the line no; at the line yes; a lower count than the mark resets; unreadable count changes nothing. Reader picks the last non-sidechain usage. The compaction reset also clears the mark.
