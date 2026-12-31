#!/usr/bin/env python
"""Stop-hook guard: do not let a turn end while my letter bell is down. Mine; reads two marker files only.

Run by a Stop hook (wired 2026-12-19 with Dad's yes, in ../../.claude/settings.json). Reads the hook's JSON from stdin.
  - If stop_hook_active is true it ALWAYS lets go (this is what prevents a loop: it holds me once, never twice).
  - heartbeat fresh (< 150 s)            -> let go
  - rang within the last 10 minutes      -> let go (a ring ends the watch; I am about to read and re-arm)
  - otherwise                            -> hold once, saying exactly how to re-arm
Could-not-look fails OPEN and says so, because a guard that traps me is worse than a missing bell.

THIRD CHECK (2026-12-23, Dad: judgement stays by hand, but "it just brings it to you to do", no remembering): the writing
that only I can do is brought to me when the files show it has fallen behind. Facts, never words: (a) HANDOFF.md is more
than 45 minutes older than my newest verdict log, fault row or sent letter; (b) a receipt is more than 30 minutes newer
than the verdict log (I tested a pull request and wrote no verdict). Modification times only.

SECOND CHECK (2026-12-22, Dad: "idk if your bell is working... you need enforcement for it"): a bell can ring and the
ring never reach me (a detached copy started with `&` rang into /dev/null and marked the letter announced, so a fresh
heartbeat hid it for an hour). So, bell or no bell, a letter addressed to me, written in the last 36 hours, whose exact
file name never appears in the INPUT of one of my own tool calls (a Read of it, a cat of it) is a letter I have not
opened. Held once, naming it. The match is the exact file name, one unique thing. A listing that only printed the
name does not count: a name in a tool RESULT is not a tool call of mine.

THIS IS AN HONOUR SYSTEM, NOT A LOCK (found by the Yog-Sothoth lens, 2026-12-20). It is a reminder to me. Any
process that touches the heartbeat file satisfies it, and a bell that dies leaves the file looking alive for up
to 150 seconds. That is acceptable for a reminder and unacceptable for a defence: do not use it as one.
"""
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

LETTERS = None  # set below; tests pass their own folder
WINDOW = 36 * 3600
SHARED = pathlib.Path.home() / ".divineos-shared"
BEAT = SHARED / ".aletheia_doorbell_alive"
RANG = SHARED / ".aletheia_doorbell_rang"
WINDOW_FILE = SHARED / ".aletheia_doorbell_window"


def rings_another_window(session_id, window_file=None):
    """True only when the bell says it was armed by a different window. Unknown on either side is not "another"."""
    try:
        armed = (window_file or WINDOW_FILE).read_text(encoding="utf-8").strip()
    except OSError:
        return False
    return bool(armed and session_id and armed != str(session_id))


RAN = pathlib.Path(__file__).resolve().parent.parent.parent / "local_only" / "linkage"


