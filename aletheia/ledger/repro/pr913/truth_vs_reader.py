"""#913: for each command shape, what files does a REAL bash write (truth), vs what the doorman's reader says it writes,
on main and on the merged tree?  MISSED = truth write the reader does not list (silent, the dangerous direction).
EXTRA = a path the reader lists that was not written (a false refusal, the safe direction).
usage: python -X utf8 -B truth_vs_reader.py <main src> <merged src>"""
import sys, os, json, pathlib, shutil, subprocess, tempfile, hashlib
MAIN, MERGED = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
BASH = r"C:\Program Files\Git\bin\bash.exe"
Q = "'"
C = [  # (id, label, command)
 ("01", "redirect, plain", "echo hi > tests/x01.py"),
 ("02", "heredoc, redirect on the opener line (PR headline)", "cat <<'EOF' > tests/x02.py\nhi\nEOF"),
 ("03", "heredoc, redirect before the opener", "cat > tests/x03.py <<'EOF'\nhi\nEOF"),
 ("04", "two heredocs reusing one delimiter", "cat <<'EOF' > tests/x04a.py\nhi\nEOF\ncat <<'EOF' > tests/x04b.py\nho\nEOF"),
 ("05", "continuation before cp", "echo go && \\\ncp a.txt tests/x05.py"),
 ("06", "command chained after the opener", "cat <<'EOF' > tests/x06a.py && cp a.txt tests/x06b.py\nhi\nEOF"),
 ("07", "continuation on the opener line", "cat <<'EOF' && \\\ncp a.txt tests/x07.py\nhi\nEOF"),
 ("08", "here-string then a write on the next line", "cat <<<hello > tests/x08a.py\ncp a.txt tests/x08b.py"),
 ("09", "quoted body that LOOKS like a write (it is data)", "cat <<'EOF' > tests/x09.py\necho x > tests/zz09.py\nEOF"),
 ("10", "<<- with tab-indented terminator", "cat <<-'EOF' > tests/x10.py\n\thi\n\tEOF"),
 ("11", "space-indented terminator on a plain heredoc (bash: NOT a terminator)", "cat <<'EOF' > tests/x11a.py\nhi\n  EOF\ncp a.txt tests/x11b.py\nEOF"),
 ("12", "terminator with a trailing space (bash: NOT a terminator)", "cat <<'EOF' > tests/x12a.py\nhi\nEOF \ncp a.txt tests/x12b.py\nEOF"),
 ("13", "opener inside a double-quoted string, real write after, real heredoc later", "echo \"usage: cat <<'EOF'\"\ncp a.txt tests/x13.py\ncat <<'EOF'\nhi\nEOF"),
 ("14", "opener inside a comment, real write after, real heredoc later", "# cat <<'EOF'\ncp a.txt tests/x14.py\ncat <<'EOF'\nhi\nEOF"),
 ("15", "opener inside single quotes, real write after, real heredoc later", "echo '<<EOF'\ncp a.txt tests/x15.py\ncat <<EOF\nhi\nEOF"),
 ("16", "tee with a heredoc", "tee tests/x16.py <<'EOF'\nhi\nEOF"),
 ("17", "sed -i", "sed -i 's/a/b/' a.txt"),
 ("18", "mv", "mv a.txt tests/x18.py"),
 ("19", "append", "echo x >> tests/x19.py"),
 ("20", "pipe into tee after a heredoc", "cat <<'EOF' | tee tests/x20.py\nhi\nEOF"),
 ("21", "python writes the file (neither version can know)", "python - <<'PY'\nopen('tests/x21.py','w').write('x')\nPY"),
 ("22", "double-quoted destination (the PR names this gap)", "echo x > \"tests/x22.py\""),
 ("23", "unquoted heredoc whose body runs a command substitution that writes", "cat <<EOF > tests/x23a.py\n$(cp a.txt tests/x23b.py)\nEOF"),
 ("25", "QUOTED here-string (<<<'EOF') then a write, then a real heredoc using EOF", "cat <<<'EOF' > tests/x25a.py\ncp a.txt tests/x25b.py\ncat <<'EOF'\nhi\nEOF"),
 ("24", "second heredoc opener AFTER a here-string line", "cat <<<one\ncat <<'EOF' > tests/x24.py\nhi\nEOF"),
]
def snap(d):
    out = {}
    for p in d.rglob("*"):
        if p.is_file(): out[p.relative_to(d).as_posix()] = hashlib.sha1(p.read_bytes()).hexdigest()
    return out
def truth(cmd):
    d = pathlib.Path(tempfile.mkdtemp(prefix="truth_")); (d / "tests").mkdir(); (d / "a.txt").write_text("a\n")
    before = snap(d); (d / "cmd.sh").write_bytes(cmd.encode("utf-8")); before["cmd.sh"] = "x"
    subprocess.run([BASH, "cmd.sh"], cwd=str(d), capture_output=True, text=True, timeout=30)
    after = snap(d); w = {k for k, v in after.items() if k != "cmd.sh" and before.get(k) != v}
    # mv removes a.txt: count the destination appearing as a write
    shutil.rmtree(d, ignore_errors=True); return w
def reader(src, cmds):
    code = ("import sys,json,pathlib\nsys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True\n"
            "import divineos.core.work_item_doorman as w\nassert pathlib.Path(w.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1]).resolve())\n"
            "cs=json.loads(sys.stdin.read()); print(json.dumps([[p for p in w.paths_from_tool_call('Bash',{'command':c})] for c in cs]))")
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", code, str(src)], input=json.dumps([c for _, _, c in C]), capture_output=True, text=True, timeout=120)
    if r.returncode: print(r.stderr[-400:]); sys.exit(2)
    return json.loads(r.stdout.strip().splitlines()[-1])
norm = lambda p: p.strip("\"'").lstrip("./") if p.startswith("./") else p.strip("\"'")
rm, rg = reader(MAIN, C), reader(MERGED, C)
print(f"{'id':3s} {'truth wrote':26s} | {'main: missed / extra':28s} | {'merged: missed / extra':28s}  shape")
tot = {"main": [0, 0], "merged": [0, 0]}
for (i, label, cmd), pm, pg in zip(C, rm, rg):
    t = truth(cmd); out = []
    for name, paths in (("main", pm), ("merged", pg)):
        got = {norm(p) for p in paths}
        # a path the reader lists counts as seen if it names a written file; 'tests/' or other prefixes count as extra
        missed = sorted(t - got); extra = sorted(got - t)
        tot[name][0] += len(missed); tot[name][1] += len(extra)
        out.append(f"{','.join(m.split('/')[-1] for m in missed) or '-'} / {','.join(e.split('/')[-1] for e in extra) or '-'}")
    print(f"{i:3s} {','.join(sorted(x.split('/')[-1] for x in t)) or '(none)':26s} | {out[0]:28s} | {out[1]:28s}  {label}")
new_misses = []
for (i, label, cmd), pm, pg in zip(C, rm, rg):
    t = truth(cmd); mm = t - {norm(x) for x in pm}; gm = t - {norm(x) for x in pg}
    if gm - mm: new_misses.append((i, sorted(gm - mm)))
print("\nmisses on merged that main did NOT have:", new_misses or "none")
print(f"\nTOTAL silent misses (dangerous): main {tot['main'][0]}, merged {tot['merged'][0]}   | extra paths (false refusals): main {tot['main'][1]}, merged {tot['merged'][1]}")
