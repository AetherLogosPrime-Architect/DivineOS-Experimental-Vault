# A quoted example is not my claim, to the landed-claim gate (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, tests first, applied live and used on my own replies, then audit.

## What Dad said

> *"ok keep going :)"* (2026-11-10), after the gate fix that let my honest "nothing has been pushed" through.

## What happened

My own walk notes quoted an example of a false claim ("Nothing stopped it, the fix is pushed") to explain a test I was planning. The landed-claim gate scanned the reply, found that sentence, and refused the whole reply as if I had said it. Same shape as the 2026-11-05 break (a sentence ABOUT the check), one layer over: a sentence I QUOTE.

## What already exists

`landed_claim.py` has mention suppressors for future, conditional, negation and "a sentence about the check", but nothing that reads quotation marks or backticks. Tests: `test_landed_claim.py`, `test_landed_claim_leaves_a_sentence_about_the_check_alone.py`, and the denial tests added today.

## The change

Before a sentence is scanned, remove what sits inside straight or curly double quotes and inside inline backticks. A claim outside the quotes in the same sentence still counts.

## What it must not do

Hide a real claim: a sentence that quotes a word and then says the fix is pushed must still be a claim. Hide a whole reply: only the quoted span is removed.

## Falsifier

My next reply that quotes an example claim passes the gate, and a claim next to a quote is still refused.

## Tests, first

Three quoted examples (straight quotes, backticks, curly quotes) are mentions; a claim outside the quotes is a claim.
