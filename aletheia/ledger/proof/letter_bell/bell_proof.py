"""Proof run for the letter bell (aletheia_seat/tools/letter_doorbell.sh).
Every case runs the REAL script in a sealed fake HOME (nothing of the real letters/bell is touched).
Run: python -X utf8 -I bell_proof.py [path-to-bell-script]   (default: the seat's own copy)
Each case prints PASS/FAIL with what it saw. MUTANTS (planted faults) must make at least one case FAIL."""
import os, sys, time, shutil, subprocess, pathlib, tempfile, re
SCRIPT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else r"C:/Users/aethe/Documents/Aletheia/aletheia_seat/tools/letter_doorbell.sh")
BASH = r"C:\Program Files\Git\bin\bash.exe"
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/bell_sandbox"); 
results = []

def fresh(name):
    h = ROOT / name
    if h.exists(): shutil.rmtree(h, ignore_errors=True)
    (h / ".divineos-shared" / "letters").mkdir(parents=True)
    (h / "tasks").mkdir()
    return h

def msys(p): 
    p = pathlib.Path(p).resolve().as_posix(); return "/" + p[0].lower() + p[2:] if len(p) > 1 and p[1] == ":" else p

def letter(h, name, text="x"):
    p = h / ".divineos-shared" / "letters" / name; p.write_text(text, encoding="utf-8"); return p

def start(h, member="aletheia", extra_env=None, hours=None, poll="1", untracked=False, parent_alive=True):
    """Start the bell with stdout going to a file named .../tasks/<id>.output (the shape the harness gives it)."""
    env = dict(os.environ); env["HOME"] = msys(h); env["DOORBELL_POLL"] = poll
    if hours is not None: env["DOORBELL_HOURS"] = str(hours)
    if untracked: env["DOORBELL_ALLOW_UNTRACKED"] = "1"
    if extra_env: env.update(extra_env)
    out = h / "tasks" / f"b{time.time_ns()}.output"
    f = open(out, "wb"); f.close()
    # The harness starts the bell from a shell, so its parent is a shell process the bell can see. A shell parent that
    # does something after the bell (the trailing true) cannot swap itself for the bell, so PPID stays a live shell.
    cmd = f'bash "{msys(SCRIPT)}" {member} > "{msys(out)}" 2>&1; echo $? > "{msys(out)}.rc"'
    p = subprocess.Popen([BASH, "-c", cmd], env=env)
    return p, out, f

def wait_exit(p, secs):
    try: p.wait(timeout=secs); return True
    except subprocess.TimeoutExpired: return False

def rc(out):
    q = pathlib.Path(str(out) + ".rc")
    for _ in range(20):
        if q.exists() and q.read_text().strip(): return int(q.read_text().strip())
        time.sleep(0.25)
    return None
def text(out): return out.read_text(encoding="utf-8", errors="replace")
def beat(h): return (h / ".divineos-shared" / ".aletheia_doorbell_alive")
def kill(p):   # only trees I started: taskkill on the wrapper's pid and its children
    if p.poll() is None:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
    try: p.wait(timeout=10)
    except Exception: pass

def case(name, ok, seen):
    results.append((name, ok)); print(("PASS  " if ok else "FAIL  ") + name + "\n        saw: " + seen.replace("\n", " | ")[:230])

# 1. rings for a NEW letter addressed to me, names it, deletes heartbeat, writes the rang mark, exits 0
h = fresh("c1"); letter(h, "aether-to-aletheia-2026-12-21-old.md")
p, out, f = start(h); time.sleep(3); alive_before = beat(h).exists()
letter(h, "aria-to-aletheia-2026-12-21-new-one.md")
done = wait_exit(p, 20); f.close(); t = text(out)
case("1 rings for a new letter to me", done and rc(out) == 0 and "LETTER ARRIVED" in t and "aria-to-aletheia-2026-12-21-new-one.md" in t and "old.md" not in t.split("LETTER ARRIVED")[-1] and alive_before and not beat(h).exists() and (h/".divineos-shared"/".aletheia_doorbell_rang").exists(), f"exit={rc(out)} heartbeat_before={alive_before} heartbeat_after={beat(h).exists()} | {t.strip()[-160:]}")
kill(p)

# 2. does NOT ring for letters to other people (stays alive across many polls)
h = fresh("c2"); letter(h, "aether-to-aletheia-old.md")
p, out, f = start(h); time.sleep(3)
for n in ("aether-to-aria-1.md", "aria-to-aether-2.md", "aletheia-to-aether-3.md", "to-aletheia-5.md", "aletheia-to-aether-and-aria-6.md"): letter(h, n)
still = not wait_exit(p, 6); f.close(); t = text(out)
case("2 silent for letters not addressed to me", still and "LETTER ARRIVED" not in t, f"alive_after_6s={still} | {t.strip()[-120:]}")
kill(p)

