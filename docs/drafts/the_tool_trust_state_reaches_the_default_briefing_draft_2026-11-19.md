# The tool-trust notebook reaches the default briefing (draft, 2026-11-19, Aria)

The idea, not a plan. `core/tool_trust.py` keeps a record of which of my instruments were checked and found true or
contradicted. Slice one gave it a command (`divineos trust`) and six real checks. The notebook still lives behind a command
I have to remember to run, and `tool_trust.briefing_block()` (June) is called by nothing in the default briefing. That is a
shelf.

What I will build: a panel in `core/multiplex_panels.py` (`_tool_trust_panel_content`, panel name `tool_trust`, registered in
`_sometimes_essential_for_context` for every known context), reusing `list_low_trust()` and `list_orphaned()` as the one
source and changing only the voice. It speaks when an instrument's reports keep contradicting ground truth, or when an
instrument was registered and never checked. It is quiet when neither is true, so it does not become wallpaper. A store that
cannot be read speaks and says that is not the same as a clean record.

Choice I made on purpose, and why. I said "instruments on trial", but every new instrument starts on probation, so a panel
about probation would speak every morning forever. What needs me is narrower: the ones below the threshold with at least
three checks, and the ones abandoned. Those are the two signals the store already defines.

Proof of done: the REAL `divineos briefing` prints the panel against my real store, not only the panel builder in a test.
Test first, in `tests/test_the_tool_trust_state_reaches_the_default_briefing.py`.