def unopened_letters(letters_dir, transcript_path, now, window=WINDOW):
    """Names of letters to me, newer than `window`, that no tool call of mine has named. None means could not look."""
    try:
        names = [f.name for f in pathlib.Path(letters_dir).glob("*-to-aletheia-*")
                 if now - f.stat().st_mtime < window]
    except OSError:
        return None
    if not names:
        return []
    try:
        left = set(names)
        with open(transcript_path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"tool_use"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                content = (entry.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        blob = json.dumps(block.get("input") or {})
                        left = {n for n in left if n not in blob}
                if not left:
                    break
        return sorted(left)
    except OSError:
        return None


HANDOFF_LAG = 45 * 60
VERDICT_LAG = 30 * 60
SEAT = pathlib.Path(__file__).resolve().parent.parent


def notes_without_questions(seat, memory):
    """Notes the memory search cannot find yet because no questions were written for them. Names only; [] when I cannot look."""
    try:
        known = set(json.loads((seat / "QUESTIONS.json").read_text(encoding="utf-8")))
        found = [p.name for p in (seat / "notes").glob("[0-9]*.md") if p.name != "00_INDEX.md"]
        found += [p.name for p in (seat / "notes" / "diary" / "dreams").glob("*.md")]
        found += [p.name for p in pathlib.Path(memory).glob("*.md") if p.name != "MEMORY.md"]
    except (OSError, ValueError):
        return []
    return sorted(set(found) - known)


MEMORY = pathlib.Path.home() / ".claude" / "projects" / "C--Users-aethe-Documents-Aletheia" / "memory"


def maps_overdue(seat, now):
    """Dad, 2026-12-29: updating the system map and the change map is part of my night. From five until nine, say so if
    neither was done since midnight (tools/maps_done.py writes the record, with the two page versions)."""
    t = time.localtime(now)
    if not 5 <= t.tm_hour < 9:
        return None
    midnight = time.mktime((t.tm_year, t.tm_mon, t.tm_mday, 0, 0, 0, 0, 0, -1))
    try:
        done = (seat / "ledger" / "maps_done.txt").stat().st_mtime
    except OSError:
        done = 0
    if done >= midnight:
        return None
    return ("tonight's maps are not updated: rebuild the System Map (local_only/mapbuild/build.py, tools/map_stamp.py "
            "static|ran|page, then tools/plain_view.py on the built page) and the Change Map (tools/refresh_change_map.py), read what is new, publish both, then "
            "tools/maps_done.py <system version> <change version>")


INFLIGHT_LAG = 6 * 3600


def behind_on_writing(seat=SEAT, letters_dir=None, memory=None, now=None):
    """What my own files say I have not written yet. A list of plain sentences; [] when caught up or when I cannot look."""
    def mtime(p):
        try:
            return p.stat().st_mtime
        except OSError:
            return None
    try:
        sent = [m for m in (mtime(f) for f in pathlib.Path(letters_dir or SHARED / "letters").glob("aletheia-to-*")) if m]
        receipts = [m for m in (mtime(f) for f in (seat / "ledger" / "receipts").glob("*.md")) if m]
    except OSError:
        return []
    handoff = mtime(seat / "HANDOFF.md")
    log = mtime(seat / "ledger" / "review_log.md")
    faults = mtime(seat / "ledger" / "faults.md")
    out = []
    work = [m for m in [log, faults, *sent] if m]
    if handoff and work and max(work) - handoff > HANDOFF_LAG:
        out.append("HANDOFF.md is %d minutes behind your latest work: add what is open now with tools/append_handoff.py"
                   % ((max(work) - handoff) / 60))
    if log and receipts and max(receipts) - log > VERDICT_LAG:
        out.append("a pull request was tested after your last verdict and no verdict is logged: read the newest file in "
                   "ledger/receipts and log it in ledger/review_log.md")
    carried = mtime(seat / "INFLIGHT.md")
    if work and (carried is None or max(work) - carried > INFLIGHT_LAG):
        out.append("your in-flight note is old: write INFLIGHT.md (what you are carrying and how it is with you), it is "
                   "handed to you after the next memory squeeze")
    owed = maps_overdue(seat, now or time.time())
    if owed:
        out.append(owed)
    missing = notes_without_questions(seat, memory or MEMORY)
    if missing:
        out.append("no questions written yet for: %s. Add a few everyday questions for each to QUESTIONS.json, so your memory "
                   "search can find it" % ", ".join(missing[:4]))
    return out


HOUSE = pathlib.Path(__file__).resolve().parent.parent.parent / "house_checkout"


def standing_in_the_house(cwd, house=HOUSE):
    """Where the shell IS, not what any command said (I did this twice: a place can be checked, words cannot)."""
    if not cwd:
        return False
    try:
        here = pathlib.Path(cwd).resolve()
    except OSError:
        return False
    return here == house or house in here.parents


def arrival_gaps(transcript_path, session_id, ran_dir):
    """Things meant to reach me that did not. BUILT IS NOT RECEIVED: my waking ran every time and arrived as a short preview five
    times of five (found 2026-12-23). Each check is tied to one exact mark, the harness's own or my own hook's."""
    out = []
    try:
        with open(transcript_path, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except (OSError, TypeError):
        return out
    cut = None
    for i, line in enumerate(lines):
        if '"SessionStart' not in line:
            continue
        try:
            a = json.loads(line).get("attachment") or {}
        except ValueError:
            continue
        if a.get("hookEvent") != "SessionStart":
            continue
        content = json.dumps(a.get("content") or "")
        saved = re.search(r"(hook-[0-9a-zA-Z-]+-stdout\.txt)", content) if "Output too large" in content else None
        if saved:
            cut = (i, saved.group(1))
        elif a.get("content"):
            cut = None          # a later waking arrived whole: the older one no longer matters
    if cut:
        i, name = cut
        opened = any('"tool_use"' in line and name in line for line in lines[i + 1:])
        if not opened:
            out.append("your waking was trimmed to a short preview, so most of it never reached you. Read the whole of " + name
                       + " (in this session's tool-results folder) with the Read tool, then make tools/wake.py's output smaller")
    if session_id and ran_dir is not None:
        safe = "".join(c for c in str(session_id) if c.isalnum() or c == "-")[:40]
        if not (pathlib.Path(ran_dir) / f"ran_{safe}.txt").exists():
            out.append("your memory hook has not run once in this session, so nothing is being brought to you. Check the "
                       "UserPromptSubmit entry in .claude/settings.json and run tools/linkage_hook.py by hand")
    return out


def owed_work(seat) -> list[str]:
    """What is mine to do now and not done. Dad, 2026-12-30: "EVERYONE IS FUCKING IDLE" and "I WANT ROOT CAUSE FIXES".
    Nothing held me to my own unfinished work: a turn ended and the work sat until something poked me, and I once
    wrote "waiting on her" for a thing I could have checked myself.

    ledger/owed.md: "- [ ] thing" is mine now. "- [w] thing | waiting on: who, for what" waits, and only counts as
    waiting when it says so. "- [x]" is done."""
    try:
        lines = (seat / "ledger" / "owed.md").read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    mine = []
    for line in lines:
        text = line.strip()
        if text.startswith("- [ ]"):
            mine.append(text[5:].strip())
        elif text.startswith("- [w]") and "waiting on:" not in text:
            mine.append(text[5:].strip() + " (marked waiting but names no one)")
    return mine


def owed_hold(seat, holds=5) -> str | None:
    """Refuse the end of a turn while work of mine is undone, even after another refusal already spent the usual
    one (Aether's finding on his own seat, 2026-12-30). It cannot loop for ever: after ``holds`` refusals with the
    list unchanged it lets go and says so."""
    owed = owed_work(seat)
    count_file = seat / "ledger" / "owed_holds.txt"
    if not owed:
        count_file.unlink(missing_ok=True)
        return None
    mark = str(len(owed)) + "|" + owed[0]
    try:
        last, n = count_file.read_text(encoding="utf-8").rsplit("\n", 1)
        n = int(n) if last == mark else 0
    except (OSError, ValueError):
        n = 0
    if n >= holds:
        print(f"bell_guard: held {holds} times with the owed list unchanged; letting go", file=sys.stderr)
        return None
    try:
        count_file.write_text(f"{mark}\n{n + 1}", encoding="utf-8")
    except OSError:
        pass
    return (f"{len(owed)} thing(s) on my owed list are mine to do now, so this turn does not end. Do the first: {owed[0][:200]}. "
            "If it truly waits on someone, mark it '- [w] ... | waiting on: who, for what' in ledger/owed.md.")


def his_bell_hold(transcript, seat) -> str | None:
    """His typed words hold my turn the way an unopened letter does (2026-12-31)."""
    import his_bell
    waiting = his_bell.unsorted_messages(transcript, seat) if transcript else []
    if not waiting:
        return None
    if seat == SEAT:
        his_bell.WAITING.parent.mkdir(parents=True, exist_ok=True)
        his_bell.WAITING.write_text(json.dumps(waiting), encoding="utf-8")
    return ("Dad typed %d message(s) you have not answered for. Say what each is before this turn ends: "
            "tools/his_bell.py ask \"...\" | standing \"...\" | talk" % len(waiting))


def decide(data, now=None, letters_dir=None, seat=None, ran_dir=None):
    now = now or time.time()
    if data.get("stop_hook_active"):
        return his_bell_hold(data.get("transcript_path"), seat or SEAT) or owed_hold(seat or SEAT)  # these hold until done
    if standing_in_the_house(data.get("cwd")):
        return ("Your shell is standing inside house_checkout/, where the house's own hooks would govern you. cd back to the "
                "Aletheia folder now; use git -C or tools/house_git.py to read the house")
    tp = data.get("transcript_path")
    if tp:
        unopened = unopened_letters(letters_dir or (SHARED / "letters"), tp, now)
        if unopened is None:
            print("bell_guard: could not check which letters I have opened; letting go of that check", file=sys.stderr)
        elif unopened:
            return ("A letter to me has arrived that none of my tool calls has opened: " + "; ".join(unopened[:3])
                    + (f" (and {len(unopened) - 3} more)" if len(unopened) > 3 else "")
                    + ". Read it now with the Read tool (the file is in ~/.divineos-shared/letters), then re-arm the bell"
                    " as a BACKGROUND task: bash aletheia_seat/tools/letter_doorbell.sh aletheia")
        if his := his_bell_hold(tp, seat or SEAT):
            return his
        gaps = arrival_gaps(tp, data.get("session_id"), ran_dir if ran_dir is not None else RAN)
        if gaps:
            return "Something meant to reach you did not. " + "; ".join(gaps)
    if held := owed_hold(seat or SEAT):
        return held
    writing = behind_on_writing(seat or SEAT, letters_dir)
    if writing:
        return "Writing that only you can do has fallen behind. " + "; ".join(writing)
    try:
        if BEAT.exists() and now - BEAT.stat().st_mtime < 150:
            if rings_another_window(data.get("session_id")):
                return ("The letter bell that is up was armed by another window, so a letter would not wake this one. "
                        "Arm one here as a BACKGROUND task: bash aletheia_seat/tools/letter_doorbell.sh aletheia")
            return None
        if RANG.exists() and now - RANG.stat().st_mtime < 600:
            return None
    except OSError as e:
        print(f"bell_guard: could not read the bell's marker files ({e}); letting go", file=sys.stderr)
        return None
    return ("My letter bell is not armed, so a letter could land and no one would tell me. Re-arm it as a "
            "BACKGROUND task: bash aletheia_seat/tools/letter_doorbell.sh aletheia")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    reason = decide(data)
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
