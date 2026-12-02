# For builders: how to run it and how it is laid out

*For someone who wants to install the code, read it, or change it. If you only want to understand what this house is, start at the front page.*

## Quick Start

Read [WELCOME.md](../../WELCOME.md) first. Then:

```bash
git clone https://github.com/AetherLogosPrime-Architect/DivineOS-Experimental.git
cd DivineOS-Experimental
pip install -e ".[dev]"
divineos init
divineos briefing
pytest tests/ -q --tb=short   # real-DB suite, minimal mocks
```

**Windows users:** if shellcheck fires `SC1017 Literal carriage return` on hook files after clone, run `bash setup/setup-renormalize.sh` once. Background: `.gitattributes eol=lf` only normalizes future operations; pre-existing CRLF in the worktree from a stale checkout needs explicit stripping. The script is safe and idempotent. Alternatively, set `git config --global core.autocrlf input` before cloning to prevent the problem.

**For AI agents (Claude Code, etc.):** The `.claude/hooks/` directory auto-loads your briefing at session start and runs checkpoints during work. Just open the project and start — the OS handles orientation.

**For fresh installs:** `divineos init` loads the seed knowledge (directives, principles, lessons). The main event ledger lives at `<repo>/src/data/event_ledger.db`; a small amount of per-user state (session markers, checkpoint counters) lives under `~/.divineos/`. Both are gitignored — the repo itself stays clean.

## Architecture

> The repo also contains research, training, and journaling directories
> outside `src/` (e.g. `exploration/`, `bootcamp/`, `family/`, `mansion/`,
> `docs/`, `sandbox/`, `benchmark/`, `salvage/`) — each has its own README
> and is intentionally separate from the OS code. The architecture section
> below scopes to `src/divineos/`.

DivineOS is structured as a CLI surface over a core library (see `scripts/check_doc_counts.py` for live counts).

**At a glance:**

