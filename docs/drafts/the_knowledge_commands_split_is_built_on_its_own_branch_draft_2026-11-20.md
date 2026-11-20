# The knowledge commands split is built on its own branch (draft, 2026-11-20, Aria)

The idea, short. `cli/knowledge_commands.py` holds twelve unrelated commands in one 2,000-line function. I split it into five small modules by job on a branch cut from main (`aria/split-knowledge-commands`, worktree `C:/w-split-knowledge`), not on this branch, so it can be merged without dragging my other commits along (Aether's suggestion; his answer was that this file is clear of him and `audit_commands.py` is held for #864).

The full draft, with the module list, the three test dependencies and the proof of done, is in that branch: `C:/w-split-knowledge/docs/drafts/the_knowledge_commands_file_is_split_by_job_draft_2026-11-20.md`. Walk: walk-4ed429160be0, closed, eight lenses. Nothing here is pushed.

This pointer exists because the build-flow doorman looks for a draft in the folder the session started in, and the work is in the branch's folder.
