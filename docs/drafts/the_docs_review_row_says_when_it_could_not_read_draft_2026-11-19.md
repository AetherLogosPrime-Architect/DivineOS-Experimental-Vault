# The docs-review row says so when it could not read its source (draft, 2026-11-19)

**The idea.** My own part 4 from this morning, `_row_docs_review()` in `core/briefing_dashboard.py` (line 1056), returns `None` in two different situations: the docs review is current and the row should be quiet (line 1070), and the tracker could not be read at all (line 1068, the `except` branch). `scripts/check_failure_shares_empty.py --changed-since origin/main --new-only` flagged exactly this on my branch (`briefing_dashboard.py:1070`). If the tracker ever breaks, the row disappears and a house that was never reviewed looks fine. That breaks my own rule: unread is never a pass.

**Prior art, searched first.** The same file already has the shape twice: `_row_reply_audit_dark` (lines 369 to 376) returns a row `area="Reply audit (could not check)"` with a detail naming the exception type, and `_row_open_prs` (line 485) says "could not read the open PR list; that is not an empty pile". `reach open` on this topic found only CLI registry entries with no such logic. Nothing on main differs.

**The change.** In the `except` branch, return a `DashboardRow` with `area="Docs review (could not check)"`, `stale_count=1`, and a detail that names the exception type and says the quiet state and the unreadable state are different. Same fields as the reply-audit row, so the renderer needs nothing new. The healthy and stale paths do not change.

**A second place, named and not changed here.** `docs_review_tracker.review_status()` itself fails soft: `architecture_churn_since` returns an empty list on any git error, which reads as "no churn", so a broken git could make a long-reviewed house look current. That is a different file (the tracker) and a different piece of work; it goes on the list and not into this change.

**Tests first** (`tests/test_docs_review_row_says_when_it_could_not_read.py`), through the real row builder: with the tracker made to raise, the row is present and its area says it could not check (the control that proves the quiet case is still quiet: with a current review the builder still returns `None`, and the stale case still returns the stale row).

**What could be wrong.** A caller that treats any returned row as "stale review" and would count the could-not-check row as a stale review; the row carries `stale_count=1` the same way the reply-audit row does, so the briefing's existing counting treats it as something to look at, which is the intent.
