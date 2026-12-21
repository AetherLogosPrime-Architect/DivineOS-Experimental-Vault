"""Plant one fault at a time in a copy of the watcher; the proof must go red for each. SURVIVED = a guard no case pins.
Run: python -X utf8 -I watcher_mutants.py [J|S]   (J = judging faults, quick; S = live sampler faults, slower)"""
import pathlib, subprocess, sys, re, os
HERE = pathlib.Path(__file__).resolve().parent
SRC = (HERE / "subject" / "push_watcher.py").read_text(encoding="utf-8")
TMP = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/watcher_mutants"); TMP.mkdir(parents=True, exist_ok=True)
# (name, old, new, live-case tags to run or None for part A only)
M = [
 ("J1 a watcher that looked zero times is reported as NOTHING_SEEN", "        outcome = WATCHER_FAILED", "        outcome = NOTHING_SEEN", None),
 ("J2 zero looks on a check-stopped push also counts as a failed watcher", 'elif n == 0 and family != "stopped_before_tests":', "elif n == 0:", None),
 ("J3 an ordinary FAILED line may outrank a memory crash", '    if infra_kind(output_tail):\n        return "infrastructure"  # first, so an ordinary FAILED line cannot hide the crash that caused it\n', "", None),
 ("J4 the bare -q summary line no longer counts as a summary", r'    r"|^(?:\d+ (?:passed|failed|errors?|skipped|deselected|xfailed|xpassed|warnings?)(?:, )?)+ in [\d.]+s"', r'    r"|^NEVERMATCH"', None),
 ("J5 'tree ended early' fires with workers still standing", "    return bool(workers) and workers <= ended", "    return bool(workers)", None),
 ("J6 a normal end (parent leaves with its workers) counts as a death", "        if alive_at(parent, check) and any(alive_at(s, check) for s in siblings):", "        if True:", None),
 ("J7 NOTHING_SEEN stops saying what it cannot see", 'f"and no settings change, and it cannot see {blind}." + where', 'f"and no settings change." + where', None),
 ("J8 a settings-file change alone is no longer NAMED", "    elif deaths or cfg:", "    elif deaths:", None),
 ("J9 an unreadable gate log is not told apart", "    elif family == COULD_NOT_READ_FAMILY:\n        outcome = COULD_NOT_LOOK\n", "", None),
 ("J10 an old gate log is read as this push's words", "    if tail_file.stat().st_mtime < min(starts):\n        return \"\", False\n", "", ["B8"]),
 ("J11 a passing push writes a report anyway", '    if report["outcome"] == "PASSED":\n        return ""\n    out_dir.mkdir', "    out_dir.mkdir", ["B6"]),
 ("S1 the watcher never notices its push is over (BOTH checks broken: the loop condition and the in-loop look)", "        while _alive(parent_pid, parent_created) and time.time() - began_run < MAX_WATCH_SECONDS:\n            time.sleep(INTERVAL)\n            n += 1\n            current = _snapshot(known, parent_pid)\n            if not _alive(parent_pid, parent_created):", "        while time.time() - began_run < MAX_WATCH_SECONDS:\n            time.sleep(INTERVAL)\n            n += 1\n            current = _snapshot(known, parent_pid)\n            if False:", ["B7"]),
 ("S2 the watcher no longer recognises test workers", 'SIGNATURE = "exec(eval(sys.stdin.readline()))"', 'SIGNATURE = "no-such-signature"', ["B1", "B2"]),
 ("S3 other pushes' workers count as mine", "        if root is None:\n            return True", "        if True:\n            return True", ["B9"]),
 ("S4 the last look (after the push is gone) is kept", "            if not _alive(parent_pid, parent_created):\n                # The hook is gone", "            if False:\n                # The hook is gone", ["B4", "B3"]),
]
want = sys.argv[1] if len(sys.argv) > 1 else "J"
out = []
for name, old, new, live in M:
    if (want == "J") != (live is None) and not (want == "J" and live is None) and not (want == "S" and live): continue
    if live is not None and want == "J": continue
    n = SRC.count(old)
    if n != 1: out.append((name, f"CANNOT APPLY (found {n}x)")); print(out[-1], flush=True); continue
    f = TMP / "mutant_watcher.py"; f.write_text(SRC.replace(old, new), encoding="utf-8")
    env = dict(os.environ)
    args = [sys.executable, "-X", "utf8", "-I", str(HERE / "watcher_proof.py"), str(f)]
    if live: args.append("B"); env["WP_ONLY"] = ",".join(live)
    r = subprocess.run(args, capture_output=True, text=True, timeout=1500, env=env)
    failed = re.findall(r"^FAIL\s+(\S+)", r.stdout, re.M)
    out.append((name, "CAUGHT by: " + "; ".join(failed) if failed else "SURVIVED (all green)")); print(out[-1], flush=True)
print("\n=== SUMMARY ===")
for name, res in out: print(f"{name[:76]:76s} {res}")
print(f"\ncaught {sum(1 for _,r in out if r.startswith('CAUGHT'))} of {len(out)}")
