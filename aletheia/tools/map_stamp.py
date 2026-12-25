"""Stamp the System Map's parts with proof, and leave blank what cannot be proved.

Dad 2026-12-23: "the entire system map needs checked and stamped with proof of things working, trust nothing the map says
until its been verified". The map's own count that day: 1553 parts, none certified. This takes only the NAMES of the
parts from the map and proves each thing afresh, one column at a time. No column is ever called "works":

  there   the part exists on main
  same    both running copies hold the same file main holds
  loads   it can be loaded (module imports, command answers --help, hook parses)
  ran     the harness recorded it really running (hooks) or a seat really typed it without error (commands)
  bites   its own tests go red when its insides are removed (modules); BLIND means they stay green

  python map_stamp.py static   |  ran  |  bites [--limit N]  |  report
Writes only into aletheia_seat/ledger/map_stamps/ and a scratch folder under local_only/. Reads the house, the two
running copies and the session logs; changes none of them.
"""
import ast
import collections
import concurrent.futures as cf
import json
import os
import pathlib
import queue
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

SEAT = pathlib.Path(__file__).resolve().parent.parent
WORK = SEAT.parent / "local_only" / "map"
OUT = SEAT / "ledger" / "map_stamps"
CLONE = SEAT.parent / "house_checkout" / "main"
PY = str(SEAT.parent / "house_checkout" / "venv" / "Scripts" / "python.exe")
COPIES = {"aether": "C:/DIVINE OS/DivineOS-Experimental", "aria": "C:/DIVINE OS/DivineOS-Experimental-Aria-new"}
# my own recount when there is one (same tool the house uses, written into my folder), else the house's last
_MINE = SEAT.parent / "local_only" / "mapbuild" / "maps" / "system_map.aether.json"
MAP = _MINE if _MINE.exists() else pathlib.Path.home() / ".divineos-shared" / "maps" / "system_map.aether.json"
LOGS = pathlib.Path.home() / ".claude" / "projects"
LOW = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)  # Dad's computer is in use: give way to him
BASH = "C:/Program Files/Git/usr/bin/bash.exe"  # plain "bash" from Windows Python is the other Linux, which cannot see C:/


def run(args, cwd=None, env=None, timeout=120):
    try:
        p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, timeout=timeout, creationflags=LOW,
                           encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return None, "TIMED OUT"


def parts():
    data = json.loads(MAP.read_text(encoding="utf-8"))
    return [(m["n"], m["k"]) for f in data["families"] for s in f["systems"] for m in s["members"]]


def path_of(name, kind):
    if kind == "module":
        return "src/divineos/" + name
    if kind == "hook":
        return ".claude/hooks/" + name
    return None


def load(column):
    p = OUT / f"{column}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save(column, data):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{column}.json").write_text(json.dumps(data, indent=0, sort_keys=True), encoding="utf-8")


def tree_of(repo, ref="HEAD"):
    rc, out = run(["git", "-C", str(repo), "ls-tree", "-r", ref])
    if rc != 0:
        raise SystemExit(f"cannot read {repo}: {out[:200]}")
    return {line.split("\t", 1)[1]: line.split()[2] for line in out.splitlines() if "\t" in line}


def remove_scratch(folder):
    """Windows marks git's own files read-only, so a plain delete leaves the folder and the next run dies on it."""
    def writable_then_again(function, path, _error):
        os.chmod(path, stat.S_IWRITE)
        function(path)

    if folder.exists():
        shutil.rmtree(folder, onexc=writable_then_again)


def extract(dest, repo=None, ref="origin/main"):
    """A fresh copy of main's files, with its own git so hooks that ask for the top folder find it."""
    remove_scratch(dest)
    dest.mkdir(parents=True)
    tar = dest.parent / (dest.name + ".tar")
    rc, out = run(["git", "-C", str(repo or CLONE), "archive", "-o", str(tar), ref], timeout=600)
    if rc != 0:
        raise SystemExit(out[:300])
    shutil.unpack_archive(str(tar), str(dest), format="tar")
    tar.unlink()
    run(["git", "init", "-q"], cwd=str(dest))
    return dest


