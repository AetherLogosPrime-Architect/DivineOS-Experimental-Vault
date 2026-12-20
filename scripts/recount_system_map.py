"""Recount the System Map's numbers from the real house, and say what could not be recounted.

Dad 2026-11-10: "a note saying its outdated is not the same as updating it". The map's counts were taken
October 28 by scripts nobody has. This keeps the helpers' plain descriptions and groupings (Dad reads those),
recounts every number from the code, the hooks, the commands, the open pull requests and the logs, puts
parts the old map never had in a room of their own, lists parts that are gone, and rewrites the findings and
the stated limits. It never says a part works: only a live run proves that, and the map keeps saying so.

    python scripts/recount_system_map.py            # recount and write ~/.divineos-shared/maps/system_map.json
    python scripts/recount_system_map.py --report   # print the report only, write nothing

Three words for firing, kept apart because they mean different things: a number (recorded), "its own log"
(the three python hooks that keep one), and None (no record: the shell-hook log cannot see python hooks, so
no row there is NOT the same as never).
"""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPS = Path.home() / ".divineos-shared" / "maps"
HOME = Path.home() / ".divineos"

COMMAND_FAMILY_TITLE = "Every command I can type"
COMMAND_SYSTEMS = {
    "auto": "Reached by something that fires or is loaded",
    "text": "Named only in messages and help text",
    "manual": "Named by nothing: works only if I remember",
}


@dataclass
class House:
    modules: list[str]
    src_texts: dict[str, str]
    test_texts: dict[str, str]
    runner_texts: dict[str, str]
    last_changed: dict[str, str]
    open_pr_touches: dict[str, list[int]]
    hook_files: list[str]
    hook_events: dict[str, list[str]]
    router_children: set[str]
    hook_start_counts: dict[str, int]
    own_logs: dict[str, int]
    commands: list[str]
    fires_texts: dict[str, str]
    message_texts: dict[str, str]
    notes: list[str] = field(default_factory=list)
    # Per hook file: outcome counts from the harness's own record of this seat's sessions (completed, errored, blocked,
    # cancelled, spoke), and one plain sentence on which sessions were read. Empty means "not read", never "never ran".
    hook_runs: dict[str, dict[str, int]] = field(default_factory=dict)
    hook_run_note: str = "hook runs were not read from the harness record in this call"
    evidence: dict[str, dict] = field(
        default_factory=dict
    )  # receipts per part name; empty is the honest default


# --------------------------------------------------------------------------- pure recount rules


def _mentions(text: str, name: str) -> bool:
    """Whether the text imports the module named like core/ledger.py, in either import form."""
    stem = Path(name).stem
    pkg = name[: -len(stem + ".py")].rstrip("/").replace("/", ".")
    full_pkg = "divineos." + pkg if pkg else "divineos"
    if f"{full_pkg}.{stem}" in text:
        return True
    for m in re.finditer(rf"from\s+{re.escape(full_pkg)}\s+import\s+(\([^)]*\)|[^\n]*)", text):
        if re.search(rf"\b{re.escape(stem)}\b", m.group(1)):
            return True
    # Relative imports inside a package: "from .base import X" and "from . import base". Found by the first
    # real recount, which called 89 modules uncalled because a package's siblings import each other this way.
    if re.search(rf"from\s+\.+(?:\w+\.)*{re.escape(stem)}\s+import\b", text):
        return True
    for m in re.finditer(r"from\s+\.+\s+import\s+(\([^)]*\)|[^\n]*)", text):
        if re.search(rf"\b{re.escape(stem)}\b", m.group(1)):
            return True
    return False


def _runs(text: str, name: str) -> bool:
    """Whether a hook or script runs the module by its file name (python path/to/stem.py), not by importing it."""
    return re.search(rf"\b{re.escape(Path(name).stem)}\.py\b", text) is not None


def recount_module(old: dict, house: House) -> dict:
    name = old["n"]
    m = dict(old)
    m["t"] = sum(1 for t in house.test_texts.values() if _mentions(t, name))
    m["c"] = sum(1 for k, t in house.src_texts.items() if k != name and _mentions(t, name))
    m["w"] = sum(1 for t in house.runner_texts.values() if _mentions(t, name) or _runs(t, name))
    m["d"] = house.last_changed.get(name, old.get("d", ""))
    m["fx"] = list(house.open_pr_touches.get("src/divineos/" + name, []))
    return m


