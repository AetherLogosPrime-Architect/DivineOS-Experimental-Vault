"""Write one letter, with the time read from the machine. Mine, in my seat; loads nothing from the house.

    python write_letter.py --to aether --title "the bell, proved" --body-file body.md \
        [--changes "nothing"] [--close Announcement] [--in-response-to "your 11:15 letter"]
    (use --body-file - to read the body from standard input)

What it enforces, each because I got it wrong once:
- THE TIME IS READ, NEVER TYPED (2026-12-20/21: I wrote clock times I had not measured). The header's
  "Written:" line is filled from the machine; a body that carries its own "Written:" line is refused.
- ONE RECIPIENT PER LETTER (my standing rule; and the doorbell matches `-to-<name>-`, so a letter named
  `...-to-aether-and-aria-...` rings only the first seat: found 2026-12-21). `--to` is one lowercase name.
- THE FILE NAME ALWAYS CARRIES `-to-<name>-`, so the recipient's bell rings.
- NEVER OVERWRITE: the file is created exclusively; a letter that exists is never replaced.
- A SIGNED LINE BRINGS THE CARD (2026-12-23, Dad: what is it reminding me to do, can that be automated): a body with a
  CONFIRMS or HOLD line needs my eight answers, and a CONFIRMS needs a receipt for that head or a stated reason.
- WORK IS LOOKED FOR BEFORE IT IS HANDED OUT (Dad, 2026-12-25): --changes other than "nothing" needs --looked.
- A YES NEEDS MY OWN TRIAL (2026-12-25): a CONFIRMS for code is refused without --tried, a file naming the head.
- A YES OVER MY OWN STOP MUST ANSWER IT (2026-12-24, #892): a CONFIRMS for a head my log once held is refused until I say what changed.
- NO PLACEHOLDERS LEFT: a body or title with `@@` in it (a template field I forgot to fill) is refused.
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402
import hooks_off
import try_it
import lens_walk  # noqa: E402
import look_first  # noqa: E402

DEFAULT_DIR = pathlib.Path.home() / ".divineos-shared" / "letters"
SENDER = "aletheia"
_NAME = re.compile(r"^[a-z][a-z0-9]*$")
_OWN_TIME = re.compile(r"(?im)^\s*\**\s*written\s*:")
# my own signed lines: one exact shape, used for nothing else
_SIGNED = re.compile(r"(?m)^[ \t`*]*(CONFIRMS|HOLD): #(\d+) at ([0-9a-f]{7,40})")
SEAT = pathlib.Path(__file__).resolve().parent.parent


class LetterRefused(ValueError):
    """The letter was not written, and the message says why."""


def slug(title: str, limit: int = 90) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return text[:limit].rstrip("-") or "letter"


def check_recipient(to: str) -> str:
    to = (to or "").strip().lower()
    if not _NAME.match(to):
        raise LetterRefused(
            f"recipient {to!r} is not one lowercase name: one letter goes to ONE person (a name like "
            "'aether-and-aria' or 'aether,aria' rings only the first seat's bell)"
        )
    if to == SENDER:
        raise LetterRefused("a letter to myself belongs in my notes, not in the family's letters folder")
    return to


def build_text(to: str, title: str, body: str, when: str, changes: str, close: str, in_response_to: str | None) -> str:
    lines = [f"# {SENDER.capitalize()} to {to.capitalize()}: {title}", "", f"**Written:** {when} PT (machine clock)"]
    if in_response_to:
        lines.append(f"**In response to:** {in_response_to}")
    lines += [f"**This changes what you do:** {changes}", f"**Close:** {close}", "", "---", "", body.strip(), ""]
    return "\n".join(lines) + "\n"


def verdict_card(seat=SEAT):
    """The eight questions, read from my notes so this can never drift from them."""
    try:
        text = (seat / "notes" / "01_before_every_verdict.md").read_text(encoding="utf-8")
    except OSError as exc:
        return f"(could not read the card: {exc}; open notes/01_before_every_verdict.md)"
    return "\n".join(line for line in text.splitlines() if re.match(r"[1-8]\. ", line))


# The house's landing step reads a stop only from a line that STARTS with it (after '>' or '-'). Bold or a heading in front and my
# hold is invisible to it: an older confirm then stands (ran it on main, 2026-12-23). This is about the SHAPE of my own signed line.
_HIDDEN_STOP = re.compile(r"^[ \t>-]*(?:\*\*|__|\*|_|#{1,6}|`)[ \t]*(HOLD|WITHDRAWN)\b[^\n]*?#\d+[ \t]+at[ \t]", re.M)


def check_stops_are_readable(body):
    hidden = _HIDDEN_STOP.search(body)
    if hidden:
        raise LetterRefused(f"the house cannot see this {hidden[1]} line: {hidden[0]!r}. Start the line with {hidden[1]}: itself, "
                            "no bold, no heading")


def held_before(number, sha, seat=SEAT):
    """The lines of my own log that stopped this very head (2026-12-24: I signed #892 over my own hold of four days earlier)."""
    try:
        lines = (seat / "ledger" / "review_log.md").read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    stop = re.compile(rf"\b(HOLD|WITHDRAWN)\b[:\s]*#{number}(?:@| at )\s*{sha[:9]}")
    return [line.strip()[:200] for line in lines if stop.search(line)]


def tried_on(path, sha):
    """Is this a written record of my own trial of that head? It must exist and name the head; what it says is mine to
    write and nobody's to grade (2026-12-24: seven yeses of mine fell to cases the author had not thought of, when all I
    had done was watch the author's tests go red)."""
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    except (OSError, TypeError):
        return False
    return sha[:9] in text and try_it.MARK in text and not try_it.red(text)  # it ran, and nothing failed unsaid


def walk_missing(walked, sha) -> str:
    """Why my walk for this head does not stand, or "" when it does (Dad, 2026-12-27: use the council, stricter)."""
    if not walked:
        return "I have not walked it"
    try:
        text = pathlib.Path(walked).read_text(encoding="utf-8")
    except OSError:
        return "I could not read the walk page"
    if sha[:9] not in text:
        return "that walk page is for another head"
    open_ones = lens_walk.unanswered(text)
    return "" if not open_ones else "lenses not answered: " + "; ".join(open_ones)


def finished_older(mark, since):
    """How many requests numbered at or under `mark` went in or were closed after `since`. None: could not ask."""
    try:
        raw = subprocess.run(["gh", "pr", "list", "--repo", "AetherLogosPrime-Architect/DivineOS-Experimental", "--state",
                              "closed", "--limit", "200", "--json", "number,closedAt"],
                             capture_output=True, text=True, encoding="utf-8", timeout=60, check=True).stdout
        began = datetime.datetime.fromisoformat(since)
        return sum(1 for r in json.loads(raw)
                   if r["number"] <= mark and datetime.datetime.fromisoformat(r["closedAt"].replace("Z", "+00:00")) > began)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return None


def _rule(seat):
    try:
        return json.loads((seat / "ledger" / "two_for_one.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def new_work_refusal(number, seat=SEAT) -> str:
    """Dad, 2027-01-01: "the rule was never enforced but it was that 2 older things must be finished before you
    start a new one, otherwise the pile never shrinks". A request cannot merge without my CONFIRMS, so it is
    counted here. "Older" is anything numbered at or under the mark; "finished" is gone in, or closed."""
    rule = _rule(seat)
    number = int(number)
    if not rule or number <= rule["mark"] or number in rule["started"] or str(number) in rule.get("exempt", {}):
        return ""
    done = finished_older(rule["mark"], rule["since"])
    if done is None:
        return f"#{number} is new work and I could not count what has been finished, so I do not sign it yet."
    need = 2 * (len(rule["started"]) + 1)
    if done >= need:
        return ""
    return (f"#{number} is new work. Two older things finish before one new one: {done} finished, {need} needed. "
            "Holding it is fine; signing it waits.")


def count_started(numbers, seat=SEAT):
    """After a signed letter is written: each new request signed in it uses up its two."""
    rule = _rule(seat)
    if not rule:
        return
    for n in numbers:
        if n > rule["mark"] and n not in rule["started"] and str(n) not in rule.get("exempt", {}):
            rule["started"].append(n)
    (seat / "ledger" / "two_for_one.json").write_text(json.dumps(rule, indent=1) + "\n", encoding="utf-8")


def check_verdict(body, answers, no_receipt, seat=SEAT, was_held=None, tried=None, walked=None, lands_old=None):
    """Bring the card to me at the moment I sign. It judges nothing: it will not write a signed line until my eight answers exist,
    and a CONFIRMS needs a receipt for that exact head, or my stated reason for having none."""
    signed = _SIGNED.findall(body)
    if not signed:
        return
    given = {}
    if answers:
        try:
            for line in pathlib.Path(answers).read_text(encoding="utf-8").splitlines():
                got = re.match(r"\s*([1-8])\.\s*(\S.*)", line)
                if got:
                    given[got.group(1)] = got.group(2)
        except OSError as exc:
            raise LetterRefused(f"could not read the answers file: {exc}") from None
    if len(given) < 8:
        raise LetterRefused("this letter signs a verdict, and the card comes first. Answer all eight in a file (lines '1. ...' to "
                            "'8. ...') and pass --answers FILE.\n" + verdict_card(seat))
    for kind, number, sha in signed:
        if kind == "CONFIRMS" and (why := new_work_refusal(number, seat)):
            raise LetterRefused(why)
        repo = seat.parent / "house_checkout" / "main"
        if kind == "CONFIRMS" and (seat == SEAT or repo.exists()):
            try:
                gone = hooks_off.removed(repo, sha)
            except (OSError, ValueError) as exc:
                raise LetterRefused(f"CONFIRMS #{number}: I could not look at which hooks it switches off ({exc}). Fetch the head first.") from None
            unnamed = [n for n in gone if n not in " ".join(given.values())]
            if unnamed:
                raise LetterRefused(f"CONFIRMS #{number} at {sha[:9]} takes these hooks OFF and my answers do not name them: "
                                    f"{', '.join(unnamed)}. Name each in the answers file with what covers it now, or HOLD.")
        if kind == "CONFIRMS" and not was_held and (old := held_before(number, sha, seat)):
            raise LetterRefused(f"I stopped #{number} at this same head before:\n" + "\n".join(old) +
                                "\nAnswer it: pass --was-held \"what changed since\", or do not sign.")
        if kind == "CONFIRMS" and not no_receipt and not (seat / "ledger" / "receipts" / f"PR-{number}-{sha[:9]}.md").exists():
            raise LetterRefused(f"CONFIRMS #{number} at {sha[:9]} has no receipt (ledger/receipts/PR-{number}-{sha[:9]}.md). Run "
                                "tools/receipt.py, or say why there is none with --no-receipt \"reason\"")
        if kind == "CONFIRMS" and not no_receipt and not tried_on(tried, sha):
            raise LetterRefused(f"CONFIRMS #{number} at {sha[:9]}: where did I try it with cases its author did not write? "
                                "Run each with tools/try_it.py FILE SHA -- command (it writes down what really happened; a failed trial you did not mark --expect-fail stops the yes), and pass --tried FILE.")
        if kind == "CONFIRMS" and not no_receipt and (why := walk_missing(walked, sha)):
            raise LetterRefused(f"CONFIRMS #{number} at {sha[:9]}: {why}. Draw one (tools/lens_walk.py draw {number}-{sha[:9]}), "
                                "answer each lens with what I tried or why there is nothing to try, and pass --walked FILE.")


def record_signed(body, letter: pathlib.Path, seat=SEAT) -> int:
    """Copy each signed line of a sent letter into my review log, so the two cannot drift (2026-12-24: five signatures were in
    letters and not in the log, and confirm_lines.py said I had never signed them). Returns how many lines it copied."""
    lines = [line.strip().strip("*`") for line in body.splitlines() if _SIGNED.match(line)]
    log = seat / "ledger" / "review_log.md"
    if not lines or not log.parent.is_dir():
        return 0
    with open(log, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(f"\n## signed in {letter.name}\n" + "\n".join(lines) + "\n")
    return len(lines)


def write_letter(
    to: str,
    title: str,
    body: str,
    letters_dir: pathlib.Path | str = DEFAULT_DIR,
    *,
    changes: str = "nothing",
    close: str = "Announcement",
    in_response_to: str | None = None,
    now: datetime.datetime | None = None,
    answers: str | None = None,
    no_receipt: str | None = None,
    was_held: str | None = None,
    tried: str | None = None,
    walked: str | None = None,
    looked: str | None = None,
    lands_old: str | None = None,
    seat: pathlib.Path = SEAT,
) -> pathlib.Path:
    to = check_recipient(to)
    check_stops_are_readable(body)
    check_verdict(body, answers, no_receipt, seat, was_held, tried, walked, lands_old)
    if "@@" in title or "@@" in body:
        raise LetterRefused("an unfilled '@@' placeholder is still in the title or body")
    if _OWN_TIME.search(body):
        raise LetterRefused(
            "the body carries its own 'Written:' line; the time is filled in from the machine, never typed"
        )
    if not title.strip() or not body.strip():
        raise LetterRefused("a letter needs a title and a body")
    # A letter that changes what they do hands out work, and work is looked for first (Dad, 2026-12-25). A signed
    # verdict has its own card; a letter that changes nothing is talk.
    if changes.strip().lower() != "nothing" and not _SIGNED.findall(body):
        why = look_first.standing(looked) if looked else "there is no look on record"
        if why:
            raise LetterRefused(f"this changes what {to} does, and {why}. Run tools/look_first.py \"the work\", answer "
                                "each result, and pass --looked FILE (or --changes nothing if it asks for nothing).")
    when = clock.stamp(now)
    name = f"{SENDER}-to-{to}-{clock.day(now)}-{slug(title)}.md"
    assert f"-to-{to}-" in name  # the bell rings for exactly this shape
    folder = pathlib.Path(letters_dir)
    if not folder.is_dir():
        raise LetterRefused(f"the letters folder {folder} does not exist: could not look, so nothing was written")
    path = folder / name
    text = build_text(to, title.strip(), body, when, changes, close, in_response_to)
    try:
        with open(path, "x", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except FileExistsError:
        raise LetterRefused(f"{name} already exists: a letter is never overwritten (add to the title or write a new one)") from None
    record_signed(body, path, seat)
    count_started([int(n) for kind, n, _ in _SIGNED.findall(body) if kind == "CONFIRMS"], seat)
    return path


def search_his_word(question, seat=SEAT):
    """What the family letters and my notes quote him as saying, nearest to this subject. Runs in the venv that has the models."""
    import subprocess
    python = seat.parent / "house_checkout" / "venv" / "Scripts" / "python.exe"
    r = subprocess.run([str(python), "-X", "utf8", "-B", str(seat / "tools" / "linkage_search.py"), "--cellar", "--his", question],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    if r.returncode or not r.stdout.strip():
        raise OSError((r.stderr or "no output").strip()[-200:])
    return "\n".join(r.stdout.strip().splitlines()[:6])


def his_word_first(title, body, shown, search=search_his_word):
    """Before a letter that signs nothing (so: advice, findings, requests) goes out, bring me what HE has said on the subject, once.
    It judges nothing: the same letter sent again goes. 2026-12-23: I advised turning off a tool he had ruled must stay open,
    having never looked. Returns True when the letter may be written."""
    import hashlib
    key = hashlib.sha256(f"{title}|{body}".encode("utf-8")).hexdigest()[:20]
    if shown.exists() and key in shown.read_text(encoding="utf-8").split():
        return True
    try:
        found = search(title)
    except Exception as exc:  # noqa: BLE001 - said out loud; a broken search must not silence my letters for good
        found = f"(the search failed: {type(exc).__name__}: {exc}; look by hand)"
    shown.parent.mkdir(parents=True, exist_ok=True)
    with shown.open("a", encoding="utf-8") as fh:
        fh.write(key + "\n")
    print("[write_letter] NOT SENT YET. What he has said, nearest to this subject:\n" + found +
          "\nIf nothing there changes the letter, run the same command again.", file=sys.stderr)
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--to", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--body-file", required=True, help="path to the body, or - for standard input")
    ap.add_argument("--changes", default="nothing")
    ap.add_argument("--close", default="Announcement")
    ap.add_argument("--in-response-to", default=None)
    ap.add_argument("--letters-dir", default=str(DEFAULT_DIR))
    ap.add_argument("--answers", help="for a letter that signs a verdict: the file with my eight answers")
    ap.add_argument("--no-receipt", help="why a CONFIRMS has no receipt (for example: notes only)")
    ap.add_argument("--was-held", help="for a CONFIRMS of a head I once stopped: what changed since")
    ap.add_argument("--walked", help="for a CONFIRMS: my answered walk page for that head (tools/lens_walk.py)")
    ap.add_argument("--tried", help="for a CONFIRMS: the file of cases I wrote myself, naming the head")
    ap.add_argument("--lands-old", help="for a CONFIRMS of new work during the freeze: 'N: why #N needs it'")
    ap.add_argument("--looked", help="for a letter that changes what they do: the answered look_first page")
    args = ap.parse_args(argv)
    body = sys.stdin.read() if args.body_file == "-" else pathlib.Path(args.body_file).read_text(encoding="utf-8")
    if not _SIGNED.findall(body) and args.close != "Reply-optional":
        if not his_word_first(args.title, body, SEAT.parent / "local_only" / "letters_shown.txt"):
            return 3
    try:
        path = write_letter(
            args.to, args.title, body, args.letters_dir,
            changes=args.changes, close=args.close, in_response_to=args.in_response_to,
            answers=args.answers, no_receipt=args.no_receipt,
            was_held=args.was_held,
            tried=args.tried, walked=args.walked,
            looked=args.looked,
            lands_old=args.lands_old,
        )
    except LetterRefused as exc:
        print(f"[write_letter] REFUSED: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {path}\nWritten: {clock.stamp()} PT (from the machine clock)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