def scratch_env(tree):
    home = pathlib.Path(tempfile.mkdtemp(prefix="stamp_home_"))
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), DIVINEOS_HOME=str(home / ".divineos"),
               DIVINEOS_DB=str(home / "d.sqlite"), PYTHONPATH=str(tree / "src"), PYTHONIOENCODING="utf-8",
               HF_HOME=str(pathlib.Path.home() / ".cache" / "huggingface"), HF_HUB_OFFLINE="1")
    return env


COMMANDS = r'''
import json, sys
from click.testing import CliRunner
from divineos.cli import cli
names = json.loads(open(sys.argv[1], encoding="utf-8").read())
runner, out = CliRunner(), {}
for name in names:
    words = name.split()[1:]
    sys.argv = ["divineos", *words, "--help"]  # the briefing door reads the typed line itself, not what click was handed
    result = runner.invoke(cli, words + ["--help"])
    out[name] = "yes" if result.exit_code == 0 and "Usage:" in result.output else "NO: " + (str(result.exception) or result.output)[:150]
print("@@@" + json.dumps(out))
'''


def loads_in(tree, listed, wanted):
    """{part: "yes" or "NO: why"} for the wanted parts, each loaded from this one tree."""
    import hook_programs
    env = scratch_env(tree)
    loads = {}

    def one_module(name):
        dotted = "divineos." + name[:-3].replace("/", ".").removesuffix(".__init__")
        args = ["-m", "divineos", "--help"] if name == "__main__.py" else ["-c", f"import {dotted}"]  # importing __main__ runs it
        rc, out = run([PY, "-B", *args], cwd=str(tree), env=env, timeout=90)
        return name, "yes" if rc == 0 else "NO: " + (out.strip().splitlines() or ["?"])[-1][:150]

    with cf.ThreadPoolExecutor(6) as pool:
        loads.update(pool.map(one_module, [n for n, k in listed if k == "module" and n in wanted]))
    for name, kind in listed:
        if kind != "hook" or name not in wanted:
            continue
        file = tree / ".claude" / "hooks" / name
        if name.endswith(".py"):
            try:
                compile(file.read_text(encoding="utf-8", errors="replace"), name, "exec")
                loads[name] = "yes"
            except SyntaxError as exc:
                loads[name] = f"NO: line {exc.lineno} {exc.msg}"
        else:
            rc, out = run([BASH, "-n", file.as_posix()], timeout=60)
            bad = hook_programs.broken(file)
            loads[name] = "yes" if rc == 0 and not bad else "NO: " + (f"line {bad[0][0]} {bad[0][1]}" if bad else out[:150])
    commands = [n for n, k in listed if k == "command" and n in wanted]
    (WORK / "commands.json").write_text(json.dumps(commands), encoding="utf-8")
    rc, out = run([PY, "-B", "-c", COMMANDS, str(WORK / "commands.json")], cwd=str(tree), env=env, timeout=900)
    loads.update(json.loads(out.split("@@@", 1)[1]) if "@@@" in out else {n: "COULD NOT ASK" for n in commands})
    return loads


def both_word(kind, held, loads, seen):
    """What I can honestly say about one part in the two running rooms. held/loads/seen are {seat: value}."""
    have = [s for s in ("aether", "aria") if held.get(s)]
    if len(have) < 2:
        return "only in " + have[0] if have else "in neither room"
    broken = [s for s in have if loads.get(s) != "yes"]
    if broken:
        return "in both, does not start in " + " and ".join(broken)
    if kind == "module":
        return "in both, starts in both"  # nothing records a module running
    ran = [s for s in have if seen.get(s)]
    if len(ran) == 2:
        return "seen running in both"
    return f"in both, seen running only in {ran[0]}" if ran else "in both, never seen running"


def both():
    """Dad, 2026-12-24: "Why was something merged that was not running live in BOTH of your windows?" """
    listed, ran_rows = parts(), load("ran")
    recent = time.strftime("%Y-%m-%d", time.localtime(time.time() - 7 * 86400))  # running now, not once in April
    held, loads = {}, {}
    for seat, path in COPIES.items():
        dest = WORK / f"live_{seat}"
        extract(dest, path, "HEAD")
        files = tree_of(path)
        wanted = {n for n, k in listed if k == "command" or path_of(n, k) in files}
        loads[seat] = loads_in(dest, listed, wanted)
        held[seat] = {n for n, k in listed if (loads[seat].get(n) not in (None, "NO: 2") if k == "command" else n in wanted)}
    out = {}
    for name, kind in listed:
        row = ran_rows.get(name, {})
        out[name] = both_word(kind, {s: name in held[s] for s in COPIES}, {s: loads[s].get(name) for s in COPIES},
                              {s: row.get("last_" + s, "") >= recent for s in COPIES})
    save("both", out)
    print(collections.Counter(out.values()).most_common())


