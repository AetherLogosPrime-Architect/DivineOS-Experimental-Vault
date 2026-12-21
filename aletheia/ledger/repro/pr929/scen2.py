import sys; sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
from exp import *
from scen import base_repo, merge, PYTEST  # noqa
def mk(names):
    f={"pytest.ini":PYTEST,"tests/conftest.py":"# shared setup\n"}
    for n in names:
        f[f"{n}.py"]="def v():\n    return 1\n"
        f[f"tests/test_{n}.py"]=f"import {n}\n\n\ndef test_it():\n    assert {n}.v() == 1\n"
    return f
A,B,C="alpha_widget","bravo_gadget","charlie_sprocket"
conf="import pytest\n\n\n@pytest.fixture(autouse=True)\ndef _boom(request):\n    assert 'bravo_gadget' not in request.node.nodeid, 'shared setup now breaks bravo'\n"
# HOLE 2a
r=base_repo("c1",mk([A,B]))
merge(r,{f"{B}.py":"def v():\n    return 1\n# main touched this\n"},{f"{A}.py":"def v():\n    return 1\n# mine\n"},in_merge={"tests/conftest.py":conf})
report("HOLE 2a / conftest.py edited INSIDE the merge (no side touched it); it breaks only bravo's test", r)
# control: the other side changes conftest
r=base_repo("c2",mk([A,B]))
merge(r,{"tests/conftest.py":conf,f"{B}.py":"def v():\n    return 1\n# main\n"},{f"{A}.py":"def v():\n    return 1\n# mine\n"})
report("HOLE 2b / control: the OTHER side changes conftest.py (the case the script handles)", r)
# HOLE 3
r=base_repo("cm",mk([A,B,C]))
merge(r,{f"{B}.py":"def v():\n    return 1\n# main\n"},{f"{A}.py":"def v():\n    return 1\n# mine\n"},in_merge={f"{C}.py":"def v():\n    return 2\n"})
report("HOLE 3a / hand-edit INSIDE the merge breaks charlie's test (comm present)", r)
shim='comm() { echo "bash: comm: command not found" >&2; return 127; }; export -f comm; '
report("HOLE 3b / the SAME merge with `comm` unavailable", r, prelude=shim)
