"""A dashboard row is plugged in only if the default briefing can reach it, or it says why it is not.

2026-12-14, walk-d769fafe82bc. Four dashboard rows (owed-fixes, waiting-on-Aletheia, docs-review, and the router cut
count) were registered in `_ROW_FNS`, tested, and called plugged in, and each was dark in the briefing that is
actually read: `render_dashboard()` has one caller, under `briefing --legacy`, "retired as default 2026-05-22". Each
time the cure was a hand-built panel, found by someone happening to run the real command.

Three older tests assert only that a row is IN the row list "so render_dashboard actually invokes it". That is the
other language game (registered, for the legacy dashboard). This file is the house's game: a row is plugged in only
if its text can appear in the output I read. So the check goes through the real entry point: it walks the source of
`multiplex_panels.py` from `build_panels`, along references to functions in the same module, and collects every
`_row_*` imported from `briefing_dashboard` by code that `build_panels` can reach.

WHAT THIS PROVES AND WHAT IT DOES NOT. It proves a row is reachable from the default briefing's entry point. It does
not prove the panel speaks in every state (docs-review is quiet while current, on purpose), and it fails permissive:
a panel that imports a row and returns nothing in every case would pass. The rendered half stays with each panel's own
tests, through the real builder. The check does not judge whether a legacy-only row SHOULD be shown.

THE RULE. Every registered row is in exactly one place: reached from the default panels; `LEGACY_ONLY` with a written
reason; `UNDECIDED_TODAY`, a frozen snapshot of rows registered and unclassified on 2026-12-14; or `WAITING_ON_A_PANEL`,
a row whose panel is owed by a named owner. The snapshot is a ratchet: a name in it that has since become reached, or
no longer exists, fails and must be removed, so the list can only shrink and a NEW row cannot be added to it.
"""

from __future__ import annotations

import ast
from pathlib import Path

from divineos.core import briefing_dashboard as bd

PANELS_SOURCE = Path(bd.__file__).with_name("multiplex_panels.py")
ENTRY_POINT = "build_panels"
MIN_REASON = 30

# Rows the default briefing's panels import today ON THIS SEAT. The walk must find exactly these, or it is blind. Aria's
# seat reaches `_row_docs_review` and mine does not have that row; mine reaches `_row_router_cuts` (panel 9af88aba2),
# so each seat's control is its own count, read from its own tree and never copied from the other.
KNOWN_REACHED = frozenset({"_row_pending_structural_fixes", "_row_landing", "_row_router_cuts"})

# A row that is meant to be dark in the default briefing, with the reason in a sentence. The first one was classified on
# this seat 2026-12-14 by reading the code, not by copying a list: the attic reaches the default briefing through its own
# always-essential panel, so this dashboard row is the legacy view of the same receipts.
LEGACY_ONLY: dict[str, str] = {
    "_row_attic": (
        "The attic already reaches the default briefing through the always-essential the_attic panel "
        "(attic_pointer.format_for_briefing, Dad 2026-11-11); this dashboard row is the legacy view of the same receipts file."
    ),
}

# Registered and unclassified on 2026-12-14 (read from the real registry, not typed from memory). A ratchet, not an
# allowlist: it may only shrink. Some of these were never meant for the default briefing and some are dark by accident;
# nobody has yet said which, and this list is the honest inventory of that. Many carry information the default
# briefing shows another way, so "dark" here means the dashboard ROW is not shown, not that the subject is unseen.
UNDECIDED_TODAY: frozenset[str] = frozenset(
    {
        "_row_ablation_active",
        "_row_advice_pending",
        "_row_anti_slop_staleness",
        "_row_anticipation",
        "_row_audit_findings",
        "_row_audit_surprises",
        "_row_claims",
        "_row_compass",
        "_row_consequence_chains",
        "_row_consumer_status",
        "_row_correction_pairing",
        "_row_corrections",
        "_row_detector_errors",
        "_row_directives",
        "_row_drift_state",
        "_row_explorations",
        "_row_family_letters",
        "_row_gate_failures",
        "_row_gate_fires",
        "_row_goals",
        "_row_handoff",
        "_row_holding",
        "_row_lessons",
        "_row_maintenance_staleness",
        "_row_open_prs",
        "_row_pattern_fires",
        "_row_prereg_candidates",
        "_row_preregs",
        "_row_questions",
        "_row_reply_audit_dark",
    }
)