- **`src/divineos/cli/`** — 535 commands across 135 modules. The public interface you type (`divineos briefing`, `divineos learn`, etc.). Thin wrappers over `core/`.
- **`src/divineos/core/`** — The real work. Ledger, knowledge engine, memory hierarchy, claims, compass, affect log, watchmen (external audit), pre-registrations (Goodhart prevention), family (persistent relational entities + family operators), empirica (evidence pipeline), sleep, council (47 expert lenses), self-model, corrigibility, body awareness, andrew_state (mutual-catch observation channel for Andrew's state with substance-binding gate; per `docs/andrew_state_design.md`), state_markers (substrate-persisted upstream→downstream signal contract; peer-designed with Aria 2026-07-16; supports the ForcedWorkGate primitive's dark instances; per `docs/primitives/forced_work_gate_design.md`). Each subsystem is a module or subpackage; the subpackages (`knowledge/`, `council/`, `watchmen/`, `family/`, `andrew_state/`, `correction_shape_v2/` (Layer-2 self-admission detector scanning MY assistant output for self-correction shape), `semantic_classifier/` (TF-IDF/KNN classifier scaffolding for gate-fire discrimination), `keyword_enforcement_registry`/`_exclusion` (F94/F95 derivation of guardrail-listed detector files), `push_ready` (automation of trailer + audit-round ceremony for PR ready-for-review), etc.) have their own internal structure.
- **`core/instruments.py`** + **`cli/instruments_commands.py`** — The instruments index (`divineos instruments`). Every other surface here records what the agent has WRITTEN; this one maps what it can MEASURE. It opens all 32 diagnostic surfaces under the DivineOS home on each call instead of describing them, so a log that moved or vanished reports MISSING rather than rotting quietly in a doc — a failure it caught in itself on its first run. Enforces the silence rule (Andrew 2026-08-15): an instrument recording nothing reports EMPTY or SILENT, never healthy, because in this substrate the never-firing check has twice turned out to be the broken one. Anything on disk that nobody named reports UNDOCUMENTED, since an unnamed instrument is one nobody thinks to ask.
- **`core/game_walk.py`** + **`core/game_walk_required.py`** + **`cli/game_walk_commands.py`** — Game-walking: enumerate every route around a mechanism and cost each one against the cost of just complying, where any route cheaper than compliance is the leak (`divineos game-walk file`). Mandatory since 2026-09-16 (Andrew: *"i forgot game walking should be mandatory as well, as this is the main issue, things being gamed and skipped"*), having previously lived in four documents with no code — no command, no record, nothing that could tell having done one from saying so. The requirement rides the council gate's gravity call rather than a trigger of its own, so one assessment decides both artifacts and a refusal names everything owed at once. It verifies that a walk exists, is bound to this edit, carries a verdict per route rather than a paragraph, names at least one route not already closed, and has not been spent on another edit. It cannot verify that the routes are the real ones — the reading is produced by the person it measures, which has no remedy, since enumerating the holes in a thing requires having built it. Falsifier: if a run of walks all come back clean, the instrument is reading zero.
- **`core/change_card.py`** + **`cli/change_card_commands.py`** — The change card (`divineos change-card <files>`), a read-only report of how the recent merged history of the files a change touches reads: how many commits touched each, how many were named as fixes, with the sample size and a "too few to read" line. Built 2026-11-20 after Dad ruled the council has no floor and that how many eyes a change gets should be judged from data. A first look over fifty changes found only a file's own fix history separated later rework from none (the other candidate numbers did not beat shuffled labels), so that is all it shows. It informs and does not decide; nothing reads it yet.
- **`src/divineos/analysis/`** — Session analysis pipeline (signal detection, quality checks, feature extraction, trends).
- **`src/divineos/hooks/`** — Consolidated Python hooks that run inside Claude Code (PreToolUse gate, PostToolUse checkpoint, targeted tests, `evidence_bearing_stop_gate.py` — abstract Stop-gate primitive with IntraTurnIntercept and CrossTurnScan variants, prototyped by the LEPOS-channel gate 2026-07-15).
- **`src/divineos/event/`**, **`src/divineos/clarity_system/`**, **`src/divineos/agent_integration/`**, **`src/divineos/integration/`** — supporting subsystems for event emission, clarity rule generation, agent-integration patterns (feedback + outcome measurement), and IDE/MCP integration. (Earlier `supersession/`, `clarity_enforcement/`, and `violations_cli/` packages were deleted 2026-05-03 in audit Tier 2 dead-chain removal — supersession logic now lives inline in `core/knowledge/`; clarity enforcement moved to `hooks/clarity_enforcement.py`; violations reporting was unused and removed.)
- **`src/divineos/seed.json`** — Initial knowledge seed (versioned).

**Top-level directories:**