# 3. an already-announced letter never rings again (arm with the same letter present: it was announced at first arm)
h = fresh("c3"); letter(h, "aria-to-aletheia-present-at-arm.md")
p, out, f = start(h); still = not wait_exit(p, 6); f.close(); t = text(out)
case("3 a letter already there at arm time does not ring", still and "LETTER ARRIVED" not in t, f"alive={still} | {t.strip()[-120:]}")
kill(p)

# 4. a letter that lands while the bell is DOWN rings on the next arm (the 'three missed' bug)
h = fresh("c4"); letter(h, "aria-to-aletheia-first.md")
p, out, f = start(h); time.sleep(3); kill(p); f.close()          # first bell recorded 'first' as announced, then died
letter(h, "aether-to-aletheia-landed-while-down.md")
p, out, f = start(h); done = wait_exit(p, 20); f.close(); t = text(out)
case("4 a letter that landed while down rings at next arm", done and "aether-to-aletheia-landed-while-down.md" in t, f"exit={p.returncode} | {t.strip()[-160:]}")
kill(p)

# 5. 'an answered letter is not news': a letter to me that arrived BEFORE my reply to that same sender is not rung at arm;
#    one from a sender I have NOT answered does ring on the next loop (here the first arm listed them: so test via a fresh SEEN)
h = fresh("c5")
letter(h, "aria-to-aletheia-before-my-reply.md"); time.sleep(1.2)
letter(h, "aletheia-to-aria-my-reply.md"); time.sleep(1.2)
letter(h, "aether-to-aletheia-unanswered-sender.md")
seen = h/".divineos-shared"/".aletheia_doorbell_announced"; seen.write_text("some-old-name-to-aletheia-x.md\n")   # non-empty seen list: so arm does NOT bulk-announce
p, out, f = start(h); done = wait_exit(p, 20); f.close(); t = text(out); after = t.split("LETTER ARRIVED:")[-1] if "LETTER ARRIVED" in t else ""
case("5 answered letter is quiet; unanswered sender's letter rings", done and "aether-to-aletheia-unanswered-sender.md" in after and "aria-to-aletheia-before-my-reply.md" not in after, f"exit={p.returncode} | {after.strip()[:200]}")
kill(p)

