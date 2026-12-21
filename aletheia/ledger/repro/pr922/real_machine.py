import sys, pathlib, os
src = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(src)); sys.dont_write_bytecode = True
import psutil, divineos.core.system_load_check as L
assert pathlib.Path(L.__file__).resolve().is_relative_to(src)
m = psutil.virtual_memory(); GB = 1024**3
print(f"this machine: total {m.total/GB:.1f} GB, free {m.available/GB:.1f} GB, cores {os.cpu_count()}")
print("pytest_parallel_flag ->", L.pytest_parallel_flag("probe"))
