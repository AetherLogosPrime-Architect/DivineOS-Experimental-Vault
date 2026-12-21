"""#922: how many workers does a run plan, on main and on the merged tree, for machines of different size?
usage: python -X utf8 -B sizing_probe.py <src> [env FAIR=value]   (prints a table; the module is imported fresh per process)"""
import sys, os, pathlib
src = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(src)); sys.dont_write_bytecode = True
import divineos.core.system_load_check as L
assert pathlib.Path(L.__file__).resolve().is_relative_to(src), L.__file__
GB = 1024**3
print("fraction =", getattr(L, "FAIR_SHARE_FRACTION", "(none: main has no ceiling)"), " worker guess = %.1f GB, reserve = %.0f GB" % (L.WORKER_MEMORY_BYTES / GB, L.RESERVE_BYTES / GB))
def plan(free_gb, total_gb, cpus):
    kw = {"total": int(total_gb * GB)} if "total" in L.flag_for_available.__code__.co_varnames else {}
    flag, reason = L.flag_for_available(int(free_gb * GB), cpus, "probe", **kw)
    return flag
rows = [(31, 31, 16), (20, 31, 16), (10, 31, 16), (6, 31, 16), (14, 16, 8), (8, 16, 8), (5, 8, 4), (4, 8, 4), (3.5, 8, 4), (2, 4, 4), (64, 64, 32), (50, 64, 32)]
print(f"{'free':>5s} {'total':>6s} {'cores':>5s}   plan   (two such runs need 2x(workers x 1.5 GB)+reserve; fits in total?)")
for free, total, cpus in rows:
    f = plan(free, total, cpus)
    n = None
    if f and f.startswith("-n "):
        w = f[3:]; n = cpus if w == "auto" else int(w)
    fits = "" if n is None else ("fits" if 2 * n * 1.5 + 3 <= total else "DOES NOT FIT")
    print(f"{free:5.1f} {total:6.0f} {cpus:5d}   {str(f):9s} {fits}")
