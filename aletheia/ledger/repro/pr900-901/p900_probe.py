import sys, tempfile, pathlib, os
from pathlib import Path
which, src = sys.argv[1], sys.argv[2]
sys.path.insert(0, src)
from divineos.core.council_required.push_choke import target_dir
T=Path(tempfile.mkdtemp(prefix="td-")); (T/"proj").mkdir()
other=T/"elsewhere"; other.mkdir()
d,rest=T.as_posix().split(":",1); gb=f"/{d.lower()}{rest}"
def show(label,res,want): print(f"[{which}] {label:62s} -> {'folder' if res and res.is_dir() else res!s:6.6}  {'OK' if (res==want) else 'DIFFERS from expected'}")
show("unquoted git-bash path, no space: cd /c/.../proj && git add", target_dir((),f"cd {gb}/proj && git add x",other), T/"proj")
show("unquoted windows path, no space",                         target_dir((),f"cd {(T/'proj').as_posix()} && git add x",other), T/"proj")
show("git -C <folder> unquoted",                                target_dir((),f"git -C {(T/'proj').as_posix()} add x",other), T/"proj")
(T/"proj"/"sub").mkdir(); show("edit of a NEW file inside an existing folder",       target_dir((str(T/'proj'/'sub'/'new.py'),),"",other), T/"proj"/"sub")
(T/"stray").write_text(""); (T/"stray dir").mkdir()
show("STRAY FILE in front of an unquoted spaced path (the bug)",  target_dir((),f"cd {(T/'stray dir').as_posix()} && git add x",other), None)
show("edit whose parent chain meets a file",                     target_dir((str(T/'stray'/'a'/'b.py'),),"",T), T)