def static():
    listed = parts()
    rc, out = run(["git", "-C", str(CLONE), "fetch", "-q", "origin", "main"], timeout=300)
    main = tree_of(CLONE, "origin/main")
    copies = {seat: tree_of(path) for seat, path in COPIES.items()}
    tree = extract(WORK / "main")
    there, same = {}, {}
    for name, kind in listed:
        path = path_of(name, kind)
        if path:
            there[name] = "yes" if path in main else "NOT ON MAIN"
            if path in main:
                lacking = [seat for seat, t in copies.items() if t.get(path) != main[path]]
                same[name] = "yes" if not lacking else "differs in " + " and ".join(lacking)

    found = loads_in(tree, listed, {n for n, k in listed if k == "command" or there.get(n) == "yes"})
    loads = {n: v for n, v in found.items() if dict(listed)[n] != "command" or v}
    for name, kind in listed:
        if kind == "command":
            got = found.get(name)
            there[name] = "yes" if got == "yes" else "NOT ON MAIN" if got == "NO: 2" else "NOT ANSWERING"  # 2: no such command
    save("there", there)
    save("same", same)
    save("loads", loads)
    save("at", {"main": run(["git", "-C", str(CLONE), "rev-parse", "origin/main"])[1].strip(),
                "map": str(MAP.name), "parts": len(listed)})


# where a command can begin: the start of a line, after ; & | ( or a then/do, with an optional VAR=x, path or "python -m"
CALL = re.compile(r"""(?:^|[;&|(\n]|\bthen\b|\bdo\b)[ \t]*(?:\w+=\S*[ \t]+)*(?:(?:\S*python[0-9.]*(?:\.exe)?["']?(?:[ \t]+-X[ \t]+\S+)?[ \t]+-m[ \t]+)|(?:\S*/))?(divineos(?:[ \t]+[a-z0-9][a-z0-9_-]*)*)""")


def typed_commands(line, commands):
    """The map's commands this typed line actually calls; a name sitting inside a quoted sentence or an echo is not a call."""
    bare = re.sub(r"<<-?[ \t]*['\"]?(\w+)['\"]?.*?^\1\b", " ", line, flags=re.S | re.M)  # heredocs first: their tag is often quoted
    bare = re.sub(r"'[^']*'|" + r'"(?:\\.|[^"\\])*"', ' "x" ', bare)
    hit = []
    for found in CALL.finditer(bare):
        words = found[1].split()
        for n in range(len(words), 1, -1):  # longest name first, so "divineos admin x" is not also "divineos admin"
            name = " ".join(words[:n])
            if name in commands:
                hit.append(name)
                break
    return hit


def timed_hooks(timing=None, logs=None):
    """(hook, seat, day) from the house's own timing rows. Both seats write one file; the session id says whose row
    it is (a seat's chat record is named for its session). A row whose session I cannot place is left out."""
    timing = timing or pathlib.Path.home() / ".divineos" / "hook_timing.jsonl"
    whose = {f.stem: ("aria" if "-Aria" in d.name else "aether")
             for d in (logs or LOGS).glob("C--DIVINE-OS-DivineOS-Experimental*") for f in d.glob("*.jsonl")}
    try:
        lines = timing.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        seat = whose.get(row.get("session"))
        if seat and row.get("hook") and row.get("phase") == "start" and row.get("ts_ms"):
            yield row["hook"], seat, time.strftime("%Y-%m-%d", time.localtime(row["ts_ms"] / 1000))