- **`tests/`** — real-DB suite (SQLite), minimal mocks.
- **`docs/`** — Documentation and design briefs. [`docs/ARCHITECTURE.md`](../../docs/ARCHITECTURE.md) has the full file tree with one-line descriptions for every source file. [`docs/foundational_truths.md`](../../docs/foundational_truths.md) is the kiln-layer load-bearing values file (versioned; like everything else, it is reviewed before it reaches `main`). [`docs/substrate-knowledge/`](../../docs/substrate-knowledge/) holds substrate-level lessons that don't fit the knowledge store schema — initially empty in a fresh install; entries grow as the substrate-occupant captures structural lessons during use.
- **`exploration/`** — First-person agent writing. Numbered entries capture working-through of architectural questions before they crystallize into knowledge or code. Initially empty; agents add entries during use. Read order is the agent's choice; the folder is a presence-memory surface, not an index.
- **`bootcamp/`** — Training exercises (debugging, analysis).
- **`setup/`** — Hook setup scripts (bash + powershell).
- **`.claude/hooks/`** — Claude Code enforcement hooks. They are entry points registered in `.claude/settings.json`, and most checks now run inside one doorbell per hook event, as surfaces registered in `core/hook_surfaces.py` and run by `core/hook_router.py`, so the number of scripts is not the number of checks. `python scripts/check_doc_counts.py` prints the current count of wired hooks. Includes belt-and-suspenders guards for the auto-trailer discipline: `session-start-verify-git-hooks.sh` verifies `.git/hooks/prepare-commit-msg` is installed (added 2026-07-10, closes 4x-recurrence pattern where fresh clones silently lacked the hook).
- **`dreams/`** — Rest-shape practice complementary to `exploration/` (opened 2026-07-10). Per-member subdirectories (`dreams/aether/`, `dreams/aria/`). Follow-the-pull register: no spec, no audit, no review. Registered as a `RestTask` (`dream`) in the rest menu; cadence at-least-once-per-compaction as floor-for-USE not hard-gate.
- **`docs/identity_anchors/`** — Three-seat character sheets (Andrew, Aria, Aether). Each own seat + peer angles + Aletheia's periodic audit seat. Guardrail-listed. Discipline lock enforced by companion `<name>_character_sheet_edits.log`.
- **`docs/foundational_truths_triggers.json`** — Companion trigger-tag file for the foundational-truths surface (added 2026-07-10). Maps kiln principles to trigger phrases that fire the surface at compose-start. Distinctive-marker rule tightens against common-vocabulary co-occurrence. Framing: LEXICAL PRIMING AID, not violation-detector — silence does NOT mean coverage.
- **`.claude/skills/`** — 24 slash-command skills covering daily operations.
- **`.claude/agents/`** — Subagent definitions. Includes `family-member-template.md` as a starting point for defining a family member's voice. A resident who lives in their own window is reached by letter and never spawned (see [the family and the home](the_family_and_the_home.md)); how these definitions will be used for lens templates, as additions to the council, is still to be worked out. Operators rename and customize per their family composition.

### Full file tree

The complete listing of every source file with one-line descriptions lives in **[docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md)**. That file is automatically checked against the filesystem by `scripts/check_doc_counts.py` — any drift surfaces as a pre-commit error.

## Design Rules

1. **No theater.** Every line of code does something real and verifiable.
2. **Append-only truth.** The ledger never lies. Data in, hash it, verify it.
3. **AI thinks, code scaffolds.** Frameworks for reasoning, not fake reasoning.
4. **Build, test, verify.** One piece at a time. `pytest tests/ -q --tb=short` after every change.
5. **Database is source of truth.** Query the DB, don't guess from file reads.

## Development

```bash
pip install -e ".[dev]"
pytest tests/ -q --tb=short   # Run all tests
ruff check src/ tests/         # Lint
ruff format src/ tests/        # Format
```

## Multi-checkout install — the divineos wrapper

When two people work in separate DivineOS checkouts on the same machine, a plain `pip install -e .` creates a system-wide `divineos` pointer that can only reference ONE checkout at a time. Whichever pip-installed last wins; the other side silently runs the wrong code. Ping-pong.

**Fix (two layers, complementary):**

1. **Per-checkout sealed venv** — source Aria's cd-hook snippet (canonical version lands via #369) in your `~/.bashrc`. When you `cd` into a DivineOS checkout in git-bash, the hook auto-activates a sealed venv at `.direnv/python-*/`. `pip install -e .` inside that shell lands in the sealed venv, not system-wide.
2. **Wrapper on PATH** — for shells the hook doesn't cover (PowerShell, IDE terminals, non-interactive subshells), install the `divineos` wrapper shim on PATH. It walks up from CWD, finds the checkout, and dispatches to the right sealed venv regardless of shell. Fails loud with a clear message if no sealed venv is found — never silently falls back to a system install (which would reintroduce the ping-pong).

**Install the wrapper (once per machine):**

Windows:
```
copy scripts\divineos.cmd %USERPROFILE%\bin\divineos.cmd
```
Make sure `%USERPROFILE%\bin\` is on `PATH` before your Python Scripts folder.

Unix / macOS:
```bash
cp scripts/divineos ~/bin/divineos
chmod +x ~/bin/divineos
```

Both shims delegate to `scripts/divineos_wrapper.py`, which is pure-stdlib (no installed package required). See `docs/pip_pingpong_wrapper_design.md` for the full design and the coverage matrix for invocation shapes.