def recount_hook(old: dict, house: House) -> dict:
    name = old["n"]
    m = dict(old)
    events = list(house.hook_events.get(name, []))
    m["mode"] = "auto" if events or name in house.router_children else "helper"
    m["e"] = events
    m.pop("f_from", None)
    m.pop("runs", None)
    # The harness's record is an audit channel a part cannot write; a part's own log is only its testimony, so the
    # record comes first. Any outcome shows the hook ran: a gate that blocks is recorded as blocked, never completed.
    runs = house.hook_runs.get(name)
    if runs:
        m["runs"] = dict(runs)
        m["f"], m["f_from"] = sum(runs.values()), "the harness's own record"
    elif name in house.own_logs:
        m["f"], m["f_from"] = house.own_logs[name], "its own log"
    elif name in house.hook_start_counts:
        m["f"] = house.hook_start_counts[name]
    else:
        m["f"] = None
    m["t"] = sum(1 for t in house.test_texts.values() if name in t)
    m["d"] = house.last_changed.get(".claude/hooks/" + name, old.get("d", ""))
    m["fx"] = list(house.open_pr_touches.get(".claude/hooks/" + name, []))
    return m


def _named_in(commands: list[str], texts: dict[str, str]) -> dict[str, list[str]]:
    """Which files name each command, crediting a match to the longest command it belongs to."""
    named: dict[str, list[str]] = {c: [] for c in commands}
    ordered = sorted(commands, key=len, reverse=True)
    for fname, text in texts.items():
        masked = text
        for c in ordered:
            pat = re.compile(re.escape(c) + r"(?![\w-])")
            if pat.search(masked):
                named[c].append(fname)
                masked = pat.sub(lambda m: " " * len(m.group(0)), masked)
    return named


def _label(files: list[str]) -> str:
    base = sorted({Path(f).name for f in files})
    return ", ".join(base[:3]) + (f" and {len(base) - 3} more" if len(base) > 3 else "")


def command_parts(house: House) -> list[dict]:
    fires = _named_in(house.commands, house.fires_texts)
    msgs = _named_in(house.commands, house.message_texts)
    out = []
    for c in house.commands:
        if fires[c]:
            mode, p = "auto", "Named in " + _label(fires[c])
        elif msgs[c]:
            mode, p = "text", "Named only in messages and help text: " + _label(msgs[c])
        else:
            mode, p = "manual", "Named by nothing: works only if I remember"
        out.append(
            {
                "n": c,
                "p": p,
                "k": "command",
                "fx": [],
                "d": "",
                "t": 0,
                "mode": mode,
                "described": False,
            }
        )
    return out


def _flat(fams: list[dict]) -> list[dict]:
    return [m for f in fams for sy in f["systems"] for m in sy["members"]]


RECEIPTS = ("tested_red_first", "ran_live_aether", "ran_live_aria", "on_main_same_blob")
HOOK_IS_A_WIRE = "a hook is a wire; only the structure behind it can be certified"


def certify(part: dict, evidence: dict) -> dict:
    """Whether a part is certified, and if not which receipts are missing. Never typed: worked out from receipts.

    Dad 2026-12-19: only structure can earn a mark, and every part needs one. Reachable (named by a test, a
    caller, a hook) is a different fact from ran, so nothing here reads the counts above. A part is certified
    only when it is described and all four receipts are on record: the test seen failing first, a live run in
    each house, and the blob on main. A live run from before the file last changed no longer counts, and one
    house's run never stands for the other. No evidence at all is the normal state, and it reads as not certified.
    """
    if part["k"] == "hook":
        return {"certified": False, "missing": [HOOK_IS_A_WIRE]}
    missing = [] if part.get("described") is True else ["described"]
    changed = part.get("d") or ""
    for name in RECEIPTS:
        receipt = evidence.get(name)
        if not receipt:
            missing.append(name)
        elif (
            name.startswith("ran_live") and changed and str((receipt or {}).get("on", "")) < changed
        ):
            missing.append(name)
    return {"certified": not missing, "missing": missing}


