"""Watch for console windows appearing on his screen and write down what opened them (his ask #8, 12-16).

Looks only. Ends when it has caught one (so the task notice brings me back), or after --hours."""
import ctypes, subprocess, sys, time, pathlib, datetime
from ctypes import wintypes

LOG = pathlib.Path(__file__).resolve().parents[2] / "local_only" / "popups.log"
u = ctypes.windll.user32


def consoles():
    found = {}

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        if u.IsWindowVisible(h):
            cls = ctypes.create_unicode_buffer(64)
            u.GetClassNameW(h, cls, 64)
            if cls.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS"):
                title = ctypes.create_unicode_buffer(200)
                u.GetWindowTextW(h, title, 200)
                pid = wintypes.DWORD()
                u.GetWindowThreadProcessId(h, ctypes.byref(pid))
                found[h] = (pid.value, title.value)
        return True

    u.EnumWindows(cb, 0)
    return found


QUERY = ("$since=(Get-Date).AddSeconds(-6); $all=Get-CimInstance Win32_Process; $by=@{}; $all|%{$by[[int]$_.ProcessId]=$_}; "
         "$all|?{$_.CreationDate -gt $since -and $_.Name -ne 'powershell.exe'}|%{$p=$by[[int]$_.ParentProcessId]; "
         "'{0} {1} :: {2} <= parent {3} :: {4}' -f $_.ProcessId,$_.Name,$_.CommandLine,$p.Name,$p.CommandLine}")


def main(argv):
    hours = float(argv[argv.index("--hours") + 1]) if "--hours" in argv else 10
    end = time.time() + hours * 3600
    seen = set(consoles())
    while time.time() < end:
        time.sleep(0.4)
        now = consoles()
        new = [h for h in now if h not in seen]
        seen |= set(now)
        if not new:
            continue
        r = subprocess.run(["powershell", "-NoProfile", "-Command", QUERY], capture_output=True, text=True,
                           errors="replace", creationflags=subprocess.CREATE_NO_WINDOW, timeout=60)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(f"=== {datetime.datetime.now():%m-%d %H:%M:%S} window(s): {[now[h] for h in new]}\n{r.stdout[:4000]}\n")
        print("CAUGHT one; see local_only/popups.log")
        return 0
    print("no window appeared while watching")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
