"""A claim that work reached the shared copy must come from reading the shared copy.

## The fault

Twice I have told Andrew a push had landed while the push was still running. Both
times the sentence was written from the receipt: a push runs in the background,
its exit code arrives as a notification already worded as success, and quoting a
notification is the cheapest sentence available. It does not feel like guessing.
It feels like reporting, which is why it survives every intention to be careful.

## Why the receipt is the wrong object

The verification and the claim have different subjects. The exit code is about
the COMMAND. "It landed" is about the REMOTE. A command can exit zero having been
refused by a gate downstream of a pipe, having pushed a different branch, or
having not finished at all when the sentence was written.

Same class as the board that produced a verdict about a pull request from
whichever checkout it happened to run in: a verdict sourced from the wrong
object, honest and about something else. Two instances an hour apart is what made
the class visible as a class rather than as two separate mistakes.

## THE CHECK ALREADY EXISTED AND NOTHING CALLED IT

Found while building this, by the doorman that asks whether I searched before
building: ``scripts/verify_push_landed.py`` has done exactly this job since
2026-06-04, written from Aletheia's finding about this exact recurring slip --
"treated background-task exit 0 as proof of push success". It is correct, it is
tested, and its only callers are its own tests.

So the fault is not a missing check. It is a check that has to be REMEMBERED at
the moment of the reach, which is the thing that already failed twice. That is
truth #11: the option was left open, so the lazy path stayed available.

This module therefore does not re-implement the verification. It is the door
that makes the existing script unavoidable, and its refusal prescribes that
script by name rather than a raw command -- so the thing that was already built
becomes the thing that gets used.

## What this refuses, and what it does not

It refuses only the pairing: a sentence claiming work reached the shared copy in a
turn where nothing in the action stream READ the shared copy. It has no opinion
about whether the claim is true. A true claim written from a receipt is still the
reach, and the next one is the false one.

Reading the remote means listing its references, fetching, or showing or logging a
remote-tracking branch -- or a push whose own output printed the reference update,
because that output IS the destination answering rather than a receipt for the
attempt.

The honest waiting sentence is never refused: "still running, I will say when it
lands" carries no arrival claim, and punishing it would teach me to stop narrating
the wait at all, which is worse than the fault.

## IT FIRES ON ITS OWN DESCRIPTION, AND THAT COST IS ACCEPTED

First live firing, minutes after wiring: it refused a reply of mine whose only
matching sentence was DESCRIBING this door -- "a door that refuses any sentence
claiming work reached the shared copy". No arrival was claimed. The detector
cannot tell a claim from a description of the shape of a claim, which is the
mention-versus-use problem every keyword layer in this house has.

A suppressor keyed on gate-talk would clear it and is refused, because that
suppressor is reachable any time I want to write the word -- a door with a
phrase that opens it is a door with a key taped to the frame. The cost of the
false fire is one turn spent going and reading the destination, which is the
thing I should be doing anyway.

And on that first firing the reading was not academic: the prescribed script
answered that the remote did NOT carry the commit. The door fired for the wrong
reason and was right about the world.

## 2026-10-30: THE BARE WORD "LIVE" IS NARROWED, THE SUPPRESSOR STILL IS NOT ADDED

It fired on "the chat addressing is live on your table" (a poker page in a browser) and on a sentence
that only discussed this door. The first needed no suppressor, only the subject the module already
claims for itself: "is live" now counts only when the sentence also carries a git word (PR, branch,
draft, origin, remote, GitHub, main, commit, push, merge, repo). The phrases that name the destination
or the act of pushing themselves stay bare, and the description case above still fires, by design.
Dad: "do not suffer the gates ... false alarms means something is broken".

## Three-valued

An unreadable action stream is NOT a clean turn. It returns could-not-check, and
that is reported rather than converted into a pass -- a checker answering "nothing
found" when it could not look is the defect this surface family exists against.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

# Sentences asserting arrival at the shared copy. Deliberately narrow: the
# subject has to be work reaching somewhere, not any use of the word.
_CLAIM = re.compile(
    r"\b("
    r"(?:is|are|has|have|had|was|were)\s+(?:now\s+)?(?:been\s+)?(?:pushed|landed)"
    # "we have landed on the same view", "what Aria and I have landed on": agreeing on something, not work
    # arriving (the gate held exactly that sentence on 2026-11-01). "landed on origin / the remote / the shared
    # copy" is still a claim, through the alternative below.
    r"(?!\s+on\b(?!\s+(?:origin|the\s+remote|the\s+shared)\b))"
    # "landed as 'ew'", "landed with me", "landed on me" is how something HIT me, not where work
    # arrived (Dad 2026-10-26, after a talk about taste). "landed as expected/planned" still
    # describes a result of the work, so it stays a claim.
    r"|(?:it|they|both|everything|all\s+of\s+it)\s+(?:did\s+land|landed)"
    r"(?!\s+(?:with\s+(?:me|him|you|us|them)\b"
    r"|on\s+(?:me|him|you|us|them)\b"
    # "as" at the very end of the clause counts too: the quoted word after it ("landed as "ew."") is taken out before
    # this runs (2026-11-10), which left nothing after "as" and quietly broke this exception (found 2026-11-21: the
    # flavour sentence's own test had been failing on the saved version).
    r"|as(?:\s+(?!(?:expected|planned|intended|designed|hoped|promised)\b)|\s*$)))"
    r"|landed\s+on\s+(?:origin|the\s+remote|the\s+shared\s+copy)"
    # "it is on the shared place now": a claim the word list used to miss (2026-11-05).
    r"|(?:is|are|has\s+been|have\s+been)\s+(?:now\s+)?on\s+(?:origin|the\s+remote|the\s+shared\s+(?:copy|place))"
    r"|pushed\s+(?:to|up\s+to)\s+(?:origin|the\s+remote)"
    r"|reached\s+the\s+(?:remote|shared\s+copy)"
    r")\b",
    re.IGNORECASE,
)

# "is live" is a claim about the shared copy ONLY when the sentence is about git work. Dad, 2026-10-30,
# at a poker table that was live in a browser: "do not suffer the gates ... false alarms means something
# is broken". The bare word fired on a table page, and on a sentence that only talked about this door.
# The other alternatives above name the destination or the act of pushing themselves, so they stay bare.
#
# "live in the house" / "live here" / "live only" names where it is live, and where is the answer to the
# gate's question: it is the working house, not the shared copy (2026-11-05, my own sentence "it's live in
# the house now and not yet on a branch" was refused because the branch word sat in the other clause).
_LIVE = re.compile(
    r"(?:\b(?:is|are|has|have|had|was|were)|[’']s)\s+(?:now\s+|been\s+)?live\b"
    r"(?!\s+(?:in|on)\s+(?:the|my|this|our)\s+(?:live\s+)?house\b|\s+here\b|\s+only\b)",
    re.IGNORECASE,
)
_ABOUT_GIT_WORK = re.compile(
    r"\b(?:PRs?|pull\s+requests?|branch(?:es)?|drafts?|origin|remote|GitHub|main|commits?"
    r"|push(?:ed)?|merged?|repo|repository)\b",
    re.IGNORECASE,
)

# A claim in the future, a conditional or a negation is not an arrival claim. The negations were added
# 2026-10-31 after the gate fired on "Nothing is live yet; I will switch it on tomorrow" ("will" is in the
# list, but the sentence split on the semicolon put the negation in its own clause).
_NOT_YET = re.compile(
    # A sentence ABOUT the check, a denial, or a future promise is a mention, not a report (2026-11-05, Dad:
    # "crying wolf"; Aria's breaks): "the check that asks whether I looked before saying it landed",
    # "I wasnt saying it reached it", "Never say it landed", "I haven't said it landed", "I'll tell you it landed".
    # "landed" is NOT freed by a negation: "it has not landed" is a statement about the REMOTE and needs a read of it
    # (correction 397, carried here 2026-12-17 from the other seat's copy of this gate). "pushed" stays free, as main
    # ruled on 2026-10-31. A promise in the future (I'll, going to, shall, plan to) is free; Aria's recount found the
    # contraction "I'll" was the one a copy missed, and "going to" and "plan to" are the same promise said otherwise.
    r"\b(will|[’']ll|going\s+to|shall|plan(?:s|ning)?\s+to|when|once|if|until|whether"
    r"|before\s+(?:saying|claiming|telling|writing|calling)"
    r"|(?:wasn[’']?t|was\s+not|isn[’']?t|is\s+not|never|not)\s+(?:saying|claiming)"
    r"|never\s+(?:say|claim|tell|write|call)"
    r"|(?:haven[’']?t|have\s+not|hasn[’']?t|has\s+not|didn[’']?t|did\s+not|don[’']?t|do\s+not)\s+(?:said|say|claimed|claim|told|tell)"
    r"|still\s+(?:running|going)"
    # "pushed" and "has been" added 2026-11-10: "Nothing is pushed" and "Nothing has been pushed" held my honest
    # replies three times in a day, because these two patterns knew only live/up/out/shipped/deployed with "is" or
    # "was". "landed" was in these three lists too and is out of them (correction 397, above).
    r"|nothing\s+(?:\w+\s+)?(?:is|was|has\s+been)\s+(?:\w+\s+)?(?:live|up|out|shipped|deployed|pushed)"
    # "Nothing of mine is pushed": up to three words between the nothing and the verb (2026-12-05, seven replies).
    r"|nothing\s+(?:\w+\s+){0,3}?(?:is|was|has\s+been|have\s+been)\s+(?:\w+\s+)?pushed"
    r"|none\s+of\s+(?:\w+\s+){1,3}?(?:is|are|was|were|has\s+been|have\s+been)\s+(?:\w+\s+)?(?:live|up|out|shipped|deployed|pushed)"
    r"|(?:is|are|was|were|has|have)\s*(?:not|n[’']t)\s+(?:\w+\s+)?(?:live|up|out|shipped|deployed|pushed)"
    r"|isn[’']t\s+(?:\w+\s+)?(?:live|up|out)|aren[’']t\s+(?:\w+\s+)?(?:live|up|out))\b",
    re.IGNORECASE,
)

# The MIRROR claim: the work has NOT reached the shared copy (correction 397, 2026-10-22: twice in one evening I told
# Dad a push had NOT reached GitHub from a log read minutes earlier, the push finished since). Carried here from the
# other seat's copy of this gate on 2026-12-17 so the two seats run one gate. A sentence about the running push or
# about what will happen stays free (_NOT_YET, judged on the whole sentence).
# Aria's cold read of the draft (2026-12-17) split the words in two. STRONG words name the shared copy by their own
# meaning (landed, on GitHub, on the remote) and stay bare: a subject test on these would free "It has not landed
# yet.", the sentence the correction was written for. WEAK words (arrived, reached) are said of a letter, a guest and
# a car as readily as of work, so they count only when the sentence also carries a git word. NAMED LIMIT: a word test
# cannot finish this; "not in GitHub's review field" still rings (her sentence 028). Step 2 of the draft, the remote
# answering, is what finishes it.
_APOS = "[’']"
_NEGATIVE_AUX = (
    rf"(?:has(?:n{_APOS}t|\s+not)|have(?:n{_APOS}t|\s+not)|had(?:n{_APOS}t|\s+not)|did(?:n{_APOS}t|\s+not)"
    rf"|is(?:n{_APOS}t|\s+not)|are(?:n{_APOS}t|\s+not))\s+(?:yet\s+)?"
)
_NEGATIVE_CLAIM = re.compile(
    rf"\b{_NEGATIVE_AUX}(?:landed|(?:on|in)\s+(?:github|origin|the\s+remote))"
    r"|\bnot\s+(?:yet\s+)?(?:on|in)\s+(?:github|origin|the\s+remote)"
    r"|\b(?:github|origin|the\s+remote)\s+(?:still\s+)?shows?\s+the\s+old"
    r"|\bstill\s+(?:at|on)\s+the\s+old\s+(?:version|head)",
    re.IGNORECASE,
)
_NEGATIVE_WEAK = re.compile(rf"\b{_NEGATIVE_AUX}(?:arrived|reached)\b", re.IGNORECASE)


def _faces_negative(sentence: str) -> bool:
    return bool(_NEGATIVE_CLAIM.search(sentence) or _NEGATIVE_WEAK.search(sentence))


_READ_THE_REMOTE = (
    # The check that has existed since June and had no callers. Named first
    # because the refusal prescribes it, and a gate whose remedy is not in its
    # own evidence list refuses the very thing it asked for.
    re.compile(r"verify_push_landed\.py"),
    re.compile(r"\bgit\s+ls-remote\b"),
    re.compile(r"\bgit\s+fetch\b"),
    re.compile(r"\bgit\s+show\s+origin/"),
    re.compile(r"\bgit\s+log\b[^\n]*\borigin/"),
    re.compile(r"\bgit\s+rev-parse\b[^\n]*\borigin/"),
    # A push that printed a reference update is the destination answering.
    re.compile(r"\b[0-9a-f]{7,40}\.\.[0-9a-f]{7,40}\b"),
    re.compile(r"\[new branch\]"),
)


# A push command. A read of the remote only speaks for a push that came BEFORE it,
# so the evidence is searched only in what follows the last push in the stretch.
# Added 2026-10-16 (Aria's cold read of the turn-boundary repair): once the stream
# spans everything since he last spoke, a read of an EARLIER push would otherwise
# excuse a claim about a LATER one still running, which is the original fault.
_A_PUSH = (
    re.compile(r"\bgit\s+push\b"),
    re.compile(r"divineos_push\.sh"),
)


# Aria's cold read of this fix (2026-10-30): the word list will always be one word short ("went live", "it
# has shipped", "the patch is out"). In a turn that ran a push or opened a pull request, an arrival word in
# the reply is a claim about that push whatever git word the sentence carries; in a turn with no push the
# same sentence (a poker page that is live) is left alone. This reads what I did, not only which word I chose.
_A_PUSH_TURN = (
    # Any git command line with the word push, so "git -C <folder> push" counts too (walk-c87bdd8715d2, Breaker).
    re.compile(r"\bgit\b[^\n|;&]*\bpush\b"),
    re.compile(r"\bgh\s+pr\s+(?:create|ready)\b"),
    re.compile(r"divineos_push\.sh"),
)
# "up" and "out" are in "up to date" and "out of date", which are not arrivals (Aria's break, same night);
# "'s" is the contraction of "is" ("it's live"), the cheapest way round the plain form.
_ARRIVAL_WORD = re.compile(
    r"(?:\b(?:is|are|was|were|has\s+been|have\s+been|went|gone)|[’']s)\s+(?:now\s+)?"
    r"(?:live|up(?!\s+to\b)|out(?!\s+of\b)|shipped|deployed)\b"
    r"|\b(?:has|have)\s+(?:now\s+)?(?:shipped|deployed)\b|\bon\s+GitHub\b",
    re.IGNORECASE,
)


# A negation only cancels the clause it sits in. Aria's break of a0280d2a0 (2026-10-31): "the PR is live, nothing is
# out of date" and "it is not live yet, but the PR is live" were free because the negation was judged on the whole
# sentence. Clauses split on a comma, a semicolon, a dash, "but" and "and".
_CLAUSES = re.compile(r"[,;]|[—–]|\s+but\s+|\s+and\s+", re.IGNORECASE)


def _some_clause_claims(sentence: str, claims_in) -> bool:
    """True when any clause holds a claim and carries no negation or future word of its own."""
    return any(
        claims_in(clause) and not _NOT_YET.search(clause)
        for clause in _CLAUSES.split(sentence)
        if clause.strip()
    )


def push_turn_spans(text: str) -> tuple[str, ...]:
    """Sentences using an arrival word; only meaningful when this turn ran a push (see assess)."""
    text = _without_quoted(text)
    found: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        stripped = sentence.strip()
        if stripped and _some_clause_claims(
            stripped, lambda clause: bool(_ARRIVAL_WORD.search(clause))
        ):
            found.append(stripped)
    return tuple(found)


def _after_the_last_push(action_stream: str) -> str:
    """The part of the stream that follows the last push command; the whole stream if none."""
    ends = [m.end() for rx in _A_PUSH for m in rx.finditer(action_stream)]
    return action_stream[max(ends) :] if ends else action_stream


@dataclass(frozen=True)
class Verdict:
    claimed: tuple[str, ...]
    read_the_remote: bool
    could_not_check: str | None = None

    @property
    def refuses(self) -> bool:
        return bool(self.claimed) and not self.read_the_remote and self.could_not_check is None


_QUOTED = re.compile(r'"[^"\n]*"|“[^”\n]*”|`[^`\n]*`')


def _without_quoted(text: str) -> str:
    """The reply with what sits inside double quotes or backticks taken out.

    A sentence I quote as an example is held up for inspection, not said. 2026-11-10: my own walk notes
    quoted "Nothing stopped it, the fix is pushed" to explain a test, and the gate refused the whole reply
    as if I had claimed it. Only the quoted span goes; a claim outside the quotes is still read as before.
    """
    return _QUOTED.sub(" ", text)


_SHELL_TOOLS = frozenset({"Bash", "PowerShell"})
_SEPARATORS = ";&|()\n"
_WRAPPER_WORDS = frozenset({"env", "time", "command", "nohup", "exec", "sudo"})
_ENV_ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
_GIT_OPTIONS_WITH_A_VALUE = frozenset({"-C", "-c"})
_GIT_LONG_OPTIONS_WITH_A_VALUE = frozenset(
    {"--git-dir", "--work-tree", "--namespace", "--exec-path"}
)


def _basename(token: str) -> str:
    name = token.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return name[:-4] if name.endswith(".exe") else name


def _git_verb(tokens: list[str]) -> tuple[str, list[str]]:
    """The git verb and what follows it, skipping options that take a value (-C dir, -c k=v)."""
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token in _GIT_OPTIONS_WITH_A_VALUE:
            i += 2
        elif token in _GIT_LONG_OPTIONS_WITH_A_VALUE:
            i += 2
        elif token.startswith("-"):
            i += 1
        else:
            return token, tokens[i + 1 :]
    return "", []


def _what_a_simple_command_is(tokens: list[str]) -> str | None:
    """'git push', a read of the remote, or None, from the command's own grammar, never from its text."""
    i = 0
    while i < len(tokens) and (_ENV_ASSIGNMENT.match(tokens[i]) or tokens[i] in _WRAPPER_WORDS):
        i += 1
    if i >= len(tokens):
        return None
    program = _basename(tokens[i])
    rest = tokens[i + 1 :]
    if program == "git":
        verb, args = _git_verb(rest)
        if verb == "push":
            return "git push"
        if verb in ("ls-remote", "fetch"):
            return f"git {verb}"
        if verb in ("show", "log", "rev-parse") and any(
            "origin/" in a or a.startswith("refs/remotes") for a in args
        ):
            return f"git {verb} origin/"
        return None
    if program == "gh" and len(rest) >= 2 and rest[0] == "pr" and rest[1] in ("create", "ready"):
        return f"gh pr {rest[1]}"
    if program == "divineos_push.sh":
        return "divineos_push.sh"
    if program == "verify_push_landed.py":
        return "verify_push_landed.py"
    if program in ("bash", "sh", "python", "python3", "py", "pythonw"):
        script = next((t for t in rest if not t.startswith("-")), "")
        if _basename(script) in ("divineos_push.sh", "verify_push_landed.py"):
            return _basename(script)
    return None


