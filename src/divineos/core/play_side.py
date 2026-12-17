"""The play side and the work side: which checks go quiet while a game table is live.

Dad, 2026-12-02: a play side and a work side, kept apart, the way dreams and explorations already are, so the house
does not harass us while we play. Aria's read the same afternoon (her letter): honesty audits quiet at a table
(Dad: a poker table is where lying on purpose is allowed), while his-words, deletion, push and merge, outbound-send
and family-words checks stay on. walk-93b706b48e0c.

One fact decides it, and it already existed (`his_voice_is_at_a_table.a_game_table_is_live`); this module only asks it
once, remembers the answer for a moment so thirty surfaces do not each pay for it, and holds the SORT. The sort lives
here, in one place, and a test fails when a registered surface is on neither side, so a new surface cannot arrive
unsorted and no gate grants itself an exemption (truth #11). A surface I have not read yet stays a guard: when in
doubt the check stays on.

Fail toward work: a table that cannot be read is not a game, so every check runs as it did before.
"""

from __future__ import annotations

import time

#: How long one answer to "is a table live" is reused. The poker check is an HTTP call with a one second cap.
REMEMBER_SECONDS = 2.0

_cached: dict[str, tuple[float, bool]] = {}

#: Surfaces about the building process and reports on it: they go quiet at a live table.
WORK: dict[str, frozenset[str]] = {
    "UserPromptSubmit": frozenset({"operator_asks", "auto_goal", "pre_response_context"}),
    "PreToolUse": frozenset(
        {
            "full_suite_by_hand",
            "no_verify_cost",
            "compound_branch_change",
            "degraded_detectors",
            "wwnd_tool_prime",
            "trial_in_days",
            "pre_tool_context",
            "heredoc_escape",
            # READ 2026-12-17 (mine, built today): refuses a divineos command with a filter on the end. It is
            # about how I run the house's commands and judges no words, so it is quiet at a live table.
            "output_filter",
        }
    ),
    "PostToolUse": frozenset(
        {
            "hook_syntax",
            "refusal_stretch",
            # READ 2026-12-17: prints a note when a letter's Written time is not the machine's; never blocks and
            # judges no words. It is about my own process of writing, so it is quiet at a table.
            "letter_clock",
        }
    ),
    "Stop": frozenset(
        {
            "hedge_audit",
            "theater_audit",
            "time_estimate",
            "summary_room",
            "dads_room",
            "reflection_room",
            "landed_claim",
            "distancing_intercept",
            "response_scope_intercept",
            "waiting_claim",
            "translation_floor",
            "repeated_reply",
            "no_fix_claim",
            "close_reach",
            "compaction_reach",
            "own_words_link",
            # READ 2026-12-07: built by the same factory as hedge_audit and theater_audit (an audit that
            # writes its own record and can never hold a reply), so it sits with them.
            "continuity_frame_detector",
            # READ 2026-12-07: says once that a change-set was stashed in the last hour; never refuses.
            "parked_work",
        }
    ),
}

#: Surfaces that protect him, others, irreversible acts or the house; they stay on at a table. Written out (not
#: "everything else") so a test can see every surface has been looked at and sorted.
GUARD: dict[str, frozenset[str]] = {
    "UserPromptSubmit": frozenset(
        {
            "still_owed_to_him",
            "sibling_correction",
            "self_demotion_prime",
            "correction_marker",
            "context_heartbeat",
            "stop_runs_killed",
            # READ 2026-12-17 (mine, built 12-14, wrongly left unsorted and wrongly disowned this morning):
            # the arrival control prints a one-time word per lane only while a control is pending, and proves a
            # line on that lane reaches me. Silenced at a table, a quiet lane would read as a dead one, so it
            # stays on (Aria sorted both GUARD on her seat the same way, 1ac108ec0).
            "arrival_control_prompt",
        }
    ),
    "PreToolUse": frozenset(
        {
            "require_briefing",
            "must_read",
            "pre_tool_use_gate",
            "unread_letter",
            "deletion_discipline",
            "cd_drift",
            "slashed_ref_path",
            "his_words",
            "his_voice_ends_the_turn",
            "pr_merge_gate",
            "pr_merge_freshness",
            "pr_create_gate",
            # READ 2026-12-07: refuses a heavy job while memory is near full. It protects his computer,
            # game or no game.
            "memory_guard",
            # 2026-12-07: keeps one seat's Write from replacing the other seat's part of Dad's
            # night letter. That is another person's words, so it stays on at a table.
            "night_letter_guard",
        }
    ),
    # arrival_control_post is the PostToolUse lane of the same control, sorted for the same reason as
    # arrival_control_prompt above (READ 2026-12-17).
    "PostToolUse": frozenset({"letter_claims", "arrival_control_post"}),
    "Stop": frozenset(
        {
            "self_demotion_stop",
            "order_question",
            "dismissal_stamp",
            "family_words",
            "voiced_family",
            "addressed_to_him",
            "his_standing_verdict",
            "letter_doorbell_alive",
            # READ 2026-12-17: appends one queue line per ending and never refuses or speaks on Stop. It leans
            # guard on purpose: it is the record of how I close replies to him, so going quiet at a table would
            # leave a silent gap in what measures it (walk-15c81454a7df); staying on costs microseconds. The price
            # is a few false flags on table talk, read by me and Aria and never blocking.
            "closing_line_observer",
        }
    ),
}


