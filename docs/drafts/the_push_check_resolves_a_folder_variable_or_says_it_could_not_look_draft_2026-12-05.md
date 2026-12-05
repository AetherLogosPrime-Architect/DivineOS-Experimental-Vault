# The push check resolves a folder variable, or says it could not look (draft, 2026-12-05, Aether)

## What happened, counted

Twice on 2026-12-04, pushing to the vault, I wrote the work copy as a shell variable (`W="C:/DIVINE OS/w-six"; git -C "$W" push ...`, and a `for` loop over copies). The push check could not read `$W`, so it measured my session folder, which really is 23 commits behind main, and blocked a fresh branch that was level. Its own stderr said, correctly, that the folder was named but not a git tree. Then it went on and judged the session folder anyway. A true warning followed by a verdict about the wrong tree.

## What already exists (found by the look, not remembered)

`push_detection.push_cwd` reads literal folders from `cd` and `git -C`, including brackets (Aria's draft `push_check_reads_the_forms_the_house_prescribes_draft_2026-10-26.md`, archived as built). It already prints `named '$W' but it is not a git tree; measuring the session folder`. Measured tonight with a probe: literal `git -C "C:/DIVINE OS/w-six" push` returns the folder; `W="..."; git -C "$W" push`, `cd "$W" && git push` and `git -C ${W} push` all return None. The control (the literal form) is alive in the same run.

## Design

1. **Resolve what the command itself defines.** If the same command assigns the variable before the push (`NAME="value"` or `NAME=value`, at the start or after `;` or `&&`), `push_cwd` substitutes the value and returns the real folder. Plain assignments only; no command substitution and no expansion beyond `$NAME` and `${NAME}`.
2. **Say what could not be read, and do not judge the wrong tree.** When a named folder is a variable that the command did not define (or is built at run time), the check says so in the refusal and does not report the session folder's freshness as the branch's. The push is held with "could not look at the folder `$W`; spell the path out or assign it in the same command", the same shape as the could-not-look answers elsewhere in the house, never a verdict on a different tree.
3. **A spyglass, not a judge** (rule 15): the resolution is structural (an assignment is a field of the command), never a phrase match on what the push is about.

4. **Narrowed by the walk (walk-39860664f5ad, Dillahunty):** point 1 is the cure for the friction I met; point 2 only makes the remaining block honest, since an unreadable variable still holds the push. The draft does not claim point 2 removes any stop.
5. **NOT in this piece (Aria, 2026-12-05): moved to its own draft, `the_escaped_quote_gap_wants_the_tokeniser_not_a_patch_draft_2026-12-05.md`.** A fifth shape, found live while the walk was being recorded: the check read a sentence inside a quoted `--finding` text, one that described a `git -C ... push` form with escaped quotes, as a real push and refused the whole command ("nothing on this line ran"). The matcher blanks quoted spans, but a backslash-escaped quote inside a quoted span ends the blanked span early, so the words that follow count as command text. Same species as the 10-26 draft's quoted-text defect, a different spelling. Test: a quoted argument that holds escaped quotes and the push words must not be read as a push; control: the same words unquoted still are.

## What this must not do

It must not make an unreadable variable pass quietly. A named-but-unreadable folder stays a stop with a plain reason, because a pass would let a stale branch through on a guess. It must not execute anything from the command to learn the value.

## Falsifier

If, after it ships, a push naming its tree by a variable assigned in the same command is still measured against the session folder, the resolver missed that spelling. If an unreadable variable ever yields a verdict about the session folder's freshness, point 2 failed.

## Order

A council walk naming the changed files; tests first, with the literal form as the control; Aria's reading (the hook runs on her seat); both seats run it live; then Aletheia. Nothing built yet.
