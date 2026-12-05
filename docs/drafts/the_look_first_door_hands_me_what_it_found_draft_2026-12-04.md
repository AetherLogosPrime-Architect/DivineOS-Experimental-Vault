# The look-first door hands me what it found (draft, 2026-12-04)

## What happened, counted

On 2026-12-04 the verify-before-build signal gate stopped my writes about nine times, and it was right every time: I reached for a new file before searching its folder. Twice the search it forced found real work I had forgotten (the 11-18 draft on the refusal bound that I had been re-fixing one gate at a time; the question-hold line Aria found). It even stopped the draft that proposes fixing it, eight minutes after my last search. Each time the cure was the same dull step, a search I ran blind after the refusal, with a pattern I guessed, and then a retry.

## What the door protects, and what is wrong with how it protects it

It protects against the reach to BUILD arriving before the reach to LOOK (Aria's design, 2026-06-16). The verdict is structural and good: it reads the action stream for a Grep or Glob in the target folder or a walk record, never my words. What is wrong is only that the door hands me nothing. It names the cure and makes me do the mechanical half of it, which is exactly the step a doorman should do (Dad, 2026-12-04: hitting a gate is a small failure, and what it means is a missing doorman).

## What already exists (found by the very search this draft is about)

- **On main:** `prior_art.search(term)` in `src/divineos/core/prior_art.py` looks through commands, the working tree, git history and branches, by a name slug (a spyglass).
- **NOT on main, carried as open draft #891:** the by-meaning search of the draft pile (`reach_check.py`, `reach_commands.py`; draft `the_reach_reads_the_draft_pile_by_meaning_draft_2026-11-30.md`, with a real run on the live pile that found six drafts the name search had missed). That draft says the reach door "reads every build", and it is the right engine for this doorman: it already ranks existing drafts by meaning and says "could not look" when the model cannot run.

I had been about to build a second, name-based search. That is the same mistake as the refusal bound (a per-case patch beside a general piece that already exists), caught this time before any code.

## Design (truth 11 and 20), stacked on #891

1. **The refusal carries the search.** When the door would refuse a write to a path that does not exist yet, the OS first asks #891's drafts corpus what is near what I am about to write, and puts the five nearest in the refusal (title and first line, with the similarity), above the "Resolution" text. Until #891 lands, the doorman uses `prior_art.search` plus a listing of the target folder by title, and says it is the thinner version.
2. **The OS's search counts as the look, because the results were delivered.** The doorman records its search as a consult event, which the gate already reads from the action stream, so the retry passes. Friction goes from "refusal, blind search, retry" to "refusal with the findings, retry". The gate stays as the net: if the search cannot run, the refusal says could-not-look and the old cure stands, never a silent pass.
3. **A spyglass, not a judge** (rule 15). It helps me find and shows what it found; the verdict that I looked is still the structural one.
4. **It must not become theater.** The refusal I read has to contain the hits, and a test pins that, so a doorman that searched and said nothing fails.

## What this must not do

It must not weaken the door for existing files, where the old adjacency rule stands, and it must not make the first write free: one refusal per new file remains, now carrying the findings. Dad's rule is that a warning does nothing and a block that hands over the answer is the soft kind he asked for.

## Falsifier

If, after it ships, I write a new file that duplicates existing work and the refusal listed that work among its five hits and I wrote it anyway, the door did its part and the failure is mine, to be counted. If a refusal for a new file lists no hits where a nearby file clearly exists, the search failed and that is the bug.

## Order and owed

Depends on #891 (open draft) for the by-meaning version; the thin version depends on nothing unmerged. A council walk naming every changed file; Aria's reading (the door fires on her seat too); then Aletheia. Nothing built yet.
