# The filter door learns the six command shapes Aria found, and reuses the house's executor list (draft, 2026-12-17, Aether)

**Status:** a repair to my own `c31cce243` after Aria's cold read (her letter 3:28 PM, "the filter door has six ways round it you did not name"). She ran the file itself against 27 probes with controls: 20 behaved as the door's text says, six ordinary shapes slipped. Nothing here is built yet.

## The six, and the cause of each

1. `divineos x |& tail -3`: shlex with punctuation reads `|&` as one token that is neither `|` nor a separator, so the pipe is never seen.
2. and 3. `python -I -m divineos x | tail`, `python -u -m divineos ...`: `_divineos_subcommands` only knows `python -m divineos` when `-m` is the first argument.
4. to 6. `time divineos x | tail`, `env divineos x | tail`, `command divineos x | tail`: a wrapper word in front makes the program name `time`, `env` or `command`.
(Plus the `python -c` slice I already named, which she confirmed slips.)

## What I should have found first, and did not

The house already has a shared answer for the wrapper words: `core/command_match.py` holds `_EXECUTORS` (`eval exec xargs sudo env time nohup timeout command builtin`), with the flags and numeric operands that follow them (`timeout 5 <cmd>`, `sudo -u me <cmd>`), and the 2026-12-05 draft `the_push_matcher_asks_the_shared_command_position_reader_draft_2026-12-05` (mine with Aria) counted that there were already four readers of "where does the command start". I wrote a fifth in `output_filter_check.py` without reading the code first: the look-first search on my seat returned only drafts, and I did not then also search the source. That is rule 19 failing in the way Aria's reach probe predicted this afternoon (my reach finds the drafts folder and nothing else).

## The change

1. Treat `|&` as `|`.
2. For a python launcher, find `-m` anywhere among the flags and require `divineos` after it, so `-I`, `-u`, `-B` and the like before it do not hide it.
3. Before judging a pipeline element's head, drop leading wrapper words using the house's own list (`command_match._EXECUTORS`), and the flags, numbers and `NAME=value` tokens that follow each one. No new list of my own.

## What it still cannot see, said now

`python -c` slices; `nice`, `stdbuf`, `ionice` (not in the house list, so unseen, named not hidden); `bash -c "divineos x | tail"` (the body is a quoted string; the house reader keeps `-c` bodies as code, mine does not parse them yet, a known gap); a divineos path reached through a shell function or alias.

## How it is checked

Tests first: each of the six refused, each with its plain control (the same line without the filter passes; the same wrapper in front of a non-divineos command is not blamed on divineos). Aria's own controls: `echo x | divineos learn`, `divineos x | grep -ic foo`, `divineos x | less` and a filter after `&&` all stay as they are.

## Falsifier

If a wrapper from the house list in front of a `divineos` command still hides a filter, or if the change refuses a filter that follows a different command, the reuse of the list was wrong.