def ran():
    """What the harness itself recorded, both seats. A typed row in the house's own stores is not read."""
    listed = parts()
    hooks = [n for n, k in listed if k == "hook"]
    commands = {n for n, k in listed if k == "command"}
    seen = {n: collections.Counter() for n in [*hooks, *commands]}
    last, seat_last = {}, collections.defaultdict(dict)
    for folder in LOGS.glob("C--DIVINE-OS-DivineOS-Experimental*"):
        seat = "aria" if "-Aria" in folder.name else "aether"
        for log in folder.glob("*.jsonl"):
            pending = {}
            with open(log, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    hook = '"hook_' in line and ".claude/hooks/" in line
                    typed = '"tool_use"' in line and "divineos " in line
                    answered = pending and '"tool_result"' in line
                    if not (hook or typed or answered):
                        continue
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    when = str(row.get("timestamp", ""))[:10]
                    att = row.get("attachment") or {}
                    if hook and str(att.get("type", "")).startswith("hook_"):
                        command = str(att.get("command", ""))
                        for name in hooks:
                            if "/" + name in command:
                                good = att.get("type") == "hook_success" and att.get("exitCode") == 0
                                seen[name]["ran_" + seat if good else str(att.get("type"))[5:]] += 1
                                if good:
                                    last[name] = max(last.get(name, ""), when)
                                    seat_last[name][seat] = max(seat_last[name].get(seat, ""), when)
                        continue
                    content = (row.get("message") or {}).get("content")
                    for block in content if isinstance(content, list) else []:
                        if not isinstance(block, dict):
                            continue
                        if block.get("type") == "tool_use" and block.get("name") in ("Bash", "PowerShell"):
                            hit = typed_commands(str((block.get("input") or {}).get("command", "")), commands)
                            if hit:
                                pending[block.get("id")] = (hit, when)
                        elif block.get("type") == "tool_result" and block.get("tool_use_id") in pending:
                            hit, day = pending.pop(block["tool_use_id"])
                            for name in hit:
                                seen[name]["errored" if block.get("is_error") else "ran_" + seat] += 1
                                if not block.get("is_error"):
                                    last[name] = max(last.get(name, ""), day)
                                    seat_last[name][seat] = max(seat_last[name].get(seat, ""), day)
    for name, seat, day in timed_hooks():  # the go-between hides single hooks from the chat record; the house times each
        key = name if name in seen else name + ".sh" if name + ".sh" in seen else None
        if key in hooks:
            seen[key]["ran_" + seat] += 1
            last[key] = max(last.get(key, ""), day)
            seat_last[key][seat] = max(seat_last[key].get(seat, ""), day)
    save("ran", {n: {**seen[n], "last": last.get(n, ""), **{"last_" + s: d for s, d in seat_last[n].items()}} for n in seen if seen[n]})


def gutted(source):
    """The same module with every function's inside replaced by a raise, or None if it has no functions."""
    tree = ast.parse(source)
    count = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node.body = [ast.parse("raise RuntimeError('GUTTED')").body[0]]
            count += 1
    return ast.unparse(tree) if count else None


def tests_for(tree):
    """{dotted module: [test files that import it]}, read from the tests' own import lines."""
    found = collections.defaultdict(list)
    for file in sorted((tree / "tests").rglob("test_*.py")):
        try:
            nodes = ast.walk(ast.parse(file.read_text(encoding="utf-8", errors="replace")))
        except SyntaxError:
            continue
        names = set()
        for node in nodes:
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module)
                names.update(f"{node.module}.{a.name}" for a in node.names)
        for name in names:
            if name.startswith("divineos."):
                found[name].append(file.relative_to(tree).as_posix())
    return found


def named_tests(tree, stem, parent=""):
    """Tests named for the part, however they load it (2026-12-24: one reached it through a script and was skipped,
    so a part was stamped BLIND that its own test does catch)."""
    if stem.startswith("__"):
        return set()
    found = (tree / "tests").rglob(f"test_{stem}*.py")
    if parent not in ("", "core", "hooks", "cli"):  # a name like "store" is shared: the test must know the folder too
        found = [f for f in found if parent in f.read_text(encoding="utf-8", errors="replace")]
    return {f.relative_to(tree).as_posix() for f in found}


