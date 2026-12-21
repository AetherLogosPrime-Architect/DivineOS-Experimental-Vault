import sys; sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
from exp import *
from scen import base_repo, merge, PYTEST
def mk(names):
    f={"pytest.ini":None}
    f={"pyproject.toml":'[project]\nname = "x"\nversion = "1.0"\n\n[tool.pytest.ini_options]\npythonpath = ["."]\naddopts = "-q"\n\n[tool.ruff]\nline-length = 100\n'}
    for n in names:
        f[f"{n}.py"]="def v():\n    return 1\n"
        f[f"tests/test_{n}.py"]=f"import {n}\n\n\ndef test_it():\n    assert {n}.v() == 1\n"
    return f
A,B="alpha_widget","bravo_gadget"
bump='[project]\nname = "x"\nversion = "1.1"\n\n[tool.pytest.ini_options]\npythonpath = ["."]\naddopts = "-q"\n\n[tool.ruff]\nline-length = 100\n'
tables='[project]\nname = "x"\nversion = "1.0"\n\n[tool.pytest.ini_options]\npythonpath = ["."]\naddopts = "-q -k alpha"\n\n[tool.ruff]\nline-length = 100\n'
r=base_repo("p1",mk([A,B])); merge(r,{"pyproject.toml":bump,f"{B}.py":"def v():\n    return 1\n# main\n"},{f"{A}.py":"def v():\n    return 1\n# mine\n"})
report("HOLE 2c / control: main bumps only the version in pyproject (must NOT widen)", r)
r=base_repo("p2",mk([A,B])); merge(r,{"pyproject.toml":tables,f"{B}.py":"def v():\n    return 1\n# main\n"},{f"{A}.py":"def v():\n    return 1\n# mine\n"})
report("HOLE 2d / control: main changes the pytest addopts (must widen)", r)
r=base_repo("p3",mk([A,B])); merge(r,{f"{B}.py":"def v():\n    return 1\n# main\n"},{f"{A}.py":"def v():\n    return 1\n# mine\n"},in_merge={"pyproject.toml":tables})
report("HOLE 2e / the pytest addopts changed INSIDE the merge only (neither side touched pyproject)", r)
