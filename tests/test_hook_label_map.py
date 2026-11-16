"""A hook's label in the harness record is its position in the settings list, not its file.

2026-11-15: both seats measured it. Of 30 distinct hook labels in a session, almost all read
`command hook 13` (the 13th hook of that event, counted flat across matcher blocks) and only
one names a .py file. Aria's lists differ from mine by one, so the map is made from each seat's
OWN settings as they stood when the session started. This pins the pure part: settings in,
position to file name out, and honest None where the label cannot be mapped.

Related and not the same: core/hook_firing_map.py wired_events() maps a script to its events
and knows only .sh files; this maps an event to its ordered list and knows .py hooks too.
"""

from divineos.core.hook_label_map import file_for_label, positions_for_event, why_unmapped

SETTINGS = {
    "hooks": {
        "Stop": [
            {
                "matcher": "",
                "hooks": [
                    {
                        "type": "command",
                        "command": 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/alpha.sh"',
                    },
                    {
                        "type": "command",
                        "command": 'python "$CLAUDE_PROJECT_DIR/.claude/hooks/beta_stop.py"',
                    },
                ],
            },
            {
                "matcher": "Bash",
                "hooks": [
                    {"type": "command", "command": "bash .claude/hooks/gamma.sh --flag"},
                ],
            },
        ],
        "PreToolUse": [
            {"hooks": [{"type": "command", "command": "bash .claude/hooks/pre_one.sh"}]},
        ],
    }
}


def test_positions_count_flat_across_matcher_blocks_in_order():
    assert positions_for_event(SETTINGS, "Stop") == ["alpha.sh", "beta_stop.py", "gamma.sh"]


def test_each_event_has_its_own_numbering():
    assert positions_for_event(SETTINGS, "PreToolUse") == ["pre_one.sh"]
    assert positions_for_event(SETTINGS, "PostToolUse") == []


def test_a_command_hook_label_maps_by_one_based_position():
    assert file_for_label(SETTINGS, "Stop", "command hook 1") == "alpha.sh"
    assert file_for_label(SETTINGS, "Stop", "command hook 2") == "beta_stop.py"
    assert file_for_label(SETTINGS, "Stop", "command hook 3") == "gamma.sh"


def test_a_label_outside_the_list_is_none_not_a_guess():
    assert file_for_label(SETTINGS, "Stop", "command hook 0") is None
    assert file_for_label(SETTINGS, "Stop", "command hook 4") is None
    assert file_for_label(SETTINGS, "PostToolUse", "command hook 1") is None


def test_a_label_that_is_not_a_position_is_none():
    assert file_for_label(SETTINGS, "Stop", "") is None
    assert file_for_label(SETTINGS, "Stop", "stall_on_promise_stop") is None
    assert file_for_label(SETTINGS, "Stop", "command hook x") is None


def test_the_same_label_maps_differently_in_a_seat_with_one_hook_more():
    other = {
        "hooks": {
            "Stop": [{"hooks": [{"type": "command", "command": "bash .claude/hooks/extra.sh"}]}]
        }
    }
    other["hooks"]["Stop"].extend(SETTINGS["hooks"]["Stop"])
    assert file_for_label(SETTINGS, "Stop", "command hook 1") == "alpha.sh"
    assert file_for_label(other, "Stop", "command hook 1") == "extra.sh"
    assert file_for_label(other, "Stop", "command hook 2") == "alpha.sh"


def test_none_has_three_different_reasons_and_each_is_named():
    """Nothing found and could not look must not collapse (walk finding, Hoare 2)."""
    assert (
        why_unmapped(SETTINGS, "Stop", "command hook 2") is None
    )  # it maps, so there is no reason
    assert why_unmapped(SETTINGS, "Stop", "stall_on_promise_stop") == "label is not a position"
    assert why_unmapped(SETTINGS, "Stop", "command hook x") == "label is not a position"
    assert (
        why_unmapped(SETTINGS, "Stop", "command hook 9") == "position is past the end of the list"
    )
    assert (
        why_unmapped(SETTINGS, "Stop", "command hook 0") == "position is past the end of the list"
    )
    assert (
        why_unmapped(SETTINGS, "PostToolUse", "command hook 1")
        == "settings list no hooks for this event"
    )
    assert why_unmapped({}, "Stop", "command hook 1") == "settings list no hooks for this event"


def test_a_settings_dict_with_no_hooks_gives_empty_not_an_error():
    assert positions_for_event({}, "Stop") == []
    assert file_for_label({}, "Stop", "command hook 1") is None
    assert positions_for_event({"hooks": {"Stop": None}}, "Stop") == []


def test_a_command_with_no_file_name_is_kept_visible_not_dropped():
    odd = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo hello"}]}]}}
    # position must survive so later labels do not shift; the entry reads as its raw command
    assert positions_for_event(odd, "Stop") == ["echo hello"]
    assert file_for_label(odd, "Stop", "command hook 1") == "echo hello"


def test_the_real_settings_of_this_house_map_every_stop_position_to_a_file():
    """Not a fixture: the live settings.json. Every position has an entry and most name a script."""
    import json
    from pathlib import Path

    s = Path(__file__).resolve().parents[1] / ".claude" / "settings.json"
    data = json.loads(s.read_text(encoding="utf-8"))
    names = positions_for_event(data, "Stop")
    assert len(names) >= 10
    scripts = [n for n in names if n.endswith((".sh", ".py"))]
    assert len(scripts) >= len(names) - 3, "almost every Stop hook should resolve to a script file"
    # each position resolves through the label, one-based
    for i, n in enumerate(names, 1):
        assert file_for_label(data, "Stop", f"command hook {i}") == n