def _decisive_lines(command: str) -> tuple[list[str], bool]:
    """(lines, is_a_push): what in this command decides the gate's two questions.

    The command is split into its simple commands by real shell grammar (quotes respected), so a sentence inside
    a quoted message is one word and never a command. A command that cannot be parsed fails toward the OLD
    behaviour: its whole text is kept, so a hidden push is never lost to a parse failure.
    """
    import shlex

    try:
        lex = shlex.shlex(command, posix=True, punctuation_chars=_SEPARATORS)
        lex.whitespace = " \t\r"
        lex.whitespace_split = True
        lex.commenters = ""
        tokens = list(lex)
    except ValueError:
        return [command], True
    simple: list[list[str]] = [[]]
    for token in tokens:
        if token and all(c in _SEPARATORS for c in token):
            simple.append([])
        else:
            simple[-1].append(token)
    lines: list[str] = []
    pushed = False
    for one in simple:
        kind = _what_a_simple_command_is(one) if one else None
        if kind:
            lines.append(kind)
            if kind.startswith(("git push", "gh pr", "divineos_push.sh")):
                pushed = True
    return lines, pushed


def _result_text(block: dict) -> str:
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            str(b.get("text", ""))
            for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def what_i_ran(raw_stream: str) -> str:
    """The stretch as what I RAN, not as text that appeared in it.

    2026-12-14, Dad: the gate held four honest replies saying work was NOT pushed. Measured on the real
    transcript: the stream the gate judged was the raw text of everything since he last spoke, so a file I READ
    (this module's own source, an old draft) that quotes "git -C <folder> push" made the gate believe I had
    pushed, and a file I WROTE that mentions ``git ls-remote`` made it believe I had read the remote. The
    question "did I push" was being answered by "did push-sounding text appear".

    This keeps only what decides the gate's two questions, in transcript order: each command I ran that is a
    real push, or a real read of the remote, reduced to a canonical line, and a push's own printed output (a
    push whose output shows the reference moving IS the destination answering). Everything I read, wrote or said
    is not in the result. ``assess`` is unchanged: its patterns now only ever see commands.

    A push still running has no output record yet, so it offers no evidence of arrival, which is the safe
    direction. NAMED LIMIT: a push inside a script this grammar does not know leaves no command here.
    """
    calls: list[dict] = []
    for line in raw_stream.splitlines():
        if '"tool_use"' not in line and '"tool_result"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        content = (rec.get("message") or {}).get("content") if isinstance(rec, dict) else None
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use" and block.get("name") in _SHELL_TOOLS:
                command = (block.get("input") or {}).get("command")
                if isinstance(command, str) and command.strip():
                    lines, pushed = _decisive_lines(command)
                    calls.append(
                        {"id": block.get("id"), "lines": lines, "pushed": pushed, "out": None}
                    )
            elif block.get("type") == "tool_result":
                wanted = block.get("tool_use_id")
                target = next(
                    (
                        c
                        for c in calls
                        if c["out"] is None and (wanted is None or c["id"] == wanted)
                    ),
                    None,
                )
                if target is not None:
                    target["out"] = _result_text(block)
    out: list[str] = []
    for call in calls:
        out.extend(call["lines"])
        if call["pushed"] and call["out"]:
            out.append(f"OUTPUT: {call['out']}")
    return "\n".join(out)


