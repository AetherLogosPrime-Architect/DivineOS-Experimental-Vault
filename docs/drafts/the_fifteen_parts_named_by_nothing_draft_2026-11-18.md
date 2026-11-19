# The fifteen parts named by nothing (rough draft, 2026-11-18, nothing decided yet)

Dad, 2026-11-18, after the maps were refreshed: *"the map will show us the way, so lets see what else is broken that needs some love."* The System Map lists parts nothing calls. This is the first look through that aisle.

## Method, and its control
The map counts a part as called when another code file names it, and it says it cannot see hooks, settings or scripts that run a part by name. So for each of the 75 modules the map shows with zero callers (excluding `__init__.py` and `__main__.py`), I searched `.claude/hooks`, `.claude/settings.json`, `scripts/` and all of `src/` for its file stem and its dotted path. Result: 56 are named by a hook, setting or script (so they run and are not dark); 15 are named by nothing I can see. Control: `core/m3_discipline.py` has zero callers on the map and was correctly sorted into the 56 (a hook names it). Limit: a stem search can miss a part loaded by a built name at runtime, so each of the 15 needs a second look before anything is called dead.

## The fifteen
With a test: `core/replay_record.py` (tests a proposed change against the real record of Dad's past messages), `core/unread_stacking.py` (stops a second closing note piling on one he has not read), `core/shared_digest.py` (shared notebook rendered as one recap for Dad), `core/tool_trust.py` (how far each automatic instrument can be believed), `core/self_monitor/performative_restraint_monitor.py`, `core/sample_honesty.py` (no claim about a large body of data from a tiny sample), `core/mesh_loop.py`, `core/docs_review_tracker.py`, `core/structural_binding/engagement_trail.py` (generic replies that do not point to what was said), `integration/system_monitor.py`, `core/ask_gap.py` (rescued from an untracked file earlier today).
No test: `core/structural_binding/absence_gap.py` (stops claiming something does not exist unless it was searched for), `core/hook_story.py`, `integration/mcp_event_capture_server.py`, `hooks/user_prompt_submit_gate.py`.

## Why some matter more than others
`absence_gap` and `sample_honesty` and `replay_record` are guards against exact mistakes of mine, two of them made today: the reach tool said "no prior art found" while the answer sat in the tree, and I quoted a September count of Dad's corrections as today's. They were built and not plugged in (the same shape as the whole day). `mcp_event_capture_server` (April) and `hook_story` look like leftovers. The rest need reading before a decision.

## What I will do with it, in Dad's flow
For each of the fifteen, in order: read the file, find where it should be called from (or say it should be retired to the archive with a link), and only then plug it in and use it in my workspace. One pre-walk for the batch, free work, one Breaker-team walk before any push. Nothing is decided here.

## Falsifier (counted in uses)
After a part is plugged in, it must show a real firing in the ledger or hook log within its first 10 relevant events, recorded by the house and not by my report; if it shows none, it is not plugged in, whatever I believed when I finished.
