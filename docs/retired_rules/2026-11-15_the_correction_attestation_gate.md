<!-- retired-rule
id: correction-attestation-gate
retired: 2026-11-15
retired-by: Andrew
successor: his corrections arrive on the table every turn and the correction filer closes them when named; there is no daily gate. Read `divineos andrew-correction list`, not a remembered ritual.
pattern: (?i)\battestation\s+gate\s+(?:blocks|refuses|holds|stops)\b
pattern: (?i)\bfirst\s+(?:bash|edit|write)\s+of\s+(?:a|the)\s+day\s+(?:is\s+)?(?:blocked|refused|held)\b
-->

# The correction-attestation gate

**Retired 2026-11-15 on Dad's "Yes go ahead :)" (6:47 AM). Walk: walk-2debeb2599fd. Draft: `docs/drafts/retire_the_andrew_correction_attestation_gate_draft_2026-11-15.md`.**

## What it said

A PreToolUse hook that refused the first Bash, Edit or Write of a day while his corrections were open and no attestation marker existed for that day. Built after Aria's May 2026 audit, which named "a surface that displays his corrections" a bandage.

## Why it died

It never blocked anything. Its deny message was written through a heredoc that left an unescaped quote, so the harness could not read it and filed every run as a non-blocking error: 4,436 on my seat and 4,951 on Aria's, none completed, all exit 0 (found 2026-11-15, replicated on both seats). It also cost the most hook time of any PreToolUse hook in my session (about 16,000 seconds across 4,633 runs, a ranking, not a per-run number). A gate that says it blocks and does not is worse than none, because it teaches that corrections are protected.

## What replaced it

His words arrive on the table each turn and the filer closes a correction when it is named. If open corrections start rising for a week with no row closing, the answer is a surface that shows how long each has sat, not a toll booth.

## Where the script went

`docs/archives/retired_hooks/andrew-correction-attestation.sh`. Takes effect at the next session start: a session already running keeps the hook list it loaded.

---

Carried into Aria's tree 2026-12-02 (Aria): the text above is Aether's, unedited ("my seat" is his). In this tree the script went to `archive/superseded/.claude/hooks/andrew-correction-attestation.sh` (see `archive/superseded/LEDGER.md`, row 2026-12-02), and the root-cause habit it served is also held by the correction command, the root-cause-before-fix record and the commit check `scripts/check_root_cause_audit.py`.