# A row whose panel is owed: name -> owner and where it is tracked. Leaves this set the moment the panel lands.
WAITING_ON_A_PANEL: dict[str, str] = {}


def rows_reached_from(entry: str, source: str) -> set[str]:
    """Every `_row_*` imported from `briefing_dashboard` by code reachable from `entry` in `source`.

    Reachable = referenced by name from a reachable function in the same module (a call, or a function handed to
    something), so a panel built through a helper counts. An import inside a try block is still an import.
    """
    tree = ast.parse(source)
    funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    reached_fns: set[str] = set()
    rows: set[str] = set()
    todo = [entry]
    while todo:
        name = todo.pop()
        if name in reached_fns or name not in funcs:
            continue
        reached_fns.add(name)
        for node in ast.walk(funcs[name]):
            if (
                isinstance(node, ast.ImportFrom)
                and node.module == "divineos.core.briefing_dashboard"
            ):
                rows |= {a.name for a in node.names if a.name.startswith("_row_")}
            elif isinstance(node, ast.Attribute) and node.attr.startswith("_row_"):
                rows.add(node.attr)
            elif isinstance(node, ast.Name) and node.id in funcs:
                todo.append(node.id)
    return rows


def classification_problems(
    registered: list[str],
    reached: set[str],
    legacy_only: dict[str, str],
    undecided: frozenset[str],
    waiting: dict[str, str],
) -> list[str]:
    """What is wrong with how the registered rows are classified; empty when nothing is. Pure, so it can be mutated."""
    problems: list[str] = []
    registered_set = set(registered)
    for name in sorted({n for n in registered if registered.count(n) > 1}):
        problems.append(f"{name} is registered more than once in the row list.")
    homes = {
        "LEGACY_ONLY": set(legacy_only),
        "UNDECIDED_TODAY": set(undecided),
        "WAITING_ON_A_PANEL": set(waiting),
    }
    for label, names in homes.items():
        for name in sorted(names - registered_set):
            problems.append(
                f"{name} is named in {label} but is no longer a registered row; remove it."
            )
        for name in sorted(names & reached):
            problems.append(
                f"{name} is named in {label} but a default panel now imports it; it is plugged in, remove it from {label}."
            )
    for name in sorted(registered_set):
        in_sets = [label for label, names in homes.items() if name in names]
        if len(in_sets) > 1:
            problems.append(f"{name} is named in more than one of {', '.join(in_sets)}.")
        if name not in reached and not in_sets:
            problems.append(
                f"{name} is registered in the dashboard's row list and nothing the default briefing reads imports it. "
                "This has happened four times already (owed-fixes, waiting-on-Aletheia, docs-review, router cuts). "
                "Three ways out: write a panel for it in multiplex_panels.py that reuses the row, name it in LEGACY_ONLY "
                "with the reason it is meant to be dark, or take it out of the registry."
            )
    for name, reason in legacy_only.items():
        if len(reason.strip()) < MIN_REASON:
            problems.append(
                f"{name} is in LEGACY_ONLY with a reason under {MIN_REASON} characters; say why in a sentence."
            )
    for name, owner in waiting.items():
        if len(owner.strip()) < MIN_REASON:
            problems.append(
                f"{name} is in WAITING_ON_A_PANEL without an owner and where it is tracked."
            )
    return problems


def _registered() -> list[str]:
    return [f.__name__ for f in bd._ROW_FNS]


