"""A squash-merge message carries the review round only, never a tree-hash.

2026-10-08: #582 was merged with the pull request's own body pasted in as the
squash message. That body ended `External-Review: <round> tree-hash:<hex>`, the
hex being the tree of the pull request HEAD, which is right for the check that
runs on the pull request. The squashed commit on main has a different tree
(main plus the branch), so the post-merge audit found "no trailer tree-hash
matches the commit's actual tree" and went red on a commit that was fully
reviewed. A red badge on main is permanent short of rewriting history.

The tree of a squash commit does not exist until the merge happens, so no value
placed in the message beforehand can be right except by accident. The merges
that passed this week carried the round only.

The gate that guards the merge command had two parts of the same defect: it
accepted any External-Review line, and the ready-to-paste body it hands out
when it blocks was built with the checkout's HEAD tree-hash. Both are pinned
here against the real commit-message shapes.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from unittest.mock import patch

from divineos.core import pr_merge_gate

TREE = "3ce37aaa5ba0f3433f5c9b9934023f8390a1ca62"


def _merge(body: str, pr: int = 582) -> str:
    return f'gh pr merge {pr} --squash --subject "t" --body "{body}"'


class TestATreeHashInTheSquashMessageIsRefused:
    def test_refused_on_a_guardrail_pull_request(self):
        command = _merge(f"Reviewed.\n\nExternal-Review: round-abc123 tree-hash:{TREE}")
        with patch.object(
            pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(True, ["a.py"])
        ):
            reason = pr_merge_gate.block_reason(command)
        assert reason is not None
        assert "tree-hash" in reason

    def test_refused_even_when_the_pull_request_touches_no_listed_file(self):
        """Everything entering main is reviewed now; the form is wrong whether or
        not a protected-list thinks the file is special."""
        command = _merge(f"External-Review: round-abc123 tree-hash:{TREE}")
        with patch.object(
            pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(False, [])
        ):
            assert pr_merge_gate.block_reason(command) is not None

    def test_the_refusal_hands_back_the_body_without_the_tree_hash(self):
        command = _merge(f"External-Review: round-abc123 tree-hash:{TREE}")
        with patch.object(
            pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(True, ["a.py"])
        ):
            reason = pr_merge_gate.block_reason(command)
        assert "External-Review: round-abc123" in reason
        assert f"External-Review: round-abc123 tree-hash:{TREE}" not in reason
        assert "divineos ship" in reason

    def test_the_heredoc_form_is_refused_too(self):
        """The shape the gate itself suggests, with the trailer on its own line."""
        command = (
            "gh pr merge 582 --squash --body \"$(cat <<'EOF'\n"
            f'Reviewed.\n\nExternal-Review: round-abc123 tree-hash:{TREE}\nEOF\n)"'
        )
        with patch.object(
            pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(True, ["a.py"])
        ):
            assert pr_merge_gate.block_reason(command) is not None


class TestTheRoundOnlyFormStillPasses:
    """CONTROLS in the other direction. A gate that refuses every merge passes
    every test above, so these are what make those mean something."""

    def test_round_only_passes_on_a_guardrail_pull_request(self):
        command = _merge("Reviewed.\n\nExternal-Review: round-abc123")
        with patch.object(
            pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(True, ["a.py"])
        ):
            assert pr_merge_gate.block_reason(command) is None

    def test_prose_that_mentions_a_tree_hash_is_not_a_trailer(self):
        command = _merge(
            "The old form carried a tree-hash and that was wrong.\n\nExternal-Review: round-abc123"
        )
        with patch.object(
            pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(True, ["a.py"])
        ):
            assert pr_merge_gate.block_reason(command) is None

    def test_a_command_that_is_not_a_merge_is_untouched(self):
        assert pr_merge_gate.block_reason(f"echo External-Review: round-x tree-hash:{TREE}") is None


class TestTheBodyTheGateHandsOutIsRoundOnly:
    def test_the_emitted_trailer_has_no_tree_hash_even_when_git_can_resolve_one(self):
        @dataclass
        class _R:
            round_id: str = "round-abc123"
            focus: str = "test PR"
            created_at: float = 0.0

        @dataclass
        class _F:
            actor: str = "user"
            review_stance: object = None

        with (
            patch.object(
                pr_merge_gate, "audit_pr_for_guardrail_touches", return_value=(True, ["a.py"])
            ),
            patch(
                "divineos.core.watchmen.store.list_rounds",
                return_value=[_R(created_at=time.time() - 3600)],
            ),
            patch(
                "divineos.core.watchmen.store.list_findings",
                return_value=[_F(actor="user"), _F(actor="aletheia")],
            ),
            patch.object(pr_merge_gate, "_current_head_tree_hash", return_value="f" * 40),
        ):
            reason = pr_merge_gate.block_reason("gh pr merge 99 --squash")
        assert reason is not None
        assert "External-Review: round-abc123" in reason
        assert "tree-hash" not in reason
