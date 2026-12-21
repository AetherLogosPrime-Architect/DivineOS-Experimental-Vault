"""#887: break each new guard in a copy of the MERGED door; the PR's own new tests (9) must go red for each."""
import pathlib, shutil, subprocess, sys, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr887")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
base = (ROOT / "merged/src/divineos/core/full_suite_by_hand.py").read_text(encoding="utf-8")
M = [
 ("M0 NO CHANGE (control: all 9 must pass)", None, None),
 ("M1 inside-the-house test removed (cd src)", "    try:\n        here.relative_to(base)\n        return True\n    except ValueError:\n        pass\n", "    pass\n"),
 ("M2 checkout-of-the-house test removed (src/divineos)", '    return (here / "src" / "divineos").is_dir()', "    return False"),
 ("M3 a folder the door cannot see no longer counts as everything", "    if here == base or not here.exists():", "    if here == base:"),
 ("M4 an unrelated folder counts as the house again (old behavior)", "    if here is not None and _counts_as_the_house(here, base):", "    if here is not None:"),
 ("M5 a bare run in an unrelated folder is refused again", "        return here is None or here in roots", "        return True"),
 ("M6 a cd that could not be followed stops counting as everything", "        return here is None or here in roots", "        return here in roots"),
]
for name, old, new in M:
    d = ROOT / "mut_src"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "merged/src", d, ignore=shutil.ignore_patterns("__pycache__"))
    f = d / "divineos/core/full_suite_by_hand.py"
    if old:
        n = base.count(old)
        if n != 1: print(f"{name}: CANNOT APPLY ({n}x)"); continue
        f.write_text(base.replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", str(ROOT / "test_new.py"), "-q", "-p", "no:cacheprovider", "--no-header", "-x" if False else "-q"], capture_output=True, text=True, env=env, cwd=str(ROOT), timeout=300)
    last = [l for l in r.stdout.splitlines() if re.search(r"\d+ (passed|failed)", l)]
    failed = re.findall(r"^FAILED \S+::(\S+)", r.stdout, re.M)
    print(f"{name:72s} {last[-1].strip() if last else r.stdout[-120:]!s:34s} {'; '.join(x[5:45] for x in failed)[:90]}")
