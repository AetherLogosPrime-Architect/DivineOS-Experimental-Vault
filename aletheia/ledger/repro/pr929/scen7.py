import sys; sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
from exp import *
from scen import base_repo, merge, PYTEST
def build(name, extra_importer):
    files={"pytest.ini":PYTEST,"pkg/__init__.py":"from .lib import f\n","pkg/lib.py":"def f():\n    return 1\n",
        "app.py":"from pkg import f\n\n\ndef run():\n    return f()\n","tests/test_app.py":"import app\n\n\ndef test_run():\n    assert app.run() == 1\n"}
    if extra_importer: files["zz_other.py"]="from pkg import lib\n"
    r=base_repo(name,files)
    merge(r,{"app.py":"from pkg import f\n\n\ndef run():\n    # main touched this\n    return f()\n"},{"pkg/lib.py":"def f():\n    return 2\n"})
    return r
for label,extra in (("Aria's scenario as written (pkg/__init__.py is the ONLY importer of lib)",False),
                    ("same, plus one more file that imports lib and sorts after the init (zz_other.py)",True)):
    rc,v,scope,run,notes=guard("new",build("s7"+str(extra),extra))
    print(f"{label:84s} -> exit {rc} {v:9s} | {run or '(no tests run)'}")
