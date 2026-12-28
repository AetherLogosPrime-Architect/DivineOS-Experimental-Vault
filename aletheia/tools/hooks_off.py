"""Which hook registrations a head takes OFF, against where it left main.

Why: 2026-12-28 I signed four pull requests that switched off two safety checks none of their titles named. I had read the
code and run the tests; I never read what left the settings file. It judges nothing: a moved hook shows here too, and I say so.
Could not look is never "nothing was taken off": any git or parse failure raises.
"""
import json
import pathlib
import re
import subprocess

_SCRIPT = re.compile(r"[A-Za-z0-9_-]+\.(?:sh|py)\b")


def _show(repo, sha):
    run = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:.claude/settings.json"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode != 0:
        raise OSError(f"could not read settings at {sha}: {run.stderr.strip()[:160]}")
    return run.stdout


def registered(settings_text) -> set:
    """Every (event, script name) a settings file registers."""
    out = set()
    for event, groups in (json.loads(settings_text).get("hooks") or {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                out.update((event, name) for name in _SCRIPT.findall(hook.get("command", "")))
    return out


def removed(repo, sha, main="origin/main") -> list:
    base = subprocess.run(["git", "-C", str(repo), "merge-base", main, sha], capture_output=True, text=True)
    if base.returncode != 0:
        raise OSError(f"could not find where {sha} left {main}")
    old, new = registered(_show(repo, base.stdout.strip())), registered(_show(repo, sha))
    return sorted({name for _event, name in old - new})
