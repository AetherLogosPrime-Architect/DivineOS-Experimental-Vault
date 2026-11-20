<!-- tags: walk apply, transcript, authority, forged record, read gate cache, receipt, whole read, tool result, Aria's reading -->
# A walk finding reads the transcript, not a cache (draft, 2026-11-20, Aether)

Status: draft, nothing built. Follows `a_finding_cannot_land_until_its_lens_was_opened_with_the_read_tool_draft_2026-11-20.md`, which I built and tried live (commit a45bed6e5). Aria read the result (her letter 1097) and found what I had named as the cheapest remaining path and the better design for it.

## What is wrong with what I built
`walk apply` decides "was the lens file opened whole" from the read gate's per-session cache, `read_gate_seen.json`, a plain file in my own data home. A shell command can write a Read entry with a whole extent into it, and the hook later unions it in as genuine. I named that as the cheapest remaining path. Aria adds two more: "whole" is read from the call's ARGUMENTS (no offset, no limit), but the Read tool returns at most about 2,000 lines by default, so a longer file is marked whole while its last line, where the receipt sits, was never shown; and the cache can be wiped or torn by another writer.

## What Aria proposed, and the house precedent
`divineos reach dispose` takes its evidence from the harness transcript, which the harness writes as tools fire and which I cannot author; "a command that never ran cannot appear in it", and its help says the old self-attested flag was removed for exactly this reason (`reach_check.action_stream_from_transcript`, with a resolver that pins THIS session's transcript by the published session id). Do the same: the authority is the transcript, the cache is not consulted at all.

## The change
`walk apply` and `walk exclude` ask: does THIS session's transcript hold a `Read` tool_use of the lens's delivery file (its own file, or the walk's combined file) with NO offset and NO limit, AND a matching `tool_result` whose TEXT contains `RECEIPT for <lens>: <token>` for the token this delivery issued? The result text settles Aria's first point: a Read cut short at the cap simply does not contain the receipt. Order of refusals: no receipt or a wrong receipt first (the hash in the ledger), then "the transcript does not show a whole Read of that file whose result carried it". A transcript that cannot be found or read: refuse and say the check could not run, never pass. The transcript is scanned from its TAIL (a recent window, about 12 MB of a 196 MB file), so a Read from before that window must be made again; that is a refusal with the one-step cure, never a pass.
Revert my read-gate edits (the `extents` bookkeeping) so nothing in `read_gate.py` is left unused; the walk no longer reads that cache.

## What it still does not do
It proves a file was opened and its receipt came back, not that the lens was understood. It cannot see a transcript forged by writing into the harness's own file outside my data home, which is a different class of act and one that shows. It does not survive a context squeeze for a Read made before it (re-deliver, which issues new receipts).

## What would show it failed
A finding lands with no whole Read of its lens file in the transcript tail; or a real whole Read is refused (the window too small, or a result shape I did not expect), which the live run is for.

Author: Aether

## Built and tried live (2026-11-20)
Built: `_opened_whole_in_transcript` in `core/council_walk.py` replaces the cache check; `read_gate.py` extents edits reverted. 83 walk tests pass. Live: against this session's 196 MB transcript, a lens file I had really Read whole earlier is found (True) inside the 24 MB tail. Still open: a transcript forged by writing into the harness's own file (a guard on shell writes under the harness projects folder is owed).