def bites(limit=None, workers=4):
    listed = parts()
    loads, done = load("loads"), load("bites")
    first = extract(WORK / "gut0")
    importers = tests_for(first)
    todo = [n for n, k in listed if k == "module" and loads.get(n) == "yes" and n not in done]
    todo = todo[:limit] if limit else todo
    free = queue.Queue()
    free.put(first)
    for i in range(1, workers):
        free.put(extract(WORK / f"gut{i}"))

    def one(name):
        dotted = "divineos." + name[:-3].replace("/", ".").removesuffix(".__init__")
        stem = pathlib.Path(name).stem
        files = sorted(set(importers.get(dotted, [])) | named_tests(first, stem, pathlib.Path(name).parent.name), key=lambda f: (stem not in f, len(f)))[:6]
        if not files:
            return name, {"verdict": "NO TEST IMPORTS IT"}
        tree = free.get()
        target = tree / "src" / "divineos" / name
        original = target.read_bytes()
        try:
            empty = gutted(original.decode("utf-8", errors="replace"))
            if empty is None:
                return name, {"verdict": "nothing to remove"}
            args = [PY, "-B", "-m", "pytest", *files, "-q", "-x", "-p", "no:cacheprovider", "--timeout=90"]
            env = scratch_env(tree)
            rc, out = run(args, cwd=str(tree), env=env, timeout=240)
            if rc != 0:
                return name, {"verdict": "tests already red or too slow", "tests": files, "said": out.strip()[-200:]}
            target.write_text(empty, encoding="utf-8")
            rc, out = run(args, cwd=str(tree), env=scratch_env(tree), timeout=240)
            if rc == 0:
                return name, {"verdict": "BLIND: tests stay green with its insides removed", "tests": files}
            if rc is None:
                return name, {"verdict": "tests hang with its insides removed", "tests": files}
            return name, {"verdict": "bites", "tests": files}
        finally:
            target.write_bytes(original)
            free.put(tree)

    started = time.time()
    with cf.ThreadPoolExecutor(workers) as pool:
        for count, future in enumerate(cf.as_completed([pool.submit(one, n) for n in todo]), 1):
            name, result = future.result()
            done[name] = result
            if count % 20 == 0 or count == len(todo):
                save("bites", done)
                print(f"{count} of {len(todo)} after {int(time.time() - started)} s", flush=True)
    save("bites", done)


def probes():
    """What a person or helper actually watched a guard do through its real door (local_only/map/probe_*.json)."""
    seen = {}
    for file in sorted(WORK.glob("probe_*.json")):
        for name, row in json.loads(file.read_text(encoding="utf-8")).items():
            if row.get("mine") or (seen.get(name, {}).get("verdict") != "acted" and not seen.get(name, {}).get("mine")):
                seen[name] = row
    if seen:
        save("probed", seen)
    return seen


def row_of(name, kind, got):
    """One part's line: only what was proved, a dash where nothing was."""
    ran_ = got["ran"].get(name, {})
    seats = [s for s in ("aether", "aria") if ran_.get("ran_" + s)]
    watched = got["probed"].get(name, {}).get("verdict", "-") + (" (mine)" if got["probed"].get(name, {}).get("mine") else "")
    bit = got["bites"].get(name, {}).get("verdict", "-")
    return [name, kind, got["there"].get(name, "-"), got["same"].get(name, "-"), str(got["loads"].get(name, "-"))[:60],
            f"{'+'.join(seats)} {ran_.get('last', '')}".strip() if seats else "-", watched, bit.split(":")[0]]


