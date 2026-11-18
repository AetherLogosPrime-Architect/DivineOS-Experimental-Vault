"""End-to-end wiring tests for response_scope_intercept.

Closes Aletheia Round 1 Finding 1's last dark instance. The primitive's
third instance (ResponseScopeIntercept) had a Python class + unit tests
but no shell wrapper, no settings.json entry, and no upstream emit.
This suite pins all three:

  1. static — hook script imports the real hook_main entry
  2. static — settings.json has the Stop-chain entry
  3. static — upstream (operating_loop_audit) emits the marker after
     detect_unverified_claim fires

Runtime end-to-end tests skip on Windows-with-broken-WSL-bash boxes,
same pattern as the compass-check + corrigibility-tool-gate wiring
suites.
"""

from __future__ import annotations

import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
HOOK_SCRIPT = REPO_ROOT / ".claude" / "hooks" / "stop-response-scope-intercept.sh"
HOOK_PY = REPO_ROOT / "src" / "divineos" / "hooks" / "response_scope_intercept_hook.py"
SETTINGS = REPO_ROOT / ".claude" / "settings.json"
UPSTREAM = REPO_ROOT / "src" / "divineos" / "core" / "operating_loop_audit.py"


class TestResponseScopeInterceptWiring:
    def test_shell_wrapper_exists(self):
        assert HOOK_SCRIPT.exists(), (
            f"{HOOK_SCRIPT.name} missing — Aletheia Finding 1's last dark instance is not wired."
        )

    def test_hook_py_defines_hook_main(self):
        text = HOOK_PY.read_text(encoding="utf-8")
        assert "def hook_main() -> int:" in text
        assert "run_response_scope_intercept" in text

    def test_shell_wrapper_invokes_the_right_module(self):
        text = HOOK_SCRIPT.read_text(encoding="utf-8")
        assert "divineos.hooks.response_scope_intercept_hook" in text, (
            f"{HOOK_SCRIPT.name} does not invoke the response_scope hook "
            f"Python module — wiring is broken."
        )

    def test_the_gate_is_wired_through_the_stop_router(self):
        # Moved 2026-11-17 (the fold): the standalone settings.json entry came out and the gate is one surface of
        # the Stop router, so the wiring Finding 1 asked for is pinned where it now lives. This is the same
        # guarantee (the gate cannot be dark) in its new place, and the settings entry must stay gone or the
        # gate would fire twice.
        from divineos.core import hook_router, hook_surfaces

        hook_router.clear("Stop")
        hook_surfaces.install()
        assert "response_scope_intercept" in hook_router.registered("Stop")
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
        commands = [
            hook.get("command", "")
            for block in settings.get("hooks", {}).get("Stop", [])
            for hook in block.get("hooks", [])
        ]
        assert not any("stop-response-scope-intercept.sh" in c for c in commands)


class TestUpstreamEmitWiring:
    """The unverified_claim_detector's findings must trigger a
    claim_scope_active StateMarker emit, or the downstream hook has
    nothing to read and the whole pair is silent — the exact
    'looks wired, isn't' pattern F1 was about."""

    def test_operating_loop_audit_emits_claim_scope_marker(self):
        text = UPSTREAM.read_text(encoding="utf-8")
        assert 'kind="claim_scope_active"' in text, (
            "operating_loop_audit.py does not emit claim_scope_active "
            "StateMarker after unverified_claim findings — the response_scope "
            "downstream hook will find nothing to read. Wiring is one-sided."
        )
        assert "emit_marker(" in text, (
            "operating_loop_audit.py does not call state_markers.emit_marker "
            "at all — the upstream half of the wiring is missing."
        )
        assert "format_unverified_claim_block" in text, (
            "operating_loop_audit.py doesn't format the directive text for "
            "the marker payload — downstream reader will have no context."
        )


class TestDownstreamHookReadsStateMarkers:
    """The hook Python must import from state_markers, not reimplement
    the substrate query itself. This is the reuse-the-primitive shape."""

    def test_hook_imports_state_markers(self):
        text = HOOK_PY.read_text(encoding="utf-8")
        assert "from divineos.core.state_markers import" in text
        assert "find_active_marker" in text
        assert "consume_marker" in text