def _pl(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _findings(fams: list[dict], report: dict, today: str) -> list[dict]:
    parts = _flat(fams)
    manual = sum(1 for m in parts if m["k"] == "command" and m["mode"] == "manual")
    cmds = sum(1 for m in parts if m["k"] == "command")
    auto_h = [m for m in parts if m["k"] == "hook" and m["mode"] == "auto"]
    unrecorded = sum(1 for m in auto_h if m.get("f") is None)
    recorded = len(auto_h) - unrecorded
    uncalled = sum(
        1 for m in parts if m["k"] == "module" and (m.get("c") or 0) + (m.get("w") or 0) == 0
    )
    waiting = sum(1 for m in parts if m.get("fx"))
    nothing_test = sum(1 for m in parts if m["k"] != "command" and m.get("t", 0) == 0)
    return [
        {
            "title": f"Manual: {manual} commands work only if I remember them",
            "tone": "red",
            "text": f"Of {cmds} commands, {manual} are named by no hook, skill, setting, message or help text. Each should be automated or linked to memory.",
        },
        {
            "title": f"Automatic: {len(auto_h)} hooks fire by themselves",
            "tone": "blue",
            "text": f"{recorded} have a firing count; {unrecorded} have no record because the firing log cannot see python hooks or hooks a router runs. No record is not the same as never.",
        },
        {
            "title": "Does it work? Still unknown",
            "tone": "",
            "text": f"No part has a recorded live success. {nothing_test} parts are named by no test at all.",
        },
        {
            "title": f"Parts nothing calls: {uncalled}",
            "tone": "red",
            "text": "Program files with no caller found. A list to check, not a list of dead code.",
        },
        {
            "title": f"Parts with a fix waiting: {waiting}",
            "tone": "blue",
            "text": "Parts touched by a change still waiting to go in.",
        },
        {
            "title": f"Since the last count: {len(report['added'])} added, {len(report['gone'])} gone",
            "tone": "",
            "text": f"Recounted {today}. New parts carry titles only until someone describes them; gone parts are listed in the recount report.",
        },
    ]


LIMITS = (
    "Recounted {today} by scripts/recount_system_map.py from the real code, hooks, commands, open pull requests and "
    "logs. Plain descriptions of existing parts are the helpers' (written from each part's own comments); new parts "
    "carry titles only. What this recount cannot see: whether any part WORKS (only a live run proves that, and none "
    "is recorded), live use of any module or command, callers built by name at runtime, tests that cover a part "
    "without naming it, and firing of python hooks (the log sees only shell hooks, so those read as no record unless "
    "they keep their own log). A command counts as reached if a hook, skill, setting, script or the always-loaded "
    "instruction file names it. Firing counts reach back only as far as the logs do ({window})."
)


def only_in_this_checkout(here: list[str], on_main: list[str]) -> list[str]:
    """What exists in one seat's checkout and not on main: its own line, so a seat's extra parts never read as main's."""
    return sorted(set(here) - set(on_main))


def export_tree(repo: Path, ref: str, dest: Path) -> str:
    """Write the files of `ref` (a commit, not a checkout) into `dest`; return the commit that was counted.

    Two seats must count the SAME commit or their numbers can never be compared (836 on main's tree against 901
    on one seat's checkout, 2026-12-19). An unreadable ref stops the recount: an empty export would print a map
    of nothing and look like a result.
    """
    sha = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--verify", f"{ref}^{{commit}}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if sha.returncode != 0:
        raise RuntimeError(f"cannot read {ref} in {repo}: {sha.stderr.strip()}")
    packed = subprocess.run(
        ["git", "-C", str(repo), "archive", "--format=tar", ref], capture_output=True
    )
    if packed.returncode != 0:
        raise RuntimeError(
            f"cannot export {ref} from {repo}: {packed.stderr.decode('utf-8', 'replace').strip()}"
        )
    import io
    import tarfile

    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(packed.stdout)) as tar:
        for member in tar.getmembers():
            if member.issym() or member.islnk():
                continue  # a link is not a part, and Windows cannot always make one
            tar.extract(member, dest, filter="data")
    return sha.stdout.strip()