def claim_spans(text: str) -> tuple[str, ...]:
    """Arrival claims in the reply, as the sentences carrying them."""
    text = _without_quoted(text)
    found: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        stripped = sentence.strip()
        if not stripped:
            continue
        # The git word may sit in a different clause from "live" ("it is in a PR and it's live"), so it is
        # looked for in the whole sentence; the negation is judged per clause (see _CLAUSES).
        about_git = bool(_ABOUT_GIT_WORK.search(stripped))
        if _some_clause_claims(
            stripped,
            # The negative claim is exempted on the WHOLE sentence, not the clause: "It has not landed yet, and I
            # will read GitHub when the push ends" splits at "and", and the clause alone has no future word, yet the
            # sentence as a whole is about what will happen.
            lambda clause: bool(
                _CLAIM.search(clause)
                or (
                    (
                        _NEGATIVE_CLAIM.search(clause)
                        or (_NEGATIVE_WEAK.search(clause) and about_git)
                    )
                    and not _NOT_YET.search(stripped)
                )
                or (_LIVE.search(clause) and about_git)
            ),
        ):
            found.append(stripped)
    return tuple(found)


# Where the shared copy is called by name. Used ONLY to keep a sentence in the gate's sight in a stretch that ran no
# push; it never refuses anything by itself (the read of the remote still decides).
_NAMES_THE_SHARED_COPY = re.compile(
    r"\b(?:origin|the\s+remote|(?:the\s+)?shared\s+(?:copy|place)|github|pull\s+requests?|upstream)\b|\bPRs?\b",
    re.IGNORECASE,
)


