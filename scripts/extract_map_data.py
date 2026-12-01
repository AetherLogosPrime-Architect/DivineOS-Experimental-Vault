"""Read the two maps' data into files the substrate can search and brief from.

Dad 2026-11-10: both maps must be linked directly into my memory and my briefing. Their data lives only
inside two artifact pages, so nothing in the substrate could read it. This is the one writer of the two
files (``system_map.json`` and ``change_map.json`` in the shared maps folder), so they cannot drift from
the pages by hand.

    python scripts/extract_map_data.py system <saved_system_map_page.html> [out.json]
    python scripts/extract_map_data.py change [out.json]      # refreshes from GitHub's own state

The System Map's counts are the page's own (taken on the date the page says); this does not recount.
The Change Map refresh keeps every written explanation, updates status and dates from GitHub, and adds
new changes with their titles only, saying so.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_DIR = Path(os.environ.get("DIVINEOS_MAPS_DIR") or Path.home() / ".divineos-shared" / "maps")


def _const(page: str, name: str):
    marker = f"const {name} = "
    i = page.find(marker)
    if i < 0:
        raise ValueError(f"the page has no {name} data; this is not a System Map page")
    obj, _ = json.JSONDecoder().raw_decode(page[i + len(marker) :])
    return obj


def parse_system_page(page: str) -> dict:
    """The System Map page's own data: its families, findings, date and stated limits."""
    data = _const(page, "DATA")
    fams = _const(page, "FAMS")
    if not fams:
        raise ValueError("the page's FAMS data is empty; refusing to write an empty map")
    findings = [
        {"title": f["title"], "text": re.sub(r"<[^>]+>", "", f["text"]).strip()}
        for f in _const(page, "FINDINGS")
    ]
    return {
        "as_of": _const(page, "ASOF"),
        "source": "the System Map artifact page",
        "limits": data.get("limits", ""),
        "window": data.get("window", ""),
        "ci": data.get("ci", ""),
        "families": fams,
        "findings": findings,
    }


def _day(s: str | None) -> str:
    return (s or "")[:10]


def refresh_change_map(old: dict, live: list[dict], today: str) -> dict:
    """Status and dates from GitHub; written explanations kept; new changes get titles only."""
    by_n = {p["n"]: dict(p) for p in old.get("prs", [])}
    for g in live:
        n = g["number"]
        if n in by_n:
            p = by_n[n]
            p["s"], p["m"], p["x"] = g["state"], _day(g.get("mergedAt")), _day(g.get("closedAt"))
        else:
            by_n[n] = {
                "n": n,
                "t": g["title"],
                "s": g["state"],
                "c": _day(g.get("createdAt")),
                "m": _day(g.get("mergedAt")),
                "x": _day(g.get("closedAt")) or _day(g.get("createdAt")),
                "k": "new",
                "is": "Added after the last hand-written update of this map",
                "did": "Its plain-words explanation has not been written yet; the title is the only description.",
            }
    return {
        "as_of": today,
        "source": "GitHub's own state; explanations as last written by hand",
        "prs": sorted(by_n.values(), key=lambda p: p["n"]),
    }


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[1] == "system":
        out = Path(argv[3]) if len(argv) > 3 else DEFAULT_DIR / "system_map.json"
        data = parse_system_page(Path(argv[2]).read_text(encoding="utf-8"))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data), encoding="utf-8")
        parts = sum(len(sy["members"]) for f in data["families"] for sy in f["systems"])
        print(
            f"system map: {len(data['families'])} families, {parts} parts, as of {data['as_of']} -> {out}"
        )
        return 0
    if len(argv) >= 2 and argv[1] == "change":
        import datetime

        out = Path(argv[2]) if len(argv) > 2 else DEFAULT_DIR / "change_map.json"
        old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"prs": []}
        raw = subprocess.run(
            [
                "gh",
                "pr",
                "list",
                "--state",
                "all",
                "--limit",
                "3000",
                "--json",
                "number,title,state,createdAt,mergedAt,closedAt,isDraft",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        data = refresh_change_map(old, json.loads(raw), datetime.date.today().isoformat())
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data), encoding="utf-8")
        print(f"change map: {len(data['prs'])} changes, as of {data['as_of']} -> {out}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