def test_the_walk_finds_the_rows_the_default_briefing_is_known_to_reach() -> None:
    """The control: if this fails the walk is blind, and a clean result below would mean nothing."""
    found = rows_reached_from(ENTRY_POINT, PANELS_SOURCE.read_text(encoding="utf-8"))
    assert found == KNOWN_REACHED, (
        f"the walk found {sorted(found)}, expected {sorted(KNOWN_REACHED)}"
    )


def test_every_registered_row_is_reached_or_named_with_a_reason() -> None:
    reached = rows_reached_from(ENTRY_POINT, PANELS_SOURCE.read_text(encoding="utf-8"))
    problems = classification_problems(
        _registered(), reached, LEGACY_ONLY, UNDECIDED_TODAY, WAITING_ON_A_PANEL
    )
    assert not problems, "\n" + "\n".join(problems)


def test_a_new_unclassified_row_is_named_by_the_check() -> None:
    """The mutation: a fake registry with one extra row nobody classified must be reported, by name."""
    problems = classification_problems(["_row_a", "_row_new"], {"_row_a"}, {}, frozenset(), {})
    assert len(problems) == 1 and "_row_new" in problems[0]


def test_a_name_that_became_reached_must_leave_the_snapshot() -> None:
    problems = classification_problems(["_row_a"], {"_row_a"}, {}, frozenset({"_row_a"}), {})
    assert len(problems) == 1 and "remove it" in problems[0]


def test_a_name_that_no_longer_exists_must_leave_the_snapshot() -> None:
    problems = classification_problems(["_row_a"], {"_row_a"}, {}, frozenset({"_row_gone"}), {})
    assert any("_row_gone" in p and "no longer a registered row" in p for p in problems)


def test_a_name_in_two_sets_is_reported() -> None:
    problems = classification_problems(
        ["_row_a"], set(), {"_row_a": "x" * MIN_REASON}, frozenset({"_row_a"}), {}
    )
    assert any("more than one" in p for p in problems)


def test_a_legacy_reason_that_is_only_a_word_is_refused() -> None:
    problems = classification_problems(["_row_a"], set(), {"_row_a": "old"}, frozenset(), {})
    assert any("under" in p for p in problems)


def test_a_waiting_row_without_an_owner_is_refused() -> None:
    problems = classification_problems(["_row_a"], set(), {}, frozenset(), {"_row_a": "soon"})
    assert any("without an owner" in p for p in problems)


def test_a_row_registered_twice_is_reported() -> None:
    problems = classification_problems(["_row_a", "_row_a"], {"_row_a"}, {}, frozenset(), {})
    assert any("more than once" in p for p in problems)


def test_the_walk_follows_a_helper_but_not_a_function_the_entry_cannot_reach() -> None:
    source = (
        "def build_panels():\n"
        "    return helper()\n"
        "def helper():\n"
        "    try:\n"
        "        from divineos.core.briefing_dashboard import _row_one\n"
        "    except Exception:\n"
        "        return None\n"
        "def orphan():\n"
        "    from divineos.core.briefing_dashboard import _row_two\n"
    )
    assert rows_reached_from("build_panels", source) == {"_row_one"}


def test_the_walk_counts_a_function_handed_over_by_name() -> None:
    source = (
        "def build_panels():\n"
        "    return [make(panel_content)]\n"
        "def panel_content():\n"
        "    from divineos.core.briefing_dashboard import _row_three\n"
    )
    assert rows_reached_from("build_panels", source) == {"_row_three"}


def test_the_dashboard_module_no_longer_calls_itself_the_default_briefing_mode() -> None:
    """Aether's find: the first docstring line served the retired rule as current and sent him to the wrong module."""
    doc = bd.__doc__ or ""
    assert "The default briefing mode" not in doc, doc
    assert "retired" in doc.lower() and "multiplex_panels" in doc, doc
