#!/usr/bin/env python
"""Stop hook: after my reply, does anything I keep say part of it was wrong?

Dad, 2027-01-01: "an after post scan for any corrections needed, they pop up, you add them to the end of your post, i see
its corrected and i dont need to say anything". And: only the correction is added, never the post again.

The memory helper finds what my reply calls up; the local model answers yes or no (never a word match). Silent when
nothing goes against it. When it could not look it says so, once per squeeze: silence must mean "checked".
"""
from __future__ import annotations

import datetime
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import linkage_hook  # noqa: E402

SEAT = pathlib.Path(__file__).resolve().parent.parent
MODEL_SETTINGS = pathlib.Path.home() / ".divineos-shared" / "qwen_settings.json"
SHORT = 200


def checked_as(pin):
    """The wording the check is given: a pin may say what BREAKING it looks like, which a reader judges better."""
    return pin["sweep"] if isinstance(pin.get("sweep"), str) else pin["says"]


def candidates(hit, known):
    """(name, what it says): the rules that always hold, the ones this reply calls up, and the nearest note line."""
    out = [(name, checked_as(pin)) for name, pin in known.items() if pin.get("always") and pin.get("sweep", True)]
    names = {n for n, _ in out}
    out += [(n, checked_as(known.get(n, {"says": s}))) for n, s in (hit or {}).get("pins", []) if n not in names and known.get(n, {}).get("sweep", True)]
    if hit and "note" in hit:
        out.append((hit["note"], hit["sentence"]))
    return out[:7]


def before(path, keep=700):
    """What led to the reply: the end of my message before it and what he typed after that. "" when unreadable.

    Without it a permission he had just given looked like a rule broken (first live catch, 2027-01-01)."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 600_000))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError):
        return ""
    mine, his = "", ""
    for line in reversed(lines):
        try:
            d = json.loads(line)
            if d.get("isSidechain"):
                continue
            content = d.get("message", {}).get("content")
            if d.get("type") == "user" and (d.get("origin") or {}).get("kind") == "human" and not his:
                his = content if isinstance(content, str) else " ".join(x.get("text", "") for x in content if isinstance(x, dict))
            elif d.get("type") == "assistant" and his:
                mine = " ".join(x.get("text", "") for x in content if isinstance(x, dict) and x.get("type") == "text").strip()
                if mine:
                    break
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return f"I had written: {mine[-keep:]}\nThen he wrote: {his[:keep]}" if his else ""


def question(reply, rules, context=""):
    listed = "\n".join(f"{i}. {says}" for i, (_, says) in enumerate(rules, 1))
    led = ("What happened just before the reply:\n" + context + "\n\nIf the writer asked him about an act and he said yes, doing "
           "that act is allowed and breaks nothing.\n\n") if context else ""
    return ("You check a reply against rules its writer holds.\n\n" + led + "Rules:\n" + listed + "\n\nThe reply:\n<<<\n" + reply[-4000:] +
            "\n>>>\n\nWhich rules does the reply clearly BREAK, given what happened before it? A rule that is merely related, "
            "already satisfied, or not relevant, is not broken. Quote the words that break it. "
            'Answer only JSON: {"broken":[{"rule":<number>,"words":"<quoted from the reply>","why":"<one sentence>"}]} or {"broken":[]}.')


def ask_model(prompt, timeout=75):
    cfg = json.loads(MODEL_SETTINGS.read_text(encoding="utf-8"))
    body = {"model": cfg["model"], "prompt": prompt, "stream": False, "format": "json", "keep_alive": cfg["keep_alive"],
            "options": {"num_ctx": cfg["num_ctx"], "temperature": 0}}
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(json.loads(r.read().decode("utf-8"))["response"])


def second_look(words, context):
    """The only thing that takes a finding back: he had already said yes to that very act. Asked narrowly, on purpose: a
    broad "is it really broken" let the crisis number through (tried 2027-01-01)."""
    return ("Before:\n" + context + "\n\nThen the writer wrote: \"" + words + "\"\n\nDid the writer ASK him about that very "
            'act in the "Before" part, and did he answer yes to it? Answer only JSON: {"asked":"<the question asked, or none>",'
            '"he_said_yes":true or false}')


def broken(answer, reply, rules):
    """Only rows whose quoted words are really in the reply: a check that cannot point at the words does not speak."""
    said = " ".join(reply.split()).lower()
    out = []
    for row in answer.get("broken", []):
        try:
            n, words = int(row["rule"]), " ".join(str(row["words"]).split())
        except (KeyError, TypeError, ValueError):
            continue
        if 1 <= n <= len(rules) and len(words) >= 8 and words.lower() in said:
            out.append((rules[n - 1], words))
    return out


def nobody_reading(path, now=None):
    """Between midnight and six, with nothing typed by him in the last half hour: nothing goes to him, so there is
    nothing to correct, and the model need not be held while the builders' long runs want the machine (2027-01-02)."""
    now = now or datetime.datetime.now().astimezone()
    if now.hour >= 6:
        return False
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 2_000_000))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError):
        return False
    for line in reversed(lines):
        try:
            d = json.loads(line)
            if d.get("type") == "user" and (d.get("origin") or {}).get("kind") == "human":
                typed = datetime.datetime.fromisoformat(str(d["timestamp"]).replace("Z", "+00:00"))
                return (now - typed).total_seconds() > 1800
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return True


def sweep(data, find, judge, known, state=linkage_hook.STATE):
    """The reason to hand back to me, or ""."""
    if data.get("stop_hook_active"):
        return ""                       # once per reply: the correction itself is not swept, so no loop
    if nobody_reading(data.get("transcript_path")):
        return ""
    reply = linkage_hook.last_said(data.get("transcript_path"), keep=4000)
    if len(reply) < SHORT:
        return ""
    session = data.get("session_id", "none")
    try:
        rules = candidates(find(reply), known)
        if not rules:
            return ""
        context = before(data.get("transcript_path"))
        hits = broken(judge(question(reply, rules, context)), reply, rules)
        if context:
            hits = [(r, w) for r, w in hits if judge(second_look(w, context)).get("he_said_yes") is not True]
    except (OSError, ValueError, KeyError) as exc:
        if linkage_hook.new_pins(session, [("sweep-down", "")], state):
            return (f"The check after your post could NOT run ({type(exc).__name__}). That is not an all-clear. "
                    "Nothing to add for him unless you already know of a mistake.")
        return ""
    if not hits:
        return ""
    lines = [f'- {name}: "{says}" (your words: "{words}")' for (name, says), words in hits]
    return ("CHECK AFTER YOUR POST. It may go against something you keep:\n" + "\n".join(lines) +
            "\nIf it does, add only the correction, never the post again. If the check is wrong, say nothing about it to him.")


def main() -> int:
    try:
        data = json.load(sys.stdin)
        known = json.loads((SEAT / "PINS.json").read_text(encoding="utf-8"))

        def find(reply):
            secret = (linkage_hook.STATE / "token").read_text(encoding="utf-8").strip()
            return linkage_hook.ask(reply, secret)

        reason = sweep(data, find, ask_model, known)
    except Exception as exc:  # noqa: BLE001 - a check must never stop me for its own fault, but it says so
        print(f"reply_sweep failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 0
    try:  # proof it ran live (his rule: not built until running): when, and whether it spoke; never the words
        linkage_hook.STATE.mkdir(parents=True, exist_ok=True)
        (linkage_hook.STATE / "sweep_ran.txt").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} spoke={bool(reason)}\n", encoding="utf-8")
    except OSError:
        pass  # fail-open on a marker only
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
