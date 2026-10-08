# CLAUDE.md numbers are checked against the code (draft, 2026-10-07)

**The idea, not a plan.** CLAUDE.md is the file every session loads first, and it states four numbers the code owns. It said eight core slots (code: nine), six sleep phases (code: ten), fifteen foundational truths (the file: twenty-one), and the in-context list of truths stops at fifteen. Nothing noticed, because the doc-counts check only knew tests, commands, source files, packages, hooks and council members.

**Root cause.** A claim in prose has no owner. The check family grew by one count at a time, each added after a drift was found, so a number nobody had yet been burned by had no check. The fix is a check for these four, plus the rule the earlier checks lacked: a sentence the check cannot find is an error, not a pass, so rewording a line cannot quietly switch its own check off.

**What it checks.** Core slots against `len(CORE_SLOTS)`; sleep phases (two places: the quick reference and the systems list, digits or number words) against `len(_PHASES)`; the stated count of foundational truths and the numbered list under that heading against the headers in `docs/foundational_truths.md`.

**What it does not check, said plainly.** The condensed truths in CLAUDE.md are first-person rewrites, not copies of the kiln, so a word-for-word hash of them cannot work (Aria and I agreed one before I had set the two texts side by side; I told her). The follow-up is a pin on the kiln itself, awaiting her answer. The council range "5-8" lives in the manager's docstring, not CLAUDE.md, so it is a source fix.

**Controls.** Eight slots must fail and nine pass; a number word is read as a number; a missing sentence fails loudly; and the real CLAUDE.md must agree with the code, which is red until CLAUDE.md is corrected, and that order is the point: the check exists and fails on the file before the file is touched.