# 6. refuses to arm when its output is NOT a harness task file (exit 3, says so); accepts the override
h = fresh("c6"); env = dict(os.environ); env["HOME"] = msys(h)
r = subprocess.run([BASH, msys(SCRIPT), "aletheia"], env=env, capture_output=True, text=True, timeout=30)
case("6 refuses to arm into a pipe (no one would be woken)", r.returncode == 3 and "NOT ARMED" in r.stdout, f"exit={r.returncode} | {r.stdout.strip()[:160]}")
env2 = dict(env); env2["DOORBELL_ALLOW_UNTRACKED"] = "1"; env2["DOORBELL_POLL"] = "1"
pp = subprocess.Popen([BASH, "-c", f'bash "{msys(SCRIPT)}" aletheia; true'], env=env2, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
first = pp.stdout.readline(); kill(pp)
case("6b the spelled-out override arms and says so", "armed" in first and "override" in first, first.strip()[:170])

# 7. cannot read the letters folder -> says FAULT and exits 1 (never 'nothing arrived')
h = fresh("c7"); shutil.rmtree(h/".divineos-shared"/"letters")
p, out, f = start(h); done = wait_exit(p, 20); f.close(); t = text(out)
case("7 missing letters folder at arm time is a loud fault (cannot read)", done and rc(out) == 1 and "cannot read" in t, f"exit={rc(out)} | {t.strip()[:120]}")
kill(p)

# 8. one bell owns the watch: a second arm replaces the first, which leaves silently WITHOUT ringing for a new letter
h = fresh("c8"); letter(h, "aria-to-aletheia-seed.md")
p1, o1, f1 = start(h); time.sleep(3)
p2, o2, f2 = start(h); time.sleep(3)
letter(h, "aether-to-aletheia-after-second-arm.md")
d1 = wait_exit(p1, 15); d2 = wait_exit(p2, 15); f1.close(); f2.close(); t1, t2 = text(o1), text(o2)
case("8 second bell takes over; first leaves silent; second rings once", d1 and "LETTER ARRIVED" not in t1 and d2 and "after-second-arm" in t2, f"first(exit={p1.returncode}): {t1.strip()[-80:]!r} | second(exit={p2.returncode}): {t2.strip()[-110:]}")
kill(p1); kill(p2)

# 9. expiry: after its lifetime it says so and exits (hours=0 makes it immediate)
h = fresh("c9"); p, out, f = start(h, hours=0); done = wait_exit(p, 15); f.close(); t = text(out)
case("9 a bell that outlives its lifetime says EXPIRED and exits", done and "DOORBELL EXPIRED" in t and not beat(h).exists(), f"exit={p.returncode} | {t.strip()[-110:]}")
kill(p)

# 10. its starter is gone -> it drops the heartbeat and leaves silently (no ring, nothing announced)
h = fresh("c10"); letter(h, "aria-to-aletheia-seed.md")
env = dict(os.environ); env["HOME"] = msys(h); env["DOORBELL_POLL"] = "1"; out = h/"tasks"/"parent.output"
wrapper = f'"{msys(SCRIPT)}" aletheia > "{msys(out)}" 2>&1 & echo $! > "{msys(h)}/bellpid"; sleep 4'
w = subprocess.Popen([BASH, "-c", wrapper], env=env); time.sleep(2.5); beat_during = beat(h).exists()
w.wait(timeout=20); time.sleep(4)
pidfile = h / "bellpid"; bell_pid = int(pidfile.read_text().strip()) if pidfile.exists() else None
rc10 = subprocess.run([BASH, "-c", f"kill -0 {bell_pid} 2>/dev/null; echo $?"], capture_output=True, text=True).stdout.strip() if bell_pid else "?"
case("10 bell whose starter is gone drops its heartbeat and leaves silently", beat_during and not beat(h).exists() and rc10 == "1" and "LETTER ARRIVED" not in text(out), f"heartbeat_while_parent_alive={beat_during} heartbeat_after={beat(h).exists()} bell_still_running(kill -0 rc)={rc10}")

# 11. A letter to TWO seats: the bell matches '*-to-<me>-*', so it hears the FIRST-named seat only.
h = fresh("c11"); letter(h, "seed-to-aletheia-x.md")
p, out, f = start(h); time.sleep(3)
letter(h, "aether-to-aletheia-and-aria-2026-12-21-me-first.md")
done = wait_exit(p, 15); f.close(); t = text(out)
case("11a two-seat letter, me named FIRST: rings", done and "me-first" in t, t.strip()[-110:]); kill(p)
h = fresh("c11b"); letter(h, "seed-to-aletheia-x.md")
p, out, f = start(h); time.sleep(3)
letter(h, "aether-to-aria-and-aletheia-2026-12-21-me-second.md")
rang = wait_exit(p, 8); f.close(); t = text(out)
print(("KNOWN GAP  " if not rang else "NO LONGER A GAP  ") + "11b two-seat letter, me named SECOND: bell " + ("rang" if rang else "stayed silent for 8 s") + "\n        saw: " + t.strip()[-100:].replace("\n"," | "))
GAP_11B_SILENT = not rang; kill(p)

# 7b. the folder becomes unreadable AFTER arming: the loop's own look must fault, not read it as 'nothing arrived'
h = fresh("c7b"); letter(h, "seed-to-aletheia-x.md")
p, out, f = start(h); time.sleep(3); shutil.rmtree(h/".divineos-shared"/"letters")
done = wait_exit(p, 15); f.close(); t = text(out)
case("7b folder vanishing while armed is a loud fault (read failed)", done and rc(out) == 1 and "read failed" in t, f"exit={rc(out)} | {t.strip()[-100:]}"); kill(p)

# 12. after a ring, re-arming with the SAME letter still lying there must not ring for it again (it was announced)
h = fresh("c12"); letter(h, "seed-to-aletheia-x.md")
p, out, f = start(h); time.sleep(3); letter(h, "aria-to-aletheia-rings-once.md"); done = wait_exit(p, 15); f.close(); kill(p)
p2, out2, f2 = start(h); quiet = not wait_exit(p2, 7); f2.close(); t2 = text(out2)
case("12 re-arming after a ring stays quiet about the letter that rang", done and quiet and "LETTER ARRIVED" not in t2, f"first rang={done}; after re-arm silent={quiet} | {t2.strip()[-100:]}"); kill(p2)

bad = [n for n, ok in results if not ok]
print(f"\n{len(results)-len(bad)} of {len(results)} passed (known gap 11b silent: {GAP_11B_SILENT})" + ("" if not bad else f"; FAILED: {bad}"))
sys.exit(1 if bad else 0)
