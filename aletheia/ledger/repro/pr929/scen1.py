import sys; sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
from exp import *
from scen import base_repo, merge, PYTEST
# HOLE 1: how the importer search sees different import styles.
# My side changes pkg/lib.py so that app.run() breaks; main only touches app.py (so the OLD rule runs app's test).
for label,imp in [("A1 control: 'import pkg.lib as lib'","import pkg.lib as lib"),
                  ("A2 the common idiom: 'from pkg import lib'","from pkg import lib"),
                  ("A3 aliased: 'from pkg import lib as lib'","from pkg import lib as lib"),
                  ("A4 loaded by a string: importlib.import_module('pkg.lib')","import importlib\nlib = importlib.import_module('pkg.lib')")]:
    app=imp+"\n\n\ndef run():\n    return lib.f()\n"
    r=base_repo("imp",{"pytest.ini":PYTEST,"pkg/__init__.py":"","pkg/lib.py":"def f():\n    return 1\n","app.py":app,
        "tests/test_app.py":"import app\n\n\ndef test_run():\n    assert app.run() == 1\n"})
    merge(r,{"app.py":app+"# main touched this\n"},{"pkg/lib.py":"def f():\n    return 2\n"})
    report(f"HOLE 1 / {label}", r)