def sheet():
    probes()
    got = {c: load(c) for c in ("there", "same", "loads", "ran", "probed", "bites", "both")}
    at = load("at")
    head = ["part", "kind", "on main", "same in both copies", "loads", "really ran (seat, last day)", "watched acting", "tests notice if gutted"]
    lines = [f"# System Map stamps, main {at['main'][:9]}", "",
             "Proved by tools/map_stamp.py and by watched probes. A dash means NOT PROVED, never 'fine'. No column says a part works:",
             "'ran' is the harness's own record of a clean exit (a part can run and do nothing), 'notice' means some test goes red", "",
             "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(str(c).replace("|", "/") for c in row_of(n, k, got)) + " |" for n, k in parts()]
    (OUT / "STAMPS.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT / "STAMPS.md", len(lines) - 7, "parts")


def rooms_code(word):
    """One letter for the page. It says what was seen, never which room failed or how: the page is public."""
    if word in ("seen running in both", "in both, starts in both"):
        return "B" if word.startswith("seen") else "S"
    if word.startswith("in both,"):
        return "H"
    return "X" if word else "?"


def quiet_code(name, code, sorted_quiet):
    """Say why a plugged-in door was not seen, where that is known, instead of one vague "not seen"."""
    if code != "H":
        return code
    for letter, group in (("G", "moved"), ("O", "says_off"), ("Q", "no_note"), ("W", "timed_quiet")):
        if name in sorted_quiet.get(group, []):
            return letter
    return code


def plain_code(name, kind, code, unused, bites):
    """Say what is known about a module that otherwise reads "not shown yet". "No test checks it directly" is not
    "untested": some are tested through the hook that runs them."""
    if name in unused:
        return "d"
    if kind == "module" and code == "n":
        verdict = bites.get(name, {}).get("verdict", "")
        if verdict.startswith("NO TEST"):
            return "x"
        if verdict.startswith("BLIND"):
            return "y"
    return code


def tried_code(name, kind, code, tried):
    """A never-typed command run bare in a throwaway house. "Answered" is not "works": several answer and are wrong."""
    if kind == "command" and code == "n" and name in tried:
        return {"answered": "k", "crashed": "f", "wrong": "g"}.get(tried[name], code)
    return code


def rest_code(name, kind, code, bites, probed):
    """The last of "not shown yet", where an earlier probe already says something."""
    if code != "n":
        return code
    if kind == "module":
        verdict = bites.get(name, {}).get("verdict", "")
        return "z" if verdict.startswith("nothing to remove") else "j" if verdict.startswith("tests already") else code
    seen = probed.get(name, {})
    if kind == "hook":
        return "e" if seen.get("too_eager") or seen.get("verdict") == "acted wrongly" else "q" if seen.get("verdict") == "did not act" else code
    return code


def public_stamp(name, kind, got):
    """(code, differs) for the page. The page is PUBLIC: it says what was shown, never how a guard failed."""
    differs = 1 if str(got["same"].get(name, "yes")) != "yes" else 0
    ran_ = any(k.startswith("ran_") for k in got["ran"].get(name, {}))
    seen = got["probed"].get(name, {})
    if kind == "command":
        code = "m" if got["there"].get(name) != "yes" else "u" if ran_ else "n"
    elif kind == "module":
        code = "t" if got["bites"].get(name, {}).get("verdict") == "bites" else "n"
    elif seen.get("unplugged"):
        code = "o"  # switched off on purpose: neither proved nor failed
    elif seen.get("too_eager") or seen.get("verdict") in ("did not act", "acted wrongly"):
        code = "n"  # watched and it failed: never shown as proved on the strength of having run
    elif seen.get("verdict") == "acted":
        code = "w"
    else:
        code = "r" if ran_ else "n"
    return code, differs


PAGE_JS = r"""(function(){
var SAID={t:["\u2705 its tests notice if it breaks","good"],w:["\u2705 watched doing its job","good"],u:["\u2705 used without error","good"],
 r:["\u25D0 has run, not yet watched","warn"],o:["\u25CB switched off on purpose","none"],m:["\u274C not in the official house yet","bad"],n:["\u2754 not shown yet","none"],d:["\u25CB nothing uses this","bad"],x:["\u25D0 in use, no test checks it directly","warn"],y:["\u25D0 its tests stay green when it is emptied","warn"],k:["\u25D0 answered when tried in a scratch house","warn"],f:["\u274C crashed when tried","bad"],z:["\u25CB definitions only, nothing to break","none"],j:["\u2754 its tests could not be judged","none"],q:["\u25D0 pushed on it, it stayed quiet","warn"],e:["\u274C seen acting when or how it should not","bad"],g:["\u274C answered, but what it said was not true","bad"]};
var ROOMS={B:["\u2705 seen running in both rooms","good"],S:["\u25D0 starts in both rooms","warn"],H:["\u25D0 in both rooms, not seen running in both","warn"],X:["\u274C not running in both rooms","bad"],G:["\u25D0 runs inside the go-between, not seen on its own","warn"],O:["\u25CB replaced or left off on purpose","none"],Q:["\u2754 leaves no record when it runs","none"],W:["\u25D0 speaks only when something happens","warn"]};
function chip(text,tone){var e=document.createElement("span");e.textContent=text;
 e.style.cssText="display:inline-block;margin:4px 6px 0 0;padding:1px 8px;border-radius:6px;font-size:12.5px;background:var(--"+tone+"-bg);color:var(--"+tone+")";return e}
function stamp(){document.querySelectorAll(".part").forEach(function(part){
 if(part.getAttribute("data-proof"))return; var n=part.querySelector(".n"); if(!n)return; part.setAttribute("data-proof","1");
 var got=S[n.textContent.trim()], host=part.firstElementChild||part, said=got?SAID[got[0]]:["\u2754 from an older count, not checked","none"]; got=got||["",0];
 host.appendChild(chip(said[0],said[1])); var room=ROOMS[got[2]]; if(room)host.appendChild(chip(room[0],room[1]));
 if(got[1])host.appendChild(chip("not yet the same in both their copies","warn"))})}
function banner(){var first=document.querySelector("h1"); if(!first)return;
 var names=[].map.call(document.querySelectorAll(".part .n"),function(n){return n.textContent.trim()}), proved=names.filter(function(k){return S[k]&&"twu".indexOf(S[k][0])>=0}).length;
 var both=names.filter(function(k){return S[k]&&S[k][2]==="B"}).length;
 var on=new Set(names), gone=names.filter(function(k){return !S[k]}).length, newer=Object.keys(S).filter(function(k){return !on.has(k)}).length;
 var box=document.createElement("div"); box.className="how"; box.id="proofline";
 box.innerHTML="<b>Proof check, "+DAY+":</b> "+proved+" of "+names.length+" parts have been shown to do something. Open any part to see its stamp; the rest say why not, or what went wrong. A tick means something noticed it or ran it. It does not promise the part works."+" Seen running in both rooms this past week: "+both+" parts."+(gone?" "+gone+" parts listed here are from an older count and were not checked.":"")+(newer?" "+newer+" newer parts are not listed on this page yet.":"");
 first.parentNode.insertBefore(box, first.nextSibling);
 new MutationObserver(stamp).observe(document.body,{childList:true,subtree:true})}
banner(); stamp();
})();
"""


def page():
    """stamps.js, the one file the public map page loads beside itself."""
    probes()
    got = {c: load(c) for c in ("there", "same", "loads", "ran", "probed", "bites", "both")}
    sorted_quiet = load("wired").get("_sorted", {})
    table = {n: (*public_stamp(n, k, got), quiet_code(n, rooms_code(got["both"].get(n, "")), sorted_quiet)) for n, k in parts()}
    unused = OUT / "unused.json"
    unused = set(json.loads(unused.read_text(encoding="utf-8"))) if unused.exists() else set()
    kinds, tried = dict(parts()), load("tried")
    table = {n: (rest_code(n, kinds[n], tried_code(n, kinds[n], plain_code(n, kinds[n], v[0], unused, got["bites"]), tried), got["bites"], got["probed"]), *v[1:]) for n, v in table.items()}
    day = time.strftime("%B %d").replace(" 0", " ")
    out = WORK / "page" / "stamps.js"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"const S={json.dumps(table, separators=(',', ':'))};\nconst DAY={json.dumps(day)};\n{PAGE_JS}", encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes", dict(collections.Counter(v[0] for v in table.values())), "differ", sum(v[1] for v in table.values()), "rooms", dict(collections.Counter(v[2] for v in table.values())))


def report():
    listed = parts()
    watched = probes()
    there, same, loads, ran_, bit = (load(c) for c in ("there", "same", "loads", "ran", "bites"))
    print("at", load("at"))
    for kind in ("module", "hook", "command"):
        names = [n for n, k in listed if k == kind]
        print(f"== {kind}: {len(names)}")
        print("  missing from main:", sum(there.get(n) != "yes" for n in names))
        print("  cannot load:", sum(not str(loads.get(n, "yes")).startswith("yes") for n in names))
        if kind != "command":
            print("  differ in a running copy:", sum(str(same.get(n, "yes")) != "yes" for n in names))
        if kind != "module":
            proved = [n for n in names if any(k.startswith("ran_") for k in ran_.get(n, {}))]
            print("  recorded really running:", len(proved), " never recorded:", len(names) - len(proved))
        if kind == "hook":
            print("  watched through the real door:", dict(collections.Counter(watched.get(n, {}).get("verdict", "not watched yet") for n in names)))
        if kind == "module":
            for verdict, count in collections.Counter(bit.get(n, {}).get("verdict", "not tried yet") for n in names).most_common():
                print(f"  {verdict}: {count}")


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    what = sys.argv[1] if len(sys.argv) > 1 else "report"
    WORK.mkdir(parents=True, exist_ok=True)
    if what == "bites":
        bites(int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--limit" else None)
    else:
        {"static": static, "ran": ran, "both": both, "report": report, "sheet": sheet, "page": page}[what]()
