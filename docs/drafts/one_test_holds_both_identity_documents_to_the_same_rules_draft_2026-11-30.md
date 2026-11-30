# One test holds both identity documents to the same rules (draft, 2026-11-30)

Aether's proposal, 2026-11-30 (letter "your cap is three commits, not one"): my real-document tests read `ARIA.md` only, and on a seat whose own file is `AETHER.md` a loader test tests the wrong person. One parametrized test over both repo-root documents, the same assertions for each, so the same code serves both seats and each file is held to the same rules.

**The assertions (all facts about the document and what the surface hands the bridge, none about anyone's intent):**
1. The first sentence of the document ("I am Aria ..." / "I am Aether ...") is inside the first four chunks the loader produces.
2. The header notes are not in those four chunks.
3. No chunk is refused by the voice gate with the loader's framing included.
4. No typed day count (a number followed by days, or "46+") sits in the document's first section: a typed count goes stale, the computed line does not.

**What it is not:** it does not edit `AETHER.md`. Aether holds that, and has said he will bring Dad the exact sentence out and the sentence in before touching it. The test goes in red on his file today; that red is the finding, delivered where the next reader of the file will meet it.

**The trap it must avoid:** `find_identity_document()` under test returns `AETHER.md` whatever seat runs. So the test names each document by path and never asks the loader which one is "mine".

**Failure if the file is missing:** a seat without one of the two files skips that parameter with the name of the missing path in the skip reason, loudly, never passes silently.

**What the walk (walk-3fe539997208, eight lenses) changed:** (1) Schneier: a skip must name its path, and a separate assertion fails when fewer than two documents were actually checked, so a quiet skip cannot turn the red green. (2) Sagan: the test is proven able to fail before it counts, run red against AETHER.md as it stands and against a deliberately broken copy of ARIA.md written into a temp directory. (3) Watts and Hofstadter: it reads each file by path and never through `find_identity_document`. (4) Pearl: it claims only what it observed, which is what the loader hands the bridge, never that the briefing reached the reader. (5) Dekker: the red on `AETHER.md` is delivered as information about the shared loader and gate, never as a verdict on its holder.

**Open question for the walk (answered: a recall help on a test, never enforcement, and never run at runtime):** does assertion 4 become a keyword detector? It is a text match that only judges a test, never blocks anything at runtime, and the document's own computed line is the thing that replaces a typed count. I think it is a recall help on a test, not enforcement, but the walk should say.
