#!/usr/bin/env python
"""UserPromptSubmit hook on my seat (Dad's yes, 2026-12-23): bring ONE sentence from my own notes, or nothing.

Reads the hook's JSON from stdin, asks the warm helper on 127.0.0.1, and prints at most one short block, which the harness adds to what I see.
- Very short messages and machine notices are not searched (the harness's own unique tags, not words of anyone's).
- A note sentence or a pinned memory is shown once, and not again until the memory is next squeezed (wake.py
  starts the page afresh).
- If the helper is down it is started, and I am TOLD that nothing was looked up: silence must not read as "nothing to remember" (Aether).
- Any failure prints one line and exits 0: a memory aid must never stop a message.
"""
import hashlib
import json
import os
import pathlib
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import linkage_mark  # noqa: E402

SEAT = pathlib.Path(__file__).resolve().parent.parent
STATE = SEAT.parent / "local_only" / "linkage"
PORT = int(os.environ.get("ALETHEIA_LINKAGE_PORT", "8777"))
PYTHON = SEAT.parent / "house_checkout" / "venv" / "Scripts" / "python.exe"
SHORT = 12
MACHINE_OPENERS = ("<task-notification>", "<system-reminder>", "[SYSTEM NOTIFICATION", "<agent-message", "<local-command")


def worth_searching(prompt):
    text = (prompt or "").strip()
    return len(text) >= SHORT and not text.startswith(MACHINE_OPENERS)


def ask(message, secret, port=PORT, timeout=10.0):
    """The helper's answer: the hit dict or None. Raises OSError/ValueError when it cannot be asked."""
    req = urllib.request.Request(f"http://127.0.0.1:{port}/", data=json.dumps({"message": message}).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "X-Seat-Secret": secret})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = json.loads(r.read().decode("utf-8"))
    if body.get("pins"):
        return {**(body.get("hit") or {}), "pins": body["pins"]}
    return body.get("hit")


def key_of(hit):
    return hashlib.sha256(f"{hit['note']}|{hit['sentence']}".encode("utf-8")).hexdigest()[:16]


def already_shown(session, hit, state=STATE):
    """True if this exact sentence was shown this session; records it if not."""
    key = key_of(hit)
    if key in linkage_mark.load()["muted"]:
        return True      # marked wrong once: it does not come again, in any session
    f = _page(session, state)
    seen = f.read_text(encoding="utf-8").split() if f.exists() else []
    if key in seen:
        return True
    state.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8") as fh:
        fh.write(key + "\n")
    recent = state / "last_shown.json"
    try:
        shown = json.loads(recent.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        shown = []
    recent.write_text(json.dumps((shown + [{"key": key, "note": hit["note"]}])[-8:]), encoding="utf-8")
    return False


def _page(session, state):
    return state / f"shown_{''.join(c for c in str(session) if c.isalnum() or c == '-')[:40]}.txt"


def new_pins(session, pins, state=STATE):
    """The pins not yet on the page since the last squeeze; records them.

    Dad, 2026-01-01: "you only need one page per compaction per event.. the page should pop once, first after
    compaction, then not again til next compaction.. otherwise its just filling it with spam".
    """
    f = _page(session, state)
    seen = f.read_text(encoding="utf-8").split() if f.exists() else []
    fresh = [(name, says) for name, says in pins if f"pin:{name}" not in seen]
    if fresh:
        state.mkdir(parents=True, exist_ok=True)
        with f.open("a", encoding="utf-8") as fh:
            fh.write("".join(f"pin:{name}\n" for name, _ in fresh))
    return fresh


def fresh_page(session, delivered, state=STATE):
    """The memory was just squeezed (or begun): forget what was shown, keep only what the wake page delivers now."""
    state.mkdir(parents=True, exist_ok=True)
    _page(session, state).write_text("".join(f"pin:{name}\n" for name in delivered), encoding="utf-8")


def start_helper():
    """Start the helper so it outlives this hook. It loads for a few seconds, then answers."""
    # Not DETACHED_PROCESS: the venv python is a launcher, and its child then opens a black window on his screen
    # (measured 2026-12-30: one window that way, none this way).
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "helper.log", "a", encoding="utf-8") as log:
        subprocess.Popen([str(PYTHON), "-X", "utf8", "-B", str(SEAT / "tools" / "linkage_server.py")],
                         stdin=subprocess.DEVNULL, stdout=log, stderr=log, creationflags=flags, close_fds=True)


def listening(port=PORT):
    """Is something holding the helper's door? A quick knock; a helper still loading its models counts as awake."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def ensure_helper(port=PORT, start_fn=start_helper):
    """Wake the helper BEFORE a message needs it (cold start is 11-15 s, too slow to do while one waits). Returns a line for me.

    2026-12-23: it had napped after two idle hours and Dad's next message got no lookup.
    """
    if listening(port):
        return "[  OK  ] memory-helper: awake"
    try:
        start_fn()
    except OSError as exc:
        return f"[ FAILED ] memory-helper: asleep and could not be started ({exc})"
    return "[  OK  ] memory-helper: was asleep, started now (ready in about 15 s)"


def last_said(path, keep=600):
    """The end of my own last reply, read from the harness's record. '' when it cannot be read."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 300_000))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError):
        return ""
    for line in reversed(lines):
        try:
            d = json.loads(line)
            if d.get("type") != "assistant" or d.get("isSidechain"):
                continue
            text = " ".join(x.get("text", "") for x in d["message"]["content"] if isinstance(x, dict) and x.get("type") == "text").strip()
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if text:
            return text[-keep:]
    return ""