def recount(old: dict, house: House, today: str, counted: dict | None = None) -> tuple[dict, dict]:
    old_modules = {m["n"] for m in _flat(old["families"]) if m["k"] == "module"}
    old_hooks = {m["n"] for m in _flat(old["families"]) if m["k"] == "hook"}
    live_modules, live_hooks = set(house.modules), set(house.hook_files)
    gone: list[str] = []
    fams: list[dict] = []
    for f in old["families"]:
        systems = []
        for sy in f["systems"]:
            members = []
            for m in sy["members"]:
                if m["k"] == "command":
                    continue  # the command family is rebuilt from the real command tree below
                if m["k"] == "module":
                    (
                        members.append(recount_module(m, house))
                        if m["n"] in live_modules
                        else gone.append(m["n"])
                    )
                elif m["k"] == "hook":
                    (
                        members.append(recount_hook(m, house))
                        if m["n"] in live_hooks
                        else gone.append(m["n"])
                    )
                else:
                    members.append(dict(m))
            if members:
                systems.append({**sy, "members": members})
        if systems:
            fams.append({**f, "systems": systems})
    # The command family: rebuilt, in the same three rooms, from the real command tree.
    cmd_family = next((f for f in old["families"] if f["title"] == COMMAND_FAMILY_TITLE), None)
    if cmd_family or house.commands:
        parts = command_parts(house)
        base = cmd_family or {
            "key": "commands",
            "title": COMMAND_FAMILY_TITLE,
            "blurb": "Every divineos command, sorted by how it reaches me.",
        }
        systems = [
            {
                "name": COMMAND_SYSTEMS[mode],
                "what": "",
                "why": "",
                "members": [p for p in parts if p["mode"] == mode],
            }
            for mode in ("auto", "text", "manual")
        ]
        fams.append({**base, "systems": [s for s in systems if s["members"]]})
    added_modules = sorted(live_modules - old_modules)
    added_hooks = sorted(live_hooks - old_hooks)
    if added_modules or added_hooks:
        newm = [
            recount_module(
                {
                    "n": n,
                    "p": "Not yet described: found at the recount of " + today + ".",
                    "k": "module",
                    "fx": [],
                    "d": "",
                    "t": 0,
                    "c": 0,
                    "w": 0,
                    "mode": "part",
                    "described": False,
                },
                house,
            )
            for n in added_modules
        ] + [
            recount_hook(
                {
                    "n": n,
                    "p": "Not yet described: found at the recount of " + today + ".",
                    "k": "hook",
                    "fx": [],
                    "d": "",
                    "t": 0,
                    "mode": "helper",
                    "e": [],
                    "f": None,
                    "described": False,
                },
                house,
            )
            for n in added_hooks
        ]
        fams.insert(
            -1 if fams and fams[-1]["title"] == COMMAND_FAMILY_TITLE else len(fams),
            {
                "key": "added",
                "title": "Added since the last count",
                "blurb": "Parts the last map never had. Titles only until someone describes them.",
                "systems": [
                    {
                        "name": "New code and hooks",
                        "what": "Found by the recount, not yet described in plain words.",
                        "why": "They are in the house and nothing has said what they are for.",
                        "members": newm,
                    }
                ],
            },
        )
    parts_all = _flat(fams)
    for m in parts_all:
        m.setdefault(
            "described", True
        )  # parts carried from the described base were described by the helpers
        m["cert"] = certify(m, house.evidence.get(m["n"], {}))
    unrecorded = sorted(
        m["n"] for m in parts_all if m["k"] == "hook" and m["mode"] == "auto" and m.get("f") is None
    )
    report = {
        "added": added_modules + added_hooks,
        "gone": sorted(gone),
        "not_recounted": [
            "whether any part works (no live success is recorded for any part)",
            f"firing of {len(unrecorded)} automatic hooks (python hooks and hooks a router runs leave no row in the log): "
            + ", ".join(unrecorded[:12])
            + (" ..." if len(unrecorded) > 12 else ""),
            "descriptions of existing parts (kept from the last map as written)",
        ],
        "counts": {
            k: sum(1 for m in parts_all if m["k"] == k) for k in ("module", "hook", "command")
        },
        "hook_runs": house.hook_run_note,
    }
    window = house.notes[0] if house.notes else "an unknown start"
    new = {
        **old,
        "as_of": today,
        "window": window.replace("since ", ""),
        "hook_runs_note": house.hook_run_note,
        "limits": LIMITS.format(today=today, window=window),
        "families": fams,
        "findings": _findings(fams, report, today),
        "states": {
            "parts": len(parts_all),
            "certified": sum(1 for m in parts_all if m["cert"]["certified"]),
            "hooks_are_wires": sum(1 for m in parts_all if m["k"] == "hook"),
            # How many structures are missing each receipt: a flat zero reads as work not yet done, not as failure.
            "missing": {
                name: sum(1 for m in parts_all if m["k"] != "hook" and name in m["cert"]["missing"])
                for name in ("described", *RECEIPTS)
            },
        },
    }
    if counted is not None:
        new["counted"] = counted
    return new, report


