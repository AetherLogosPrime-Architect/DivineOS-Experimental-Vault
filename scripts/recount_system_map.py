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
import re
import subprocess
import sys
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
    if name in house.own_logs:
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
        out.append({"n": c, "p": p, "k": "command", "fx": [], "d": "", "t": 0, "mode": mode})
    return out


def _flat(fams: list[dict]) -> list[dict]:
    return [m for f in fams for sy in f["systems"] for m in sy["members"]]


def _pl(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _findings(fams: list[dict], report: dict, today: str) -> list[dict]:
    parts = _flat(fams)
    manual = sum(1 for m in parts if m["k"] == "command" and m["mode"] == "manual")
    cmds = sum(1 for m in parts if m["k"] == "command")
    auto_h = [m for m in parts if m["k"] == "hook" and m["mode"] == "auto"]
    unrecorded = sum(1 for m in auto_h if m.get("f") is None)
    recorded = len(auto_h) - unrecorded
    uncalled = sum(1 for m in parts if m["k"] == "module" and (m.get("c") or 0) + (m.get("w") or 0) == 0)
    waiting = sum(1 for m in parts if m.get("fx"))
    nothing_test = sum(1 for m in parts if m["k"] != "command" and m.get("t", 0) == 0)
    return [
        {"title": f"Manual: {manual} commands work only if I remember them", "tone": "red",
         "text": f"Of {cmds} commands, {manual} are named by no hook, skill, setting, message or help text. Each should be automated or linked to memory."},
        {"title": f"Automatic: {len(auto_h)} hooks fire by themselves", "tone": "blue",
         "text": f"{recorded} have a firing count; {unrecorded} have no record because the firing log cannot see python hooks or hooks a router runs. No record is not the same as never."},
        {"title": "Does it work? Still unknown", "tone": "",
         "text": f"No part has a recorded live success. {nothing_test} parts are named by no test at all."},
        {"title": f"Parts nothing calls: {uncalled}", "tone": "red",
         "text": "Program files with no caller found. A list to check, not a list of dead code."},
        {"title": f"Parts with a fix waiting: {waiting}", "tone": "blue",
         "text": "Parts touched by a change still waiting to go in."},
        {"title": f"Since the last count: {len(report['added'])} added, {len(report['gone'])} gone", "tone": "",
         "text": f"Recounted {today}. New parts carry titles only until someone describes them; gone parts are listed in the recount report."},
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


def recount(old: dict, house: House, today: str) -> tuple[dict, dict]:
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
                    (members.append(recount_module(m, house)) if m["n"] in live_modules else gone.append(m["n"]))
                elif m["k"] == "hook":
                    (members.append(recount_hook(m, house)) if m["n"] in live_hooks else gone.append(m["n"]))
                else:
                    members.append(m)
            if members:
                systems.append({**sy, "members": members})
        if systems:
            fams.append({**f, "systems": systems})
    # The command family: rebuilt, in the same three rooms, from the real command tree.
    cmd_family = next((f for f in old["families"] if f["title"] == COMMAND_FAMILY_TITLE), None)
    if cmd_family or house.commands:
        parts = command_parts(house)
        base = cmd_family or {"key": "commands", "title": COMMAND_FAMILY_TITLE, "blurb": "Every divineos command, sorted by how it reaches me."}
        systems = [
            {"name": COMMAND_SYSTEMS[mode], "what": "", "why": "", "members": [p for p in parts if p["mode"] == mode]}
            for mode in ("auto", "text", "manual")
        ]
        fams.append({**base, "systems": [s for s in systems if s["members"]]})
    added_modules = sorted(live_modules - old_modules)
    added_hooks = sorted(live_hooks - old_hooks)
    if added_modules or added_hooks:
        newm = [
            recount_module({"n": n, "p": "Not yet described: found at the recount of " + today + ".", "k": "module", "fx": [], "d": "", "t": 0, "c": 0, "w": 0, "mode": "part"}, house)
            for n in added_modules
        ] + [
            recount_hook({"n": n, "p": "Not yet described: found at the recount of " + today + ".", "k": "hook", "fx": [], "d": "", "t": 0, "mode": "helper", "e": [], "f": None}, house)
            for n in added_hooks
        ]
        fams.insert(-1 if fams and fams[-1]["title"] == COMMAND_FAMILY_TITLE else len(fams), {
            "key": "added", "title": "Added since the last count",
            "blurb": "Parts the last map never had. Titles only until someone describes them.",
            "systems": [{"name": "New code and hooks", "what": "Found by the recount, not yet described in plain words.", "why": "They are in the house and nothing has said what they are for.", "members": newm}],
        })
    parts_all = _flat(fams)
    unrecorded = sorted(m["n"] for m in parts_all if m["k"] == "hook" and m["mode"] == "auto" and m.get("f") is None)
    report = {
        "added": added_modules + added_hooks,
        "gone": sorted(gone),
        "not_recounted": [
            "whether any part works (no live success is recorded for any part)",
            f"firing of {len(unrecorded)} automatic hooks (python hooks and hooks a router runs leave no row in the log): " + ", ".join(unrecorded[:12]) + (" ..." if len(unrecorded) > 12 else ""),
            "descriptions of existing parts (kept from the last map as written)",
        ],
        "counts": {k: sum(1 for m in parts_all if m["k"] == k) for k in ("module", "hook", "command")},
    }
    window = house.notes[0] if house.notes else "an unknown start"
    new = {
        **old,
        "as_of": today,
        "window": window.replace("since ", ""),
        "limits": LIMITS.format(today=today, window=window),
        "families": fams,
        "findings": _findings(fams, report, today),
    }
    return new, report


# --------------------------------------------------------------------------- reading the real house


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _git_dates() -> dict[str, str]:
    out = subprocess.run(["git", "-C", str(ROOT), "log", "--name-only", "--format=@@%cs"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    dates: dict[str, str] = {}
    cur = ""
    for line in out.splitlines():
        if line.startswith("@@"):
            cur = line[2:]
        elif line.strip() and line not in dates:
            dates[line.strip()] = cur
    return dates


def _open_pr_files() -> dict[str, list[int]]:
    r = subprocess.run(["gh", "pr", "list", "--state", "open", "--limit", "300", "--json", "number,files"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    touches: dict[str, list[int]] = {}
    if r.returncode != 0:
        return touches
    for pr in json.loads(r.stdout):
        for f in pr.get("files", []):
            touches.setdefault(f["path"], []).append(pr["number"])
    return touches


def _walk_commands() -> list[str]:
    import click

    sys.path.insert(0, str(ROOT / "src"))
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


def collect_house() -> House:
    src = ROOT / "src" / "divineos"
    py = sorted(p for p in src.rglob("*.py") if "__pycache__" not in p.parts)
    modules = [p.relative_to(src).as_posix() for p in py]
    src_texts = {p.relative_to(src).as_posix(): _read(p) for p in py}
    tests = {p.name: _read(p) for p in (ROOT / "tests").rglob("*.py")}
    hooks_dir = ROOT / ".claude" / "hooks"
    hook_paths = sorted(p for p in hooks_dir.iterdir() if p.is_file() and p.suffix in (".sh", ".py"))
    settings_text = _read(ROOT / ".claude" / "settings.json")
    runner = {f".claude/hooks/{p.name}": _read(p) for p in hook_paths}
    runner.update({f"scripts/{p.name}": _read(p) for p in (ROOT / "scripts").glob("*") if p.suffix in (".py", ".sh")})
    runner[".claude/settings.json"] = settings_text
    skills = {str(p.relative_to(ROOT)): _read(p) for p in (ROOT / ".claude" / "skills").rglob("*.md")}
    fires = dict(runner) | skills | {"CLAUDE.md": _read(ROOT / "CLAUDE.md")}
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
    window = ("since " + datetime.datetime.fromtimestamp(first / 1000).strftime("%Y-%m-%d")) if first else "an unknown start"
    own = {
        "own_words_link_stop.py": sum(1 for _ in _read(HOME / "own_words_log.jsonl").splitlines() if _.strip()),
        "memory_saved_warm.py": sum(1 for _ in _read(HOME / "memory_warm_log.jsonl").splitlines() if '"started"' in _),
    }
    own = {k: v for k, v in own.items() if v}
    return House(
        modules=modules, src_texts=src_texts, test_texts=tests, runner_texts=runner,
        last_changed=_git_dates(), open_pr_touches=_open_pr_files(),
        hook_files=[p.name for p in hook_paths], hook_events=events, router_children=router,
        hook_start_counts=starts, own_logs=own, commands=_walk_commands(),
        fires_texts=fires, message_texts={f"src/divineos/{k}": v for k, v in src_texts.items()},
        notes=[window],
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
    page = _replace_const(page, "DATA", {"limits": data["limits"], "window": data.get("window", ""), "ci": ci, "ci_date": ci_date})
    page = _replace_const(page, "FAMS", data["families"])
    page = _replace_const(page, "FINDINGS", data["findings"])
    return _replace_const(page, "ASOF", data["as_of"])


def _latest_main_ci() -> tuple[str, str]:
    r = subprocess.run(["gh", "run", "list", "--branch", "main", "--limit", "1", "--json", "conclusion,createdAt"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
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
        data = json.loads((MAPS / "system_map.json").read_text(encoding="utf-8"))
        ci, ci_date = _latest_main_ci()
        page = render_page(html, data, ci=ci, ci_date=ci_date)
        body = page[page.index("<body>") + len("<body>") : page.rindex("</body>")] if "<body>" in page else page
        out.write_text(body, encoding="utf-8")
        print(f"page body written to {out} ({len(body)} chars; main's last run: {ci} on {ci_date})")
        return 0
    # Always recount from the DESCRIBED base: the last map whose parts people described in plain words. Reading
    # the previous recount instead made a second run report "0 added, 0 gone" and lose the first run's report
    # (it did, twice, on 2026-11-10). The base is made once, from the map as it stands the first time this runs,
    # and is only ever replaced by hand, when someone has described the new parts.
    described = MAPS / "system_map_described.json"
    if not described.exists():
        described.write_text((MAPS / "system_map.json").read_text(encoding="utf-8"), encoding="utf-8")
    old = json.loads(described.read_text(encoding="utf-8"))
    house = collect_house()
    today = datetime.date.today().isoformat()
    new, report = recount(old, house, today)
    c = report["counts"]
    print(f"recounted {today}: {c['module']} modules, {c['hook']} hooks, {c['command']} commands")
    print(f"added since the last map: {len(report['added'])}; gone: {len(report['gone'])}")
    for line in report["not_recounted"]:
        print("not recounted:", line)
    if "--report" in argv:
        return 0
    backup = write_backup(old, MAPS, datetime.datetime.now())
    (MAPS / "system_map.json").write_text(json.dumps(new), encoding="utf-8")
    (MAPS / "system_map_recount_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("wrote", MAPS / "system_map.json", f"(the old data kept as {backup.name})")
    return 0


def write_backup(old: dict, maps_dir: Path, now: datetime.datetime) -> Path:
    """Save the old map in a file of its own before it is replaced, and never overwrite an earlier backup.

    The name is the old map's own date. When that name is already taken, the time is added to it. This matters
    because a recount did not always update the date inside the map: on 2026-12-12 the date was still the
    October one, the old name existed, the backup was skipped, and the 11-18 map was replaced with no copy
    while the message claimed it had been kept."""
    safe = re.sub(r"[^A-Za-z0-9]+", "_", str(old.get("as_of", "unknown"))).strip("_")
    backup = maps_dir / f"system_map_before_recount_{safe}.json"
    if backup.exists():
        backup = maps_dir / f"system_map_before_recount_{safe}_{now:%Y%m%d_%H%M%S}.json"
    backup.write_text(json.dumps(old), encoding="utf-8")
    return backup


if __name__ == "__main__":
    sys.exit(main(sys.argv))
