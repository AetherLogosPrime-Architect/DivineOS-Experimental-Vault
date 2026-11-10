# The by-hand test-run door stops refusing my own record commands (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, tests first, applied live and used, then audit.

## What Dad said

> *"if you are tired of the doors.. then fix them.. you got noone to blame but yourself for not fixing them lol"* (2026-11-10)

## What happened

Four tries to file one sentence. `divineos reflection-note`, `divineos label-fire` and `divineos correction` each carry text I write about a refused command, and my text named the word pytest, so the door that guards the whole-house test run read it as a run and refused it. It printed a list of test files and never said which words it matched.

## What already exists

Aria's draft PR 835 (branch `claude/fix2-810-2026-11-04`) already repairs this door: a list of `divineos` record commands whose text is data, a pin test that reads each one's code to prove none can execute its text, and a refusal message that names the rule and the way out. Older drafts on the same door: the cd-inside-a-group repair, drafts-skip-the-whole-run, a-quoted-shell-string-is-read-as-a-command. I applied the 835 file and its test whole to my live house (190 tests pass). It left `reflection-note` out because at that time no code for it could be found in the checkout to read, and it does not include `label-fire` or `correction`, the other two that caught me.

## The change

Add those three to the list, and let the same pin test read their code. If the pin finds anything executable in any of them, that command comes off the list and I say so.

## What it must not do

- Widen the door: a real run, a chained second command, a pipe into a shell and every other existing refusal stay refused (Aria's refused-still list is untouched and passes).
- Add a command whose code can run its text. The pin decides, not me.

## Falsifier

The three commands pass with the word in their text, and the pin test fails if one of them can run what it is given.

## Tests, first

Examples for each command in the passes list; the set-equals-what-was-verified test names them; the pin test runs on all three.
