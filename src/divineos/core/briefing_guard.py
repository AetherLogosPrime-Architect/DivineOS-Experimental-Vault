"""The briefing command speaks when it cannot run, and when it cannot mint its id.

After a compaction the only way through the marker's door is the briefing printing its banner to the reader. Two
real failures printed nothing at all: a bad database (exit 1, zero bytes on stdout) and an id that could not mint
(the helper returned an empty string). Silence there looks like a hang. This module turns both into a named line.

What it never does: clear the marker, or print anything that matches the real banner pattern. Both are pinned by
tests that ask ``compaction_marker`` itself, not a copy of its regex.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import click

from divineos.core import compaction_marker as cm

_FALLBACK = "=== THE BRIEFING COULD NOT RUN (and the report of why could not be built) ==="


def break_banner(text: str) -> str:
    """Make any banner-shaped text inert by splitting the id away from its label, so a message that quotes one
    can never be read by the clear as the real thing."""
    return cm._BANNER.sub(
        lambda m: m.group(0).replace("BRIEFING-ID:", "BRIEFING-ID (quoted):"), str(text)
    )


def _marker_sentence(hud_dir: Path) -> str:
    state = cm.peek_marker(hud_dir).get("state")
    if state == "standing":
        return "A compaction marker stands on this seat and stays standing until a real briefing prints."
    if state in ("unreadable", "cannot_look"):
        return "The compaction marker on this seat could not be read, so I cannot say whether one stands."
    return ""


def _reason(exc: BaseException) -> str:
    return break_banner(f"{type(exc).__name__}: {exc}")


def render_failure_block(exc: BaseException, hud_dir: Path) -> str:
    hud_dir = Path(hud_dir)
    parts = [
        "=== THE BRIEFING COULD NOT RUN ===",
        _reason(exc),
        # only what is always true: the body may have failed AFTER the banner printed, so whether an id exists
        # is read from the screen above, and only the clear step ever decides what the marker does
        "This failure clears nothing.",
    ]
    sentence = _marker_sentence(hud_dir)
    if sentence:
        parts.append(sentence)
    parts.append(cm.unlock_sentence(hud_dir / cm.MARKER_NAME))
    return "\n".join(parts)


def no_id_line(exc: BaseException, hud_dir: Path) -> str:
    hud_dir = Path(hud_dir)
    parts = [f"=== NO BRIEFING ID WAS MINTED: {_reason(exc)} ==="]
    sentence = _marker_sentence(hud_dir)
    if sentence:
        parts.append(sentence)
    parts.append(cm.unlock_sentence(hud_dir / cm.MARKER_NAME))
    return "\n".join(parts)


_NO_ID_FALLBACK = "=== NO BRIEFING ID WAS MINTED (and the report of why could not be built) ==="


def no_id_line_safe(exc: BaseException) -> str:
    """The line the quiet path prints when the mint failed. The old handler returned an empty string and so could
    not fail; this one looks up the hud directory and formats, so ITS failure falls to a fixed plain line instead
    of breaking a briefing that used to brief."""
    try:
        from divineos.core._hud_io import _get_hud_dir

        return no_id_line(exc, Path(_get_hud_dir()))
    except Exception:  # noqa: BLE001 - the handler must never be the second failure
        return _NO_ID_FALLBACK


_PASS_THROUGH = (
    click.exceptions.Exit,
    click.Abort,
    click.ClickException,
    SystemExit,
    KeyboardInterrupt,
)


def guarded(
    run: Callable[[], Any], hud_dir: Path | None = None, out: Callable[[str], None] | None = None
) -> Any:
    """Run the briefing body. A click exit or interrupt passes untouched. Any other failure prints one block, then
    the ORIGINAL exception is raised again, so the exit code and traceback stay as they were."""
    try:
        return run()
    except _PASS_THROUGH:
        raise
    except Exception as exc:
        _speak_failure(exc, hud_dir, out)
        raise


def _speak_failure(exc: Exception, hud_dir: Path | None, out: Callable[[str], None] | None) -> None:
    say = out if out is not None else click.echo
    try:
        if hud_dir is None:
            from divineos.core._hud_io import _get_hud_dir

            hud_dir = Path(_get_hud_dir())
        text = render_failure_block(exc, hud_dir)
    except Exception:  # noqa: BLE001 - the report must never replace the real failure
        text = _FALLBACK
    try:
        say(text)
    except Exception:  # noqa: BLE001 - a closed stdout cannot raise a second error over the first
        try:
            say(_FALLBACK)
        except Exception:  # noqa: BLE001
            pass


__all__ = ["break_banner", "guarded", "no_id_line", "no_id_line_safe", "render_failure_block"]