def set_off_by_me(data, ask_fn, secret, state, already_said=()):
    """What my own last reply calls up (Dad asked that memories come from my words as well as his). Lines, or []."""
    mine = last_said(data.get("transcript_path"))
    if len(mine) < SHORT:
        return []
    try:
        hit = ask_fn(mine, secret)
    except (OSError, ValueError):
        return []   # the search on his message is the one that reports a helper that is down
    if not hit:
        return []
    pins = new_pins(data.get("session_id", "none"), [(n, t) for n, t in hit.get("pins", []) if n not in already_said], state)
    out = [f"Nailed in place ({name}), set off by your own last reply: {says}" for name, says in pins]
    if "note" in hit and not already_shown(data.get("session_id", "none"), hit, state):
        out.append("Set off by your own last reply. " + render(hit))
    return out


def render(hit):
    return (f"From your own notes, maybe relevant ({hit['note']}, changed {hit['day']}): \"{hit['sentence']}\""
            f" [mark it: linkage_mark.py right|wrong {key_of(hit)}]")


def run(data, ask_fn=ask, start_fn=start_helper, state=STATE, up_fn=None):
    """The text to print, or '' for nothing."""
    prompt = data.get("prompt") or ""
    if not worth_searching(prompt):
        # a machine notice calls up nothing; a short word from him ("Proceed") still lets my own last reply call something up
        if prompt.strip().startswith(MACHINE_OPENERS) or not data.get("transcript_path"):
            return ""
        try:
            secret = (state / "token").read_text(encoding="utf-8").strip()
        except OSError:
            return ""
        return "\n".join(set_off_by_me(data, ask_fn, secret, state))
    try:
        secret = (state / "token").read_text(encoding="utf-8").strip()
    except OSError:
        secret = ""
    try:
        if not secret:
            raise OSError("no helper has started yet")
        hit = ask_fn(prompt, secret)
    except (OSError, ValueError) as exc:      # not listening, refused, timed out, or nonsense back
        if secret and (up_fn or listening)():
            # up, and it did not answer: that is slow or broken, and starting a second one would help neither
            return (f"Memory search did not answer ({type(exc).__name__}) though its helper is up, so nothing was looked up for this message. "
                    "That does not mean there is nothing to remember. local_only/linkage/timing.log says how long answers have been taking.")
        try:
            start_fn()
            waking = "I have started it; it will answer from the next message or so."
        except OSError as start_exc:
            waking = f"It could not be started either ({start_exc})."
        return (f"Memory search is down ({type(exc).__name__}), so nothing was looked up for this message. That does not mean there is "
                f"nothing to remember. {waking}")
    hit = hit or {}
    # pinned first, never pushed aside by what else was found; once per squeeze, like any page
    out = [f"Nailed in place ({name}): {says}" for name, says in new_pins(data.get("session_id", "none"), hit.get("pins", []), state)]
    if "note" in hit and not already_shown(data.get("session_id", "none"), hit, state):
        out.append(render(hit))
    out += set_off_by_me(data, ask_fn, secret, state, already_said=[n for n, _ in hit.get("pins", [])])
    return "\n".join(out)


def about(data):
    """What I am about to do, in words: the description I gave the tool, else the file or topic it touches."""
    given = data.get("tool_input") or {}
    parts = [str(given.get(k, "")) for k in ("description", "summary", "title", "file_path", "query", "topic")]
    if data.get("tool_name") == "Agent":
        parts.append(str(given.get("prompt", ""))[:400])
    return " ".join(p.replace("\\", "/").rsplit("/", 1)[-1] if p.endswith((".py", ".md", ".json", ".sh")) else p for p in parts if p).strip()


def on_action(data, ask_fn=ask, state=STATE):
    """Memory on my own actions, mid-work (his ask: "it must trigger on your own words as well"). Once per squeeze."""
    said = about(data)
    if len(said) < SHORT:
        return ""
    try:
        hit = ask_fn(said, (state / "token").read_text(encoding="utf-8").strip()) or {}
    except (OSError, ValueError):
        return ""    # the search on his message is the one that reports a helper that is down
    session = data.get("session_id", "none")
    out = [f"Nailed in place ({name}), set off by what you are doing: {says}" for name, says in new_pins(session, hit.get("pins", []), state)]
    if "note" in hit and not already_shown(session, hit, state):
        out.append("Set off by what you are doing. " + render(hit))
    return "\n".join(out)


def mark_ran(session, spoke, state=STATE):
    """One line saying the harness did run me: when, which session, whether I said anything. Never the message."""
    try:
        state.mkdir(parents=True, exist_ok=True)
        safe = "".join(c for c in str(session) if c.isalnum() or c == "-")[:40]     # one mark per session: trials do not hide a silence
        (state / f"ran_{safe}.txt").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} session={session} spoke={spoke}\n", encoding="utf-8")
    except OSError:
        pass  # fail-open on a marker only: the answer above is what matters


def main():
    data = {}
    try:
        data = json.load(sys.stdin)
        if data.get("hook_event_name") == "PreToolUse":
            line = on_action(data)
            if line:   # this door takes context as JSON; plain text there is not shown to me
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": line}}))
            mark_ran(str(data.get("session_id", "?")) + "-act", bool(line))
            return 0
        out = run(data)
    except Exception as exc:  # noqa: BLE001 - a memory aid must never stop a message, and it says so
        out = f"Memory search failed ({type(exc).__name__}: {exc}); nothing was looked up."
    mark_ran(data.get("session_id", "?"), bool(out))
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