# --------------------------------------------------------------------------- reading the real house


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _git_dates(repo: Path = ROOT, ref: str = "HEAD") -> dict[str, str]:
    out = subprocess.run(
        ["git", "-C", str(repo), "log", ref, "--name-only", "--format=@@%cs"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    ).stdout
    dates: dict[str, str] = {}
    cur = ""
    for line in out.splitlines():
        if line.startswith("@@"):
            cur = line[2:]
        elif line.strip() and line not in dates:
            dates[line.strip()] = cur
    return dates


def _open_pr_files(repo: Path = ROOT) -> dict[str, list[int]]:
    r = subprocess.run(
        ["gh", "pr", "list", "--state", "open", "--limit", "300", "--json", "number,files"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(repo),
    )
    touches: dict[str, list[int]] = {}
    if r.returncode != 0:
        return touches
    for pr in json.loads(r.stdout):
        for f in pr.get("files", []):
            touches.setdefault(f["path"], []).append(pr["number"])
    return touches


def _walk_commands(root: Path = ROOT) -> list[str]:
    import click

    sys.path.insert(0, str(root / "src"))
    from divineos.cli import cli

    names: list[str] = []

    def walk(g: click.Group, prefix: str) -> None:
        for name, c in g.commands.items():
            full = f"{prefix} {name}"
            if isinstance(c, click.Group):
                walk(c, full)
            else:
                names.append(full)

    walk(cli, "divineos")
    return sorted(names)


def project_dir_for(checkout: Path, projects: Path | None = None) -> Path:
    """The folder the harness keeps one checkout's session transcripts in: its path with every non-alphanumeric a dash.

    Aria's and Aletheia's sessions live in neighbouring folders of the same parent, so this must name exactly one.
    """
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(checkout))
    return (projects or Path.home() / ".claude" / "projects") / slug


def settings_changed_at(checkout: Path) -> float | None:
    """When this checkout's hook settings last changed: its commit time when clean, the file's time when edited.

    None when it cannot be told, and the caller then credits nothing: a guess here would map position labels onto
    the wrong hook files and look fine.
    """
    rel = ".claude/settings.json"
    status = subprocess.run(
        ["git", "-C", str(checkout), "status", "--porcelain", "--", rel],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if status.returncode != 0:
        return None
    if status.stdout.strip():
        try:
            return (checkout / rel).stat().st_mtime
        except OSError:
            return None
    log = subprocess.run(
        ["git", "-C", str(checkout), "log", "-1", "--format=%ct", "--", rel],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    text = log.stdout.strip()
    return float(text) if log.returncode == 0 and text else None


def _lines_since(path: Path, since: float):
    """The transcript's hook-record lines dated at or after `since`, judged by each record's own timestamp.

    A resumed session's file begins with the first run's records (this seat's current transcript opens in November), so
    the file's first record says nothing about which settings its later records ran under; only the record's own stamp
    does. The substring test only skips lines that cannot be hook records, which the counter would ignore anyway; the
    decision to keep a line is the parsed timestamp.
    """
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if '"hook_' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            stamp = rec.get("timestamp") if isinstance(rec, dict) else None
            if not isinstance(stamp, str):
                continue
            try:
                when = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
            except ValueError:
                continue
            if when >= since:
                yield line


def harness_hook_runs(
    project_dir: Path, settings: dict, since: float | None
) -> tuple[dict[str, dict[str, int]], str]:
    """Per hook file, the outcomes the harness recorded in this seat's sessions at or after `since`, and a plain note.

    Only records dated after the settings last changed are read, because the harness labels most hooks by position
    and a position means the wrong file once the list has changed. Every record read is credited to one hook file or
    counted in the note as tied to none, so credited plus unmapped equals the records read. Any outcome (completed,
    errored, blocked, spoke, cancelled) means the hook ran: a gate that refuses is doing its job. The count is a
    snapshot of an append-only record, and "nothing qualified" is said in words, never returned as zero runs.
    KNOWN LIMIT: a session process that was already running when the settings changed may keep its older positions for
    records dated after the change; nothing here can see that, so the unmapped count is the only hint.
    """
    sys.path.insert(0, str(ROOT / "src"))
    from divineos.core.hook_label_map import file_for_label, why_unmapped
    from divineos.core.hook_record_counts import count_hook_records

    if since is None:
        return (
            {},
            "could not tell when this checkout's hook settings last changed, so no hook run was credited from the harness record",
        )
    if not project_dir.is_dir():
        return (
            {},
            f"no session transcripts at {project_dir}, so no hook run was credited from the harness record",
        )
    when = datetime.datetime.fromtimestamp(since).strftime("%Y-%m-%d %H:%M")
    transcripts = sorted(project_dir.glob("*.jsonl"))
    runs: dict[str, dict[str, int]] = {}
    used = nameless = mismatched = 0
    for path in transcripts:
        if path.stat().st_mtime < since:
            continue  # a file last written before the change holds no record dated after it
        counted = count_hook_records(_lines_since(path, since))
        if not counted.hook_records:
            continue
        used += 1
        for (event, label), outcomes in counted.by_label.items():
            fname = file_for_label(settings, event, label)
            if fname is None:
                # Blocks and spoken context arrive with no hook name at all (measured: a third of one seat's
                # records), so a hook that only blocks or speaks cannot be credited from this record, and that
                # is a different thing from a position the settings do not have.
                if why_unmapped(settings, event, label) == "label is not a position":
                    nameless += sum(outcomes.values())
                else:
                    mismatched += sum(outcomes.values())
                continue
            bucket = runs.setdefault(fname, {})
            for outcome, n in outcomes.items():
                bucket[outcome] = bucket.get(outcome, 0) + n
    if used == 0:
        return {}, (
            f"no session record of this seat is dated after its hook settings last changed ({when}); hook firing "
            "comes from the older sources, which is not the same as no runs"
        )
    return runs, (
        f"hook runs counted from {used} of {len(transcripts)} of this seat's session files, using only records dated "
        f"after its hook settings last changed ({when}); {nameless} record{'s' if nameless != 1 else ''} carry no hook "
        "name (blocks and spoken context, so a hook that only blocks or speaks cannot be credited from this record), "
        f"and {mismatched} name{'s' if mismatched == 1 else ''} no hook file"
    )


def collect_house(
    root: Path = ROOT,
    git_repo: Path = ROOT,
    ref: str = "HEAD",
    harness_project: Path | None = None,
) -> House:
    """Read the house from `root`'s files. With an exported tree, `git_repo` and `ref` still say where dates come from.

    `harness_project` is the folder of this seat's session transcripts; left out, the harness record is not read
    and the house says so. The hook settings used for labels are the seat's own checkout (ROOT), never the exported tree.
    """
    src = root / "src" / "divineos"
    py = sorted(p for p in src.rglob("*.py") if "__pycache__" not in p.parts)
    modules = [p.relative_to(src).as_posix() for p in py]
    src_texts = {p.relative_to(src).as_posix(): _read(p) for p in py}
    tests = {p.name: _read(p) for p in (root / "tests").rglob("*.py")}
    hooks_dir = root / ".claude" / "hooks"
    hook_paths = sorted(
        p for p in hooks_dir.iterdir() if p.is_file() and p.suffix in (".sh", ".py")
    )
    settings_text = _read(root / ".claude" / "settings.json")
    runner = {f".claude/hooks/{p.name}": _read(p) for p in hook_paths}
    runner.update(
        {
            f"scripts/{p.name}": _read(p)
            for p in (root / "scripts").glob("*")
            if p.suffix in (".py", ".sh")
        }
    )
    runner[".claude/settings.json"] = settings_text
    skills = {
        str(p.relative_to(root)): _read(p) for p in (root / ".claude" / "skills").rglob("*.md")
    }
    fires = dict(runner) | skills | {"CLAUDE.md": _read(root / "CLAUDE.md")}
    events: dict[str, list[str]] = {}
    try:
        for event, groups in json.loads(settings_text)["hooks"].items():
            for g in groups:
                for h in g["hooks"]:
                    for name in re.findall(r"/hooks/([\w.\-]+\.(?:sh|py))", h.get("command", "")):
                        events.setdefault(name, [])
                        if event not in events[name]:
                            events[name].append(event)
    except (ValueError, KeyError):
        pass
    router = set()
    for j in hooks_dir.glob("*children*.json"):
        router |= set(re.findall(r"([\w.\-]+\.(?:sh|py))", _read(j)))
    starts: dict[str, int] = {}
    first = None
    timing = HOME / "hook_timing.jsonl"
    if timing.exists():
        for line in _read(timing).splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("phase") == "start" and d.get("hook"):
                starts[d["hook"]] = starts.get(d["hook"], 0) + 1
                ts = d.get("ts_ms")
                first = ts if first is None or (ts and ts < first) else first
    window = (
        ("since " + datetime.datetime.fromtimestamp(first / 1000).strftime("%Y-%m-%d"))
        if first
        else "an unknown start"
    )
    own = {
        "own_words_link_stop.py": sum(
            1 for _ in _read(HOME / "own_words_log.jsonl").splitlines() if _.strip()
        ),
        "memory_saved_warm.py": sum(
            1 for _ in _read(HOME / "memory_warm_log.jsonl").splitlines() if '"started"' in _
        ),
    }
    own = {k: v for k, v in own.items() if v}
    hook_runs: dict[str, dict[str, int]] = {}
    hook_run_note = "hook runs were not read from the harness record in this call"
    if harness_project is not None:
        try:
            seat_settings = json.loads(_read(ROOT / ".claude" / "settings.json"))
        except ValueError:
            seat_settings = {}
        hook_runs, hook_run_note = harness_hook_runs(
            harness_project, seat_settings, settings_changed_at(ROOT)
        )
    return House(
        modules=modules,
        src_texts=src_texts,
        test_texts=tests,
        runner_texts=runner,
        last_changed=_git_dates(git_repo, ref),
        open_pr_touches=_open_pr_files(git_repo),
        hook_files=[p.name for p in hook_paths],
        hook_events=events,
        router_children=router,
        hook_start_counts=starts,
        own_logs=own,
        commands=_walk_commands(root),
        fires_texts=fires,
        message_texts={f"src/divineos/{k}": v for k, v in src_texts.items()},
        notes=[window],
        hook_runs=hook_runs,
        hook_run_note=hook_run_note,
    )


def _replace_const(page: str, name: str, value) -> str:
    """Replace the JSON value of `const NAME = ...;` in the page's script, touching nothing else."""
    marker = f"const {name} = "
    i = page.find(marker)
    if i < 0:
        raise ValueError(f"the page has no {name} data; refusing to render a page from nothing")
    start = i + len(marker)
    _, end = json.JSONDecoder().raw_decode(page[start:])
    return page[:start] + json.dumps(value) + page[start + end :]


def render_page(page: str, data: dict, ci: str, ci_date: str) -> str:
    """The System Map page with its data replaced and its own code left alone."""
    page = _replace_const(
        page,
        "DATA",
        {"limits": data["limits"], "window": data.get("window", ""), "ci": ci, "ci_date": ci_date},
    )
    page = _replace_const(page, "FAMS", data["families"])
    page = _replace_const(page, "FINDINGS", data["findings"])
    return _replace_const(page, "ASOF", data["as_of"])


def _latest_main_ci() -> tuple[str, str]:
    r = subprocess.run(
        ["gh", "run", "list", "--branch", "main", "--limit", "1", "--json", "conclusion,createdAt"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(ROOT),
    )
    try:
        row = json.loads(r.stdout)[0]
        return row.get("conclusion") or "unknown", (row.get("createdAt") or "")[:10]
    except (ValueError, IndexError):
        return "unknown", ""


def main(argv: list[str]) -> int:
    if "--page" in argv:
        i = argv.index("--page")
        template, out = Path(argv[i + 1]), Path(argv[i + 2])
        html = template.read_text(encoding="utf-8")
        # The page is built from this seat's own recount; the shared file is no longer written by any recount.
        seat_file = seat_map_path(MAPS, detect_seat())
        data = json.loads(
            (seat_file if seat_file.exists() else MAPS / "system_map.json").read_text(
                encoding="utf-8"
            )
        )
        ci, ci_date = _latest_main_ci()
        page = render_page(html, data, ci=ci, ci_date=ci_date)
        body = (
            page[page.index("<body>") + len("<body>") : page.rindex("</body>")]
            if "<body>" in page
            else page
        )
        out.write_text(body, encoding="utf-8")
        print(f"page body written to {out} ({len(body)} chars; main's last run: {ci} on {ci_date})")
        return 0
    # Always recount from the DESCRIBED base: the last map whose parts people described in plain words. Reading
    # the previous recount instead made a second run report "0 added, 0 gone" and lose the first run's report
    # (it did, twice, on 2026-11-10). The base is made once, from the map as it stands the first time this runs,
    # and is only ever replaced by hand, when someone has described the new parts.
    described = MAPS / "system_map_described.json"
    if not described.exists():
        described.write_text(
            (MAPS / "system_map.json").read_text(encoding="utf-8"), encoding="utf-8"
        )
    old = json.loads(described.read_text(encoding="utf-8"))
    seat = argv[argv.index("--seat") + 1] if "--seat" in argv else detect_seat()
    ref = argv[argv.index("--ref") + 1] if "--ref" in argv else "origin/main"
    fetched = subprocess.run(
        ["git", "-C", str(ROOT), "fetch", "-q", "origin", "main"],
        capture_output=True,
        text=True,
        timeout=180,
    )
    if fetched.returncode != 0:
        print(
            f"could not fetch origin/main ({fetched.stderr.strip()[:120]}): counting what it was at the last fetch"
        )
    today = datetime.date.today().isoformat()
    # Importing the exported tree's command line opens a log file inside it that stays open until this process
    # ends, and Windows will not delete an open file, so cleanup errors are ignored (the folder is the OS's to sweep).
    with tempfile.TemporaryDirectory(prefix="map_tree_", ignore_cleanup_errors=True) as tmp:
        tree = Path(tmp) / "tree"
        commit = export_tree(ROOT, ref, tree)
        house = collect_house(tree, ROOT, ref, harness_project=project_dir_for(ROOT))
        here = [
            p.relative_to(ROOT / "src" / "divineos").as_posix()
            for p in (ROOT / "src" / "divineos").rglob("*.py")
            if "__pycache__" not in p.parts
        ]
        counted = {
            "commit": commit,
            "ref": ref,
            "seat": seat,
            "only_in_this_checkout": only_in_this_checkout(here, house.modules),
        }
        new, report = recount(old, house, today, counted=counted)
    print(
        f"counted {ref} at {commit[:9]} for seat {seat}; {len(counted['only_in_this_checkout'])} modules exist only in this checkout"
    )
    c = report["counts"]
    print(f"recounted {today}: {c['module']} modules, {c['hook']} hooks, {c['command']} commands")
    print(f"added since the last map: {len(report['added'])}; gone: {len(report['gone'])}")
    for line in report["not_recounted"]:
        print("not recounted:", line)
    if "--report" in argv:
        return 0
    kept = write_seat_map(MAPS, seat, new, report, datetime.datetime.now())
    print(
        "wrote",
        seat_map_path(MAPS, seat),
        f"(the file it replaced kept as {kept.name})" if kept else "(nothing to keep: first write)",
    )
    return 0


def seat_map_path(maps_dir: Path, seat: str | None) -> Path:
    """The file one seat's recount writes. Never the shared file: two seats writing one file undo each other."""
    return maps_dir / f"system_map.{seat or 'unknown-seat'}.json"


def write_seat_map(
    maps_dir: Path, seat: str | None, new: dict, report: dict, now: datetime.datetime
) -> Path | None:
    """Write this seat's map and report, KEEPING the file being replaced; returns where it was kept, or None.

    2026-12-12 and again 2026-12-19: a recount replaced the map and the only backup it made was of an older base,
    not of the file it replaced, while the message said the old data had been kept. So the copy is of the CURRENT
    file, made before the write, named by the time, and never over an earlier copy made in the same second.
    """
    path = seat_map_path(maps_dir, seat)
    kept = None
    if path.exists():
        kept = path.with_name(f"{path.stem}_before_{now:%Y%m%d_%H%M%S}.json")
        n = 1
        while kept.exists():
            kept = path.with_name(f"{path.stem}_before_{now:%Y%m%d_%H%M%S}_{n}.json")
            n += 1
        kept.write_bytes(path.read_bytes())
    path.write_text(json.dumps(new), encoding="utf-8")
    seat_report = maps_dir / f"system_map_recount_report.{seat or 'unknown-seat'}.json"
    seat_report.write_text(json.dumps(report, indent=1), encoding="utf-8")
    return kept


def detect_seat() -> str | None:
    """Which seat this checkout is, asked of the house in its own process so the recount's imports stay clean."""
    code = "from divineos.core.sibling_audit_rounds import this_seat; print(this_seat() or '')"
    env = {
        **os.environ,
        "PYTHONPATH": str(ROOT / "src") + os.pathsep + os.environ.get("PYTHONPATH", ""),
    }
    r = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        cwd=str(ROOT),
    )
    return r.stdout.strip() or None if r.returncode == 0 else None


if __name__ == "__main__":
    sys.exit(main(sys.argv))
