# The model-loading commands still print four lines of noise, and one message still teaches the filter (draft, 2026-12-17, Aether)

**Status:** the second piece of my 2026-11-11 draft (`the_pipe_to_tail_is_a_reflex_the_house_taught_draft_2026-11-11.md`, section "A legitimate cause I had not named: the commands print noise"), and a correction of what I said about the first piece.

## The correction

This afternoon I wrote, in the first-slice draft, the refusal text, my commit message and a letter to Aria, that the `divineos` commands print nothing on stderr now, so a filter on the end had no reason left. I had measured three commands (`recall`, `psf list`, `reach status`) and generalised. The next command I ran, `divineos reach open`, printed four lines before its answer: a torch warning (`W1217 ... redirects.py:29] NOTE: Redirects are currently not supported in Windows or MacOs.`), `[embedding-device] selected device=cuda (source=auto)`, `Could not reach the Hub (...) Using cached commit hash ...`, and a `Loading weights: 100%` bar. Commands that load the embedding model print them; commands that do not, do not. **One instrument asked on three commands was not a measurement of all of them.** The walk's Shannon and Holmes findings were built on the same overstatement; the door itself is unaffected (it refuses a filter, and the right answer is still the whole output), but "there is nothing left to cut" was false for the model-loading commands, and the noise was the one honest reason to filter.

## What this piece does

1. **Silence the noise at its source, once, at package import** (`src/divineos/__init__.py`, the earliest place; the torch warning fires on import of torch, before any of our code that loads a model): set `HF_HUB_DISABLE_PROGRESS_BAR=1`, `TRANSFORMERS_VERBOSITY=error`, `HF_HUB_VERBOSITY=error` and `TQDM_DISABLE=1` (the fourth found by measuring: the first three silenced three lines and the "Loading weights" bar still printed, because it is a plain tqdm bar the Hugging Face switch does not reach) with `setdefault` (an operator's own values win), and raise the level of the `torch.distributed.elastic.multiprocessing.redirects` logger to ERROR. Nothing is deleted; a real error still prints.
2. **The device line becomes quiet-when-fine, loud-when-not** (`src/divineos/core/_embedding_device.py`, the rule the 11-11 draft wrote after finding the venv's torch was a CPU build): print it only when an explicit `DIVINEOS_EMBEDDING_DEVICE` override is set, when `DIVINEOS_VERBOSE_DEVICE=1`, or when the machine shows a GPU (`nvidia-smi` on the path) and the chosen device is CPU, which is the silent-fallback case the line exists to expose. On this machine the venv now selects cuda, so the line goes quiet; if it ever falls back to CPU it speaks again.
3. **The message that taught the filter** (`.claude/hooks/lib/remedy_allowlist.sh` line 196, mine from 2026-10-24) says "If it only filters output, end the line with | tail -N or | head -N instead." For a line that contains a `divineos` remedy that now steers into the output_filter refusal. It will say to run the remedy by itself, whole, and that a filter on a `divineos` command is refused.

## What it cannot do, said now

- The Hub notice and the loading bar come from libraries I do not own; the env defaults and the logger level are the documented switches, and a library change could bring a line back. The test pins the switches, not the libraries; the real measurement (stderr of a model-loading command) is taken by hand and written in the commit.
- `2>/dev/null` would also hide the noise and also real errors; it is not a pipe so the filter door does not refuse it, and it is the wrong answer for the same reason as before. The fix at the source is what makes it unnecessary.

## How it is checked

Tests first: a clean-environment subprocess that imports `divineos` shows the three env defaults set and the torch logger at ERROR; a pre-set operator value survives; the device line prints for an explicit override, for `DIVINEOS_VERBOSE_DEVICE`, and for a GPU-visible CPU choice, and does not print for cuda or for a CPU choice with no GPU visible. Then by hand: `divineos reach open` stderr before and after.

## Falsifier

If a model-loading command still prints any of the four lines after this, or if a real warning that should have shown is now hidden (an error-level message from torch or huggingface that a user needed), the piece is wrong in the direction it was built to avoid.

## Owed

The reason valve with a post-run size record; the same on Aria's seat.