def side_of(event: str, name: str) -> str | None:
    """'work', 'guard', or None when the surface has not been sorted (which a test refuses)."""
    if name in WORK.get(event, frozenset()):
        return "work"
    if name in GUARD.get(event, frozenset()):
        return "guard"
    return None


#: How long a noted action still says where I am. Past this, nothing lingers: not noted means not at the table.
LAST_ACTION_FRESH_SECONDS = 120.0

#: The live tables' folders. A command that works one of these is a table action. The dev copies
#: (poker-play-dev) are where the building happens, so they do not match.
_TABLE_FOLDERS = ("/poker-play/", "/magic-play/", "/chess-play/")

#: At a live table the briefing's recall window is this many times wider (the briefing check froze a chess game on
#: 2026-12-02: a chess move is about three tool calls, so 200 ran out in about sixty moves). Six is 1,200 tool uses,
#: about four hundred moves: wide enough that a game is never cut, finite so it is still a window.
TABLE_WINDOW_FACTOR = 6

#: Tools that change a file are always stepping away from the table into the work.
_BUILD_TOOLS = frozenset({"Edit", "Write", "NotebookEdit", "MultiEdit"})


def _marker_path():
    from divineos.core.paths import divineos_home

    return divineos_home() / "play_side_last.json"


def note_side(side: str, at: float | None = None) -> None:
    """Write down which side my latest action was on. The router writes it from the tool payload; I never do."""
    import json

    path = _marker_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"side": side, "t": time.time() if at is None else at}), encoding="utf-8"
        )
    except OSError:
        pass  # could not write: the next read finds nothing, which counts as work


def last_side() -> str | None:
    """The side of my latest noted action, or None when there is none, it is old, or it cannot be read."""
    import json

    try:
        row = json.loads(_marker_path().read_text(encoding="utf-8"))
        if time.time() - float(row["t"]) > LAST_ACTION_FRESH_SECONDS:
            return None
        side = row["side"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return side if side in ("play", "work") else None


def _works_the_live_table(command: str) -> bool:
    """True when a shell command works a live table's folder. A path is a fact about what is touched, and the only
    use of the two words below is to turn checks BACK ON (a command that also commits or runs tests is building), so
    a miss can only err toward the checks staying on."""
    text = command.replace("\\", "/").lower()
    if "git " in text or "pytest" in text:
        return False
    return any(folder in text for folder in _TABLE_FOLDERS)


def action_side(payload: dict) -> str | None:
    """'play' for a table action, 'work' for any step away into the building, None for a tool that says neither
    (reading and searching inherit where I already was)."""
    tool = str(payload.get("tool_name") or "")
    if not tool:
        return None
    if tool in _BUILD_TOOLS:
        return "work"
    if tool in ("Bash", "PowerShell"):
        command = (payload.get("tool_input") or {}).get("command") or ""
        return "play" if _works_the_live_table(str(command)) else "work"
    return None


def at_the_table(event: str, payload: dict) -> bool:
    """Am I at a live table right now? Dad, 2026-12-02 3:09 PM: the switch is where I am, so the checks are quiet at
    the table and back the moment I step away into the OS. Both must hold: a table is live AND my action is a table
    action. A tool action settles it (and a PreToolUse writes it down); anything without a tool follows the last
    noted action while it is fresh."""
    side = action_side(payload)
    if side is not None and event == "PreToolUse":
        note_side(side)
    if side is None:
        side = last_side()
    if side != "play":
        return False
    return game_is_live()


def table_window_holds(event: str, payload: dict) -> bool:
    """True when this call is a table action at a live game AND the briefing id is still fresh by the table's wider
    window. Anything it cannot tell is False, so the ordinary refusal stands. It never covers a work action, and it
    never covers a briefing that was not loaded at all (the caller checks that)."""
    if not at_the_table(event, payload):
        return False
    from divineos.core import briefing_id

    return briefing_id.is_fresh(
        briefing_id.current_tool_count(),
        expiry=briefing_id.DEFAULT_EXPIRY_TOOLS * TABLE_WINDOW_FACTOR,
    )


def game_is_live() -> bool:
    """Is a game table live right now? Remembered for REMEMBER_SECONDS; unreadable means no."""
    now = time.monotonic()
    hit = _cached.get("live")
    if hit is not None and now - hit[0] < REMEMBER_SECONDS:
        return hit[1]
    try:
        from divineos.core import his_voice_is_at_a_table

        live = bool(his_voice_is_at_a_table.a_game_table_is_live())
    except Exception:  # noqa: BLE001 - could-not-look is never a game: the work side stays on
        live = False
    _cached["live"] = (now, live)
    return live
