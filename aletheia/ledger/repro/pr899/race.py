"""#899: does the PR's write_at_end lose sections in a race, and does Python's ordinary append (the thing it replaces)?
8 separate processes start at the same instant and each add ONE piece to one file; a piece is intact if its header AND its
last line are both there and the length is right. usage: python -X utf8 -B race.py <append_whole.py> [rounds] [piece_kb]"""
import sys, os, subprocess, tempfile, time, pathlib, json
MOD = pathlib.Path(sys.argv[1]).resolve(); ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 30; KB = int(sys.argv[3]) if len(sys.argv) > 3 else 4
WORKER = r'''
import sys, time, pathlib, importlib.util
mode, target, idx, start, kb, mod = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
piece = (f"## piece {idx} BEGIN\n" + ("x" * 63 + "\n") * (kb * 16) + f"## piece {idx} END\n").encode()
if mode == "pr":
    spec = importlib.util.spec_from_file_location("aw", mod); aw = importlib.util.module_from_spec(spec); spec.loader.exec_module(aw)
    write = lambda: aw.write_at_end(target, piece)
else:
    def write():
        with open(target, "ab") as f:      # Python's ordinary append: the C runtime on Windows seeks to the end, then writes
            f.write(piece)
while time.time() < start: pass
write()
'''
def one_round(mode, n=8):
    d = pathlib.Path(tempfile.mkdtemp(prefix="race_")); target = d / "letter.md"; target.write_bytes(b"")
    start = time.time() + 1.2
    procs = [subprocess.Popen([sys.executable, "-c", WORKER, mode, str(target), str(i), str(start), str(KB), str(MOD)]) for i in range(n)]
    for p in procs: p.wait()
    raw = target.read_bytes()
    pieces = {i: (f"## piece {i} BEGIN\n" + ("x" * 63 + "\n") * (KB * 16) + f"## piece {i} END\n").encode() for i in range(n)}
    # CONTIGUOUS and byte-exact: walk the file; at each position one whole piece must start and match to its last byte
    pos, seen = 0, set()
    while pos < len(raw):
        head = raw[pos:pos + 40].split(b"\n", 1)[0].decode("utf-8", "replace")
        try: i = int(head.split()[2])
        except Exception: break
        if i in seen or i not in pieces or raw[pos:pos + len(pieces[i])] != pieces[i]: break
        seen.add(i); pos += len(pieces[i])
    intact = len(seen) if pos == len(raw) else len(seen)
    data = raw.decode("utf-8", "replace")
    size_ok = len(data.encode()) == n * ((KB * 16) * 64 + len(f"## piece 0 BEGIN\n") + len(f"## piece 0 END\n"))
    return n - intact, size_ok
for mode, label in (("plain", "Python's ordinary append ('ab')"), ("pr", "the PR's write_at_end")):
    lost_rounds = 0; lost_total = 0; bad_size = 0
    for r in range(ROUNDS):
        lost, size_ok = one_round(mode); lost_total += lost; lost_rounds += 1 if lost else 0; bad_size += 0 if size_ok else 1
    print(f"{label:36s} {ROUNDS} rounds x 8 processes x {KB} KB: rounds that lost a piece = {lost_rounds}; pieces lost = {lost_total}; rounds with a wrong file size = {bad_size}")