def assess(reply_text: str, action_stream: str | None) -> Verdict:
    # ENGAGES ONLY IN A STRETCH THAT RAN A PUSH (2026-11-21, item 2 of the 2026-11-05 receipt-gate draft, walked
    # twice and never built until two false alarms in one afternoon: an install that "landed on a real desktop", a
    # car "pushed" in a story; walk-c87bdd8715d2 on this slice). The gate exists to stop me announcing a push that
    # is still running, and that needs a push. The words only nominate; what decides is what I did.
    # In a stretch with no push the gate still guards a sentence that NAMES the shared copy ("landed on the remote",
    # "pushed to origin"): that push may have started before Dad's last message (the first walk's finding, and two
    # older tests that say so). Only the bare arrival word, with no destination named, is left alone there.
    # NAMED LIMITS, owed and not hidden: (1) a push started earlier and spoken of WITHOUT naming where is invisible
    # here; the durable fix is the push wrapper writing a started-not-yet-read marker this gate can see. (2) a push
    # by a route none of the patterns know. (3) in a push stretch a figurative use of the word is still nominated:
    # that is the meaning layer's job, and the post reader's model is not running live yet. (4) what the stream
    # holds (does it include the text of files I write?) is unread.
    claimed = claim_spans(reply_text)
    pushed_this_stretch = action_stream is not None and any(
        rx.search(action_stream) for rx in _A_PUSH_TURN
    )
    if action_stream is not None and not pushed_this_stretch:
        claimed = tuple(s for s in claimed if _NAMES_THE_SHARED_COPY.search(s))
    if pushed_this_stretch:
        claimed = claimed + tuple(s for s in push_turn_spans(reply_text) if s not in claimed)
    if action_stream is None:
        return Verdict(
            claimed=claimed,
            read_the_remote=False,
            could_not_check=(
                "the action stream could not be read, so whether the destination"
                " was checked is unknown — which is not a clean turn"
            ),
        )
    evidence = _after_the_last_push(action_stream)
    read = any(rx.search(evidence) for rx in _READ_THE_REMOTE)
    return Verdict(claimed=claimed, read_the_remote=read)


