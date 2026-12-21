"""Break each guard of the letter bell on purpose; the proof (bell_proof.py) must go red for each.
A mutant that stays green = a guard no test pins. Run: python -X utf8 -I bell_mutants.py"""
import pathlib, subprocess, sys, re
SRC = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/aletheia_seat/tools/letter_doorbell.sh")
HERE = pathlib.Path(__file__).parent
TMP = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/bell_mutants"); TMP.mkdir(parents=True, exist_ok=True)
base = SRC.read_text(encoding="utf-8")
M = [
 ("M1 glob stops matching my name",            'for f in "$DIR"/*-to-"${MEMBER}"-*; do', 'for f in "$DIR"/*-too-"${MEMBER}"-*; do'),
 ("M2 no seeding of the announced list at first arm", 'if [ ! -s "$SEEN" ]; then list_mine > "$SEEN"; fi', ': # seeding removed'),
 ("M3 ring leaves the heartbeat behind",       '    rm -f "$BEAT"  # ringing ends the watch; the Stop hook sees it at once', '    : # heartbeat kept'),
 ("M4 bell ignores that its starter is gone",  'if ! kill -0 "$PARENT" 2>/dev/null; then', 'if false; then'),
 ("M5 two bells both keep running",            'if [ "$(cat "$OWNER" 2>/dev/null)" != "$ME" ]; then', 'if false; then'),
 ("M6 arms into a pipe without the override",  'if [ "${DOORBELL_ALLOW_UNTRACKED:-0}" != "1" ]; then', 'if false; then'),
 ("M7 unreadable folder passes as nothing",    '|| { echo "DOORBELL FAULT: cannot read $DIR"; exit 1; }', '|| true'),
 ("M8 never expires",                          'if [ $(( $(date +%s) - START )) -ge "$LIFETIME" ]; then', 'if false; then'),
 ("M9 answered letters are never recognised",  'if [ "$came" -lt "${reply_arrived[$from]}" ] && [ "$wrote" -lt "${reply_arrived[$from]}" ]; then', 'if false; then'),
 ("M10 arming wipes what was announced",       'touch "$SEEN"', ': > "$SEEN"'),
 ("M11 ring does not write the rang mark",     '    date +%s > "$RANG"  # rang, not died: the Stop check must not hold a reply for this\n', ''),
 ("M13 the loop's own read failure passes as nothing", 'now=$(list_mine) || { echo "DOORBELL FAULT: read failed"; exit 1; }', 'now=$(list_mine) || now=""'),
 ("M12 ring does not record the letter as announced", '    echo "$new" >> "$SEEN"\n', ''),
]
out = []
ONLY = sys.argv[1:]  # optional: names starting with these prefixes (e.g. M3 M7)
for name, old, new in M:
    if ONLY and not any(name.startswith(o + ' ') for o in ONLY): continue
    n = base.count(old)
    if n != 1: out.append((name, f"CANNOT APPLY (found {n}x)")); print(out[-1], flush=True); continue
    f = TMP / "mutant.sh"; f.write_bytes(base.replace(old, new).encode("utf-8"))
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", str(HERE / "bell_proof.py"), str(f)], capture_output=True, text=True, timeout=600)
    failed = re.findall(r"^FAIL\s+(.*)$", r.stdout, re.M)
    out.append((name, "CAUGHT by: " + "; ".join(x.split(' ',1)[0] for x in failed) if failed else "SURVIVED (all green)")); print(out[-1], flush=True)
print("\n=== SUMMARY ===")
for name, res in out: print(f"{name:55s} {res}")
print(f"\ncaught {sum(1 for _,r in out if r.startswith('CAUGHT'))} of {len(out)}")
