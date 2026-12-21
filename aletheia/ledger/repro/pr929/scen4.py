import sys; sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
from exp import *
from scen import base_repo, merge, PYTEST
def shim(*tools): return "".join(f"{t}() {{ return 127; }}; export -f {t}; " for t in tools)
def build(name, changed_init=True):
    # package pkg: __init__.py holds the code; a test imports pkg ; my side changes pkg/__init__.py so the test breaks
    r=base_repo(name,{"pytest.ini":PYTEST,"pkg/__init__.py":"def f():\n    return 1\n","other.py":"x = 1\n",
        "tests/test_pkg.py":"import pkg\n\n\ndef test_f():\n    assert pkg.f() == 1\n"})
    merge(r,{"other.py":"x = 2\n"},{"pkg/__init__.py":"def f():\n    return 2\n"})
    return r
def run(label,repo,prelude=""):
    rc,v,scope,runl,notes=guard("new",repo,prelude=prelude)
    print(f"{label:58s} exit {rc} {v:9s} | {runl or '(no tests run)'}" + (f" | {notes[0][14:90]}" if notes else ""))
print("A package's __init__.py changed on my side and breaks the test that imports the package. Correct answer: REFUSED.\n")
run("control: nothing hidden", build("ctl"))
for t in ["dirname","basename","rm","cygpath","sed","cut","tr","head","tail","wc","xargs","cat","uniq","tee","diff","git"]:
    run(f"tool hidden: {t}", build("sh_"+t), prelude=shim(t))
