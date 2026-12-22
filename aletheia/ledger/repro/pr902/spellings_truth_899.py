"""#902: which spellings of a night letter's name REALLY open the protected file on this Windows machine (truth), and does the check refuse them?
usage: python -X utf8 -B spellings_truth_899.py <src folder of the #899 head> (the folded #902 fix: night_letter.guard_reason)   (reads real files in a scratch folder; writes nothing but the one scratch file)"""
import sys, os, pathlib, tempfile, importlib.util, shutil
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core import night_letter as nl
class chk:
    @staticmethod
    def should_refuse(tool, path):
        return nl.guard_reason(tool, {"file_path": path}) is not None
d = pathlib.Path(tempfile.mkdtemp(prefix="nl_")); (d / "sub").mkdir()
name = "the-night-letter-to-andrew-2026-12-21.md"; real = d / name; real.write_text("REAL CONTENT\n", encoding="utf-8")
dp = str(d); ext = "\\\\?\\" + dp   # extended-length prefix: Win32 skips name normalisation, so trailing dots/spaces are LITERAL
spellings = [
 ("exact", f"{dp}\\{name}"), ("upper case", f"{dp}\\{name.upper()}"), ("forward slashes", f"{dp}/{name}"), ("dot-slash inside path", f"{dp}\\.\\{name}"),
 ("dotdot inside path", f"{dp}\\sub\\..\\{name}"), ("trailing dot", f"{dp}\\{name}."), ("trailing two dots", f"{dp}\\{name}.."), ("trailing space", f"{dp}\\{name} "),
 ("trailing dot+space", f"{dp}\\{name}. "), ("trailing space+dot", f"{dp}\\{name} ."), ("::$DATA stream", f"{dp}\\{name}::$DATA"),
 ("::$DATA then dot", f"{dp}\\{name}::$DATA."), ("trailing dot then ::$DATA", f"{dp}\\{name}.::$DATA"), (":$DATA (single colon)", f"{dp}\\{name}:$DATA"),
 ("named stream :x", f"{dp}\\{name}:x"), ("extended prefix", f"{ext}\\{name}"), ("extended prefix + trailing dot", f"{ext}\\{name}."),
 ("8.3 short name", None), ("with ~ in dir", f"{dp}\\sub\\..\\{name}"),
]
# 8.3 short name if the volume has them
try:
    import ctypes; buf = ctypes.create_unicode_buffer(300); n = ctypes.windll.kernel32.GetShortPathNameW(str(real), buf, 300)
    short = buf.value if n else None
except Exception: short = None
spellings = [(a, (short if a == "8.3 short name" else b)) for a, b in spellings]
rows = []; real_bytes = real.read_bytes()
for label, sp in spellings:
    if sp is None: rows.append((label, "n/a", "n/a", "volume has no short name")); continue
    try:
        with open(sp, "rb") as f: reaches = (f.read() == real_bytes)
    except OSError as e: reaches = False
    refused = chk.should_refuse("Write", sp)
    verdict = ("MISSED: opens the real file, check lets it through" if (reaches and not refused) else ("refused (right)" if (reaches and refused) else ("refused (spare: does not open it)" if refused else "allowed (right: does not open it)")))
    rows.append((label, "opens it" if reaches else "does not", "REFUSED" if refused else "allowed", verdict))
print(f"{'spelling':34s} {'truth':9s} {'check':8s} verdict")
for r in rows: print(f"{r[0]:34s} {r[1]:9s} {r[2]:8s} {r[3]}")
shutil.rmtree(d, ignore_errors=True)
