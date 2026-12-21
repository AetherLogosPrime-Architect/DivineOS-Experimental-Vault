"""#904: which folder does push_cwd() name for a push command that uses a shell variable? Real git trees; main vs merged.
usage: python -X utf8 -B var_probe.py <src folder>.  'REAL' = the folder a real bash would use, measured by running the same
command's variable logic in bash (echo), so the expectation is not my guess."""
import sys, pathlib, tempfile, subprocess, os
src = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(src)); sys.dont_write_bytecode = True
import divineos.core.push_detection as pd
assert pathlib.Path(pd.__file__).resolve().is_relative_to(src), pd.__file__
root = pathlib.Path(tempfile.mkdtemp(prefix="var_"))
def tree(name):
    p = root / name; p.mkdir(); subprocess.run(["git", "init", "-q", str(p)], check=True); return p.as_posix()
A, B = tree("treeA"), tree("treeB")
BASH = r"C:\Program Files\Git\bin\bash.exe"
def real(cmd_with_echo):
    """what the real shell does: run the command's variable logic with the push replaced by an echo of the -C / cd target"""
    r = subprocess.run([BASH, "-c", cmd_with_echo], capture_output=True, text=True, timeout=30)
    return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "<empty>"
rows = [
 ("1 plain assign then use",                 f'W="{A}"; git -C "$W" push -q v x',                      f'W="{A}"; echo "$W"'),
 ("2 prefix assignment, same command (shell expands $W BEFORE the assignment: it is NOT {A})", f'W="{B}"; W="{A}" git -C "$W" push -q v x', f'W="{B}"; W="{A}" echo "$W"'),
 ("3 assigned inside a subshell, used after it (gone after the bracket)", f'(W="{A}"); W="{B}"; git -C "$W" push -q v x', f'(W="{A}"); W="{B}"; echo "$W"'),
 ("4 subshell assign only, used outside: variable is UNSET", f'(W="{A}"); git -C "$W" push -q v x',        f'(W="{A}"); echo "[${{W-UNSET}}]"'),
 ("5 assigned then unset",                   f'W="{A}"; unset W; git -C "$W" push -q v x',            f'W="{A}"; unset W; echo "[${{W-UNSET}}]"'),
 ("6 assigned after an || (may not have run)", f'W="{B}"; false || W="{A}"; git -C "$W" push -q v x', f'W="{B}"; false || W="{A}"; echo "$W"'),
 ("7 assigned from another variable",        f'X="{A}"; W="$X"; git -C "$W" push -q v x',             f'X="{A}"; W="$X"; echo "$W"'),
 ("8 command substitution",                  f'W="$(echo {A})"; git -C "$W" push -q v x',            f'W="$(echo {A})"; echo "$W"'),
 ("9 assign in a function body, called later", f'f() {{ W="{A}"; }}; W="{B}"; f; git -C "$W" push -q v x', f'f() {{ W="{A}"; }}; W="{B}"; f; echo "$W"'),
 ("10 assigned in an if that did not run",   f'W="{B}"; if false; then W="{A}"; fi; git -C "$W" push -q v x', f'W="{B}"; if false; then W="{A}"; fi; echo "$W"'),
]
for name, cmd, shell_cmd in rows:
    got = pd.push_cwd(cmd, windows=False); want = real(shell_cmd)
    label = {A: "treeA", B: "treeB", None: "None(unread)"}.get(got, str(got)); wl = {A: "treeA", B: "treeB"}.get(want, want)
    flag = ""
    if got is not None and got != want: flag = "   <-- CONFIDENTLY WRONG: names a folder the shell would not use"
    print(f"{label:13s} real shell: {wl:13s} {name[:78]}{flag}")