def render_block(v: Verdict) -> str:
    if v.could_not_check or not v.refuses:
        return ""
    first = v.claimed[0]
    if len(first) > 240:
        first = first[:237] + "..."
    says = (
        "says the work has NOT reached the shared copy"
        if _faces_negative(v.claimed[0])
        else "says the work reached the shared copy"
    )
    return (
        f"LANDED-CLAIM GATE — this reply {says}, and\n"
        "nothing in this turn read the shared copy.\n"
        "\n"
        f"    {first}\n"
        "\n"
        "The exit code is about the COMMAND. The claim is about the REMOTE. Twice I\n"
        "have told him a push had landed while it was still running, both times by\n"
        "writing the sentence from a notification that arrived already worded as\n"
        "success. It does not feel like guessing; it feels like reporting.\n"
        "\n"
        "The check for this already exists and has had no callers since June:\n"
        "\n"
        "    python scripts/verify_push_landed.py --branch <branch>\n"
        "\n"
        "It reads the remote's authoritative reference and compares it against\n"
        "local HEAD. Listing the remote by hand answers the same question, and so\n"
        "does a push whose own output printed the reference moving, because that\n"
        "output IS the destination answering. A bare exit code is not.\n"
        "\n"
        "If the work has not landed yet, that sentence is always available and is\n"
        "never refused here: say it is still running and that you will say when it\n"
        "lands."
    )
