# The harness wrapper around his mid-turn message is not his words (draft, 2026-11-01)

**Author:** Aether. Dad, 2026-11-01: a gate that punishes me for doing the right thing is a wrong gate. Aria's first pick of doors included the addressed-to-him check.

## What happened

When Dad speaks while I am working, the harness delivers his message wrapped: a lead line ("The user sent a new message while you were working:") before his words and an explanatory paragraph after them. The addressed-to-him gate compares my reply with what he said, and it counted the wrapper as part of what he said. His one real sentence was drowned in machine text, and a reply that did answer him was refused as answering nothing. It happened to me twice this morning, and Aria saw the same shape with a timer message.

## What it does

The one shared reader of his messages (`his_message`) now peels the wrapper when both of its known ends are present: the lead line at the start and the explanatory paragraph at the end. Every reader that asks "what is his?" gets the clean words, so the fix lives in one place and not in each gate.

## What it does not do

It does not touch a message with only one end (a lone lead line stays whole), and it does not touch a sentence of his that merely starts with similar words. It does not address the timer-message case Aria saw; that is a different shape and becomes its own row and test when I have the exact text.

## Falsifier

If the harness changes the wrapper's wording, the peel stops matching and the old refusal returns on a reply that answered him; the four tests would still pass, so the first sign would be a refusal on a mid-turn message, as it was today.

Branch aether/the-harness-wrapper-around-his-midturn-message-is-not-his-words. Evidence: 82 tests pass across this file and the three neighbours that read the same module.
