<!-- tags: walk, transcript, forged record, receipt, second witness, harness folder, odometer, no keyword detector -->
# The walk receipts get a second witness (draft, 2026-11-20, Aria)

Status: draft, nothing built. Aether's transcript check (79464c364, in his tree) makes `walk apply` / `walk exclude` ask the session transcript for a whole-file Read of the lens file whose result holds `RECEIPT for <lens>: <token>`. He named the hole that remains: a transcript forged by writing into the harness's own file. He asked for a guard on shell writes under the harness projects folder, and I took it.

Prior art searched (2026-11-20): `rg` for the harness projects path in `.claude/hooks` and `src/divineos/core` finds only `auto-cycle-token-trigger.sh`, `check-cleanup-period.sh`, `context_tokens/__init__.py`, `memory_sync.py`. All of them read it or set its retention. Nothing guards writes to it. A Grep of `docs/drafts` for receipt / second witness / forged finds fourteen drafts; the nearest, `a_walk_finding_needs_the_lens_loaded_first_draft_2026-10-24.md`, is about the lens being loaded before a finding and does not mention the transcript, and `the_receipt_names_the_sender_draft_2026-11-17.md` is about letters. None defends the transcript.

## What I first reached for, and why I am not building it
A hook on Bash that looks for a write into the harness folder by reading the command text. That is a pattern that judges and blocks, which Dad has refused (never a keyword detector to judge, enforce or prevent). It is also easy to get past: any interpreter, a variable holding the path, `cd` then a relative path, a script file written first. A text guard only stops the careless, and the careless are not who this hole is for.

## The shape I would build instead: ask a second witness about the same fact
The odometer rule: demand a fact that exists only if the work happened. A forged transcript line is a fact someone can write. A fact written by a second party the writer cannot reach in the same move is harder. So:

1. **A second record of each Read, written by a hook the agent does not call.** A PostToolUse hook on Read appends `(session id, tool-use id, absolute path, byte length returned, hash of result)` to a house store outside the harness folder. The walk accepts a receipt only when the transcript holds the Read AND the second record holds the same tool-use id with the same path and result hash. A forger has to forge both.
2. **A tamper tell on the transcript itself.** At each of those hook runs, also record the transcript's size and a hash of its first N bytes. Later, a file that is smaller than before, or whose recorded prefix hash changed, is an edit in the middle, not an append. `walk apply` says "could not" and refuses. This is a fact about a file, not a reading of anyone's words.
3. **Fail loud, UNREAD is never a pass.** If the second store is missing, empty for this session, or unreadable, the walk says so and refuses, the same as when the transcript cannot be found.

## What it does not close, said plainly
- A forger who can write to the house store as well as the transcript. The house store sits under the user's home, so the same hand reaches both. This raises the cost from one forged line to two coordinated ones plus a prefix hash; it does not make forgery impossible. The remaining defence is that the walk's findings must still quote at least four exact words from the lens file, and the audit seat sees the diff.
- Appends at the end of the transcript that mimic a Read. The prefix hash does not catch these. The second witness does, since the hook never saw that tool-use id.

## Questions the walk must answer before building
1. Does Claude Code give the PostToolUse hook the tool-use id and the full result for Read? (Check the real hook input, not the docs. Prove the probe finds a Read that exists before reading a zero.)
2. Is a hook on every Read a new cost on the very path we are trying to speed up (seven doorbells)? Measure before and after, per the ratchet.
3. Is the record small enough to keep forever, or does it need pruning, and if so, is pruning itself a way to erase a witness?
4. Does the agent have a legitimate reason to ever write into the transcript folder that the tamper tell would then call forgery?

## Probe for question 1 (staged 2026-11-20, council-c1ee9c43042f, seven lenses walked)
`.claude/hooks/_probe_read_response_throwaway.sh`, registered only in the untracked `.claude/settings.local.json` (backup beside it), PostToolUse on Read, 5 second limit. It writes one line per invocation to `~/.divineos/_probe_read_response.jsonl` holding key names, string lengths and line counts, never file text, and a `parse_failed` line when it cannot read its input, so an empty file can only mean it never ran. The first two lines in that file are my dry run (a made-up input and `not json`), not real Reads. It starts only in the next window. To run it: Read a file under 2000 lines, one of exactly 2000, one of 2001 and past, and a read with offset and limit, then compare each line's `str_len` and `line_count` against the file. Delete the script and the settings entry when it has answered.

Two leaks the game-walk found and left open, owed as fixes: the build flow may not watch a hook script registered from outside the hooks folder, and nothing stops a draft from resting on a guess about the hook input. The second is closed by this probe.

## Tests first
A real transcript plus a real second record: accepted. The same transcript with one result edited: refused. A transcript with a forged Read the hook never saw: refused. Second store absent: refused with "could not". Transcript replaced with a smaller file: refused. Each case built from a real file, not a mock.

Author: Aria
