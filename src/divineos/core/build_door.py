"""One door for the three build-flow voices (draft: docs/drafts/fold_three_build_voices_into_one_door_draft_2026-11-20.md).

Before: three PreToolUse hooks, each its own shell start and its own Python start, each refusing alone. Now: one process
asks all three questions, collects what is owed, and speaks once. Each voice is still a FACT about what happened, never
a judgment of words, and each keeps its own refusal text and its own failure rule:

  reach      did I ask what already exists before writing to a store or a research doc  (core/reach_check.py)
  verify     did a Grep or Glob happen before this build; a Read does not count         (core/verify_before_build_signal.py)
  work item  is there an open piece of work with its marks                              (core/work_item_doorman.py)

Rules the two walks (walk-ac107ce5697d, walk-e6d7ea81fee7) put on the fold:
- A voice that cannot run says so loudly on stderr and stands aside as it did before; one voice crashing never takes
  the others down with it (Schneier: common-mode failure) and never turns into a quiet pass.
- The verify voice's operator-bypass marker is spent LAST and only when verify is the one thing in the way: a refusal
  for another voice must never burn it (Hofstadter).
- The remedy list (the other gates' prescribed exits) exempts the VERIFY voice only, as before. It lives in shell
  (.claude/hooks/lib/remedy_allowlist.sh), is asked only when verify would refuse, and must never exempt the reach or
  work-item voices, which gated those very commands before the fold.
- One refusal. A single voice prints exactly its own text; two or more get a one-line header and each voice's text.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REACH_STORE_WRITES = ("divineos feel", "divineos learn", "divineos opinion", "divineos claim")
REACH_RESEARCH_DIR = "docs/ai_research/"

REACH_REFUSAL = (
    "REACH-CHECK -- I am about to write into a substrate store or a research\n"
    "doc without having asked what already exists on this topic.\n\n"
    '  divineos reach open "<topic>"\n\n'
    "I am not stopping myself because I might have forgotten something. I am\n"
    "stopping myself because I search outward before I search inward, and I\n"
    "did it four times in the session where I built this -- hunting a fix that\n"
    "was on my own branch, rebuilding reasoning already in my explorations,\n"
    "twice telling my father I did not have a thing while the tool holding it\n"
    "sat open in front of me.\n\n"
    "LOADOUT is 2320 indexed entries and unmerged commit subjects are covered\n"
    "too. Neither is reachable by memory, which is the whole reason I cannot\n"
    "be the one deciding this is unnecessary.\n\n"
    "One command and I am through."
)


def _say(voice: str, text: str) -> None:
    sys.stderr.write(f"[build-door:{voice}] {text}\n")


def reach_voice(tool_name: str, tool_input: dict) -> str | None:
    command = tool_input.get("command", "") or ""
    path = tool_input.get("file_path", "") or ""
    haystack = (command + " " + path).replace("\\\\", "/")
    # The remedy is exempt or this is a wall: `divineos reach ...` is itself a Bash call.
    if "divineos reach" in haystack:
        return None
    is_store_write = any(v in haystack for v in REACH_STORE_WRITES)
    is_research_write = REACH_RESEARCH_DIR in haystack and tool_name in ("Write", "Edit")
    if not (is_store_write or is_research_write):
        return None
    try:
        from divineos.core import reach_check
    except ImportError as exc:
        _say(
            "reach",
            f"NOT RUNNING: {exc}. I cannot see divineos.core.reach_check from here, so I am not asking "
            "you what already exists. I am absent, not satisfied.",
        )
        return None
    try:
        blocked, message = reach_check.gate_status()
    except Exception as exc:  # noqa: BLE001 - a voice that cannot run says so and stands aside
        _say("reach", f"check errored, not blocking: {exc}")
        return None
    if blocked:
        return str(message)
    # Not blocked is not the same as not asked: zero open checks is the answer both when none was opened and when
    # every item was disposed. A satisfied requirement counts as satisfied; an unasked one does not.
    try:
        satisfied, _why = reach_check.satisfied_recently()
    except Exception as exc:  # noqa: BLE001 - blocking is the safe direction here, as before
        _say("reach", f"satisfied-state check errored, blocking: {exc}")
        satisfied = False
    return None if satisfied else REACH_REFUSAL


def _verify_args(tool_input: dict) -> tuple[tuple[str, ...], str]:
    fp = tool_input.get("file_path") or tool_input.get("notebook_path")
    return ((str(fp),) if fp else ()), str(tool_input.get("command", "") or "")


def verify_voice(tool_name: str, tool_input: dict) -> str | None:
    try:
        from divineos.core.verify_before_build_signal import check_should_block
    except Exception as exc:  # noqa: BLE001
        _say("verify", f"NOT RUNNING: {type(exc).__name__}: {exc}")
        return None
    file_paths, bash_command = _verify_args(tool_input)
    try:
        return check_should_block(
            tool_name=tool_name, file_paths=file_paths, bash_command=bash_command
        )
    except Exception as exc:  # noqa: BLE001
        _say("verify", f"check raised, not blocking: {type(exc).__name__}: {exc}")
        return None


REMEDY_LIB = (
    Path(__file__).resolve().parents[3] / ".claude" / "hooks" / "lib" / "remedy_allowlist.sh"
)


def _is_remedy(raw: str) -> bool:
    """Is this call another gate's prescribed exit? Asks the shared shell list, as the verify hook always did.

    The payload goes in on stdin, never as an argument: a large Write would pass the Windows argument limit and
    silently read as not-a-remedy (walk-e6d7ea81fee7, Schneier)."""
    if not REMEDY_LIB.is_file():
        return False
    bash = _bash()
    if bash is None:
        _say("verify", "no usable bash to ask the remedy list; treating as not a remedy")
        return False
    script = (
        f'HOOK_NAME=verify-before-build-signal.sh; . "{REMEDY_LIB.as_posix()}"; '
        'RAW="$(cat)"; remedy_pass_through "$RAW"'
    )
    try:
        done = subprocess.run(
            [bash, "-c", script], input=raw, capture_output=True, text=True, timeout=20
        )
    except (OSError, subprocess.SubprocessError) as exc:
        _say(
            "verify",
            f"remedy list could not be asked ({type(exc).__name__}); treating as not a remedy",
        )
        return False
    if done.stderr:
        sys.stderr.write(done.stderr)
    # 0 is a remedy, 1 is not. Anything else (127: the list never loaded) is the check failing to run, and it must
    # not read as a plain "not a remedy" (found by running it: the Windows PATH picked the Linux-subsystem bash).
    if done.returncode not in (0, 1):
        _say(
            "verify", f"remedy list did not run (exit {done.returncode}); treating as not a remedy"
        )
    return done.returncode == 0


def _bash() -> str | None:
    """Git's bash, by explicit path on Windows: a bare `bash` there can resolve to the Linux-subsystem one, which does
    not understand C:/ paths."""
    if os.name == "nt":
        git = shutil.which("git")
        if git:
            cand = Path(git).resolve().parents[1] / "bin" / "bash.exe"
            if cand.is_file():
                return str(cand)
    return shutil.which("bash")


def _spend_verify_bypass(tool_name: str, tool_input: dict) -> bool:
    try:
        from divineos.core.verify_before_build_signal import check_and_consume_bypass

        file_paths, bash_command = _verify_args(tool_input)
        return bool(
            check_and_consume_bypass(
                tool_name=tool_name, file_paths=file_paths, bash_command=bash_command
            )
        )
    except Exception as exc:  # noqa: BLE001
        _say(
            "verify",
            f"bypass check raised ({type(exc).__name__}: {exc}); failing OPEN, so an authorized bypass was "
            "neither consumed nor confirmed. This is not the same as no bypass being present.",
        )
        return False


def work_item_voice(raw: str) -> str | None:
    try:
        from divineos.core import work_item_doorman
    except Exception as exc:  # noqa: BLE001
        _say("work-item", f"NOT RUNNING: {type(exc).__name__}: {exc}")
        return None
    try:
        decision = work_item_doorman.gate_from_stdin(raw)
    except Exception as exc:  # noqa: BLE001 - could not form an opinion, and that must not become a refusal
        _say("work-item", f"check raised, not blocking: {type(exc).__name__}: {exc}")
        return None
    return None if decision.allows else str(decision.message)


def owed(raw: str) -> list[tuple[str, str]]:
    """Everything owed for this tool call, as (voice, refusal text). Empty means the door is open."""
    try:
        payload = json.loads(raw or "{}")
    except (ValueError, TypeError):
        return []
    if not isinstance(payload, dict):
        return []
    tool_name = payload.get("tool_name", "") or ""
    tool_input = payload.get("tool_input", {}) or {}
    refusals: list[tuple[str, str]] = []
    # Each voice still runs when an earlier one refuses, so one refusal names everything owed instead of teaching me
    # to clear whatever is in front of me.
    reach = reach_voice(tool_name, tool_input)
    if reach:
        refusals.append(("reach", reach))
    verify = verify_voice(tool_name, tool_input)
    if verify and _is_remedy(raw):
        verify = None
    if verify:
        refusals.append(("verify", verify))
    item = work_item_voice(raw)
    if item:
        refusals.append(("work-item", item))
    # Spent last, and only when it is the single thing in the way.
    if (
        len(refusals) == 1
        and refusals[0][0] == "verify"
        and _spend_verify_bypass(tool_name, tool_input)
    ):
        return []
    return refusals


def render(refusals: list[tuple[str, str]]) -> str:
    if len(refusals) == 1:
        return refusals[0][1]
    header = f"BUILD DOOR -- {len(refusals)} things are owed before this goes through; each is its own question:"
    return header + "\n\n" + "\n\n----\n\n".join(text for _voice, text in refusals)


def main() -> int:
    refusals = owed(sys.stdin.read())
    if not refusals:
        return 0
    sys.stdout.write(render(refusals))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
