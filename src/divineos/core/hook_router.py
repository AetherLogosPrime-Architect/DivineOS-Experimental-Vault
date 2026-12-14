"""Seven doorbells — one OS-side router behind each harness hook event.

Andrew 2026-06-30, the founding principle (via Aether's migration tracker):

    *"Make the hooks dumber so they can't be wrong; put the logic in the OS so
    the decision happens where the contract is. Replace the decision with
    structure so it makes the choice for you."*

Andrew 2026-08-06: *"you had a brilliant idea of consolidating the 100 hooks
to 7 hooks and routing the logic into the OS itself."*

## Why seven

The harness offers exactly seven hook event types. Measured 2026-08-06, all
100 registrations live under them: SessionStart 14, UserPromptSubmit 30,
PreCompact 1, PostCompact 1, PreToolUse 26, PostToolUse 11, Stop 17.

Seven is not a compression target chosen for tidiness. It is the number of
doors the building has. One doorbell per door; the OS decides who is behind it.

## The cost this design exists to pay for

100 separate hook files have one virtue worth protecting: **a bug in one
affects exactly one surface.** The blast radius is naturally tiny. A router
inverts that — one bug could break every surface on an event.

So fault isolation is not a feature here, it is the whole architecture:

* **Every surface runs in its own guard.** A surface that raises is recorded in
  the result and skipped. It can never take another surface down with it.
* **No short-circuit on refusal.** Every surface runs even after one has
  refused, and all refusals are reported together. Short-circuiting would hide
  the second reason behind the first — and this substrate has spent days
  finding failures that hid behind other failures.
* **A router-level crash still exits 0.** A broken doorbell must never block
  work; that is the same fail-open contract every hook already has.

## The third word

``RouterResult.errored`` lists surfaces that raised. A surface that could not
run is not a surface that passed, and the result keeps those separate from
``refusals`` (ran, said no) and ``ran`` (ran, said nothing). Three states,
because two would let "the check crashed" render as "the check was fine" —
which is the single defect class this substrate has found most often.

## Migration is incremental, on purpose

The router coexists with the existing `.sh` hooks. Surfaces move one at a
time; a hook file is deleted only once its replacement is proven live. A
big-bang cutover of 100 hooks is precisely the shape that leaves a silent hole
nobody notices for a fortnight — see the cross-substrate emitter, dead from
2026-07-21 because one delegate line vanished from a regenerated file.
"""

from __future__ import annotations

import json
import os
import time
import traceback
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

# The seven doors. Measured from .claude/settings.json 2026-08-06; this tuple
# is the authority the router validates against, so an unknown event is a
# loud error rather than a silent no-op.
#: Bytes of hook output the harness will actually inline. Above this it keeps
#: roughly the first 2KB as a preview and writes the rest to a file, and in the
#: measurement that produced this number not one of those files was ever
#: opened. Same threshold scripts/check_hook_output_fits.py enforces at commit
#: time; the two agree because they are describing one harness behaviour, not
#: two policies. Andrew 2026-09-06: "you see 87% of text reaching you truncated
#: and you think.. this is just fine.."
DELIVERY_BUDGET = 10_000
#: Bytes held back from the budget, only when something is cut, so the notice that names the cut can itself arrive.
TOOL_LANES = (
    "PreToolUse",
    "PostToolUse",
)  # the lanes where plain stdout is recorded and not shown; the nested form is
JSON_HEADROOM = 150  # the wrapper's own bytes; the escaping is not guessed at, the encoded size is checked and repacked
NOTICE_RESERVE = 400
#: How many cut surfaces the notice names before it counts the rest, and how much of one name it keeps. Together with
#: the reserve these guarantee the notice cannot outgrow the room made for it.
NOTICE_NAMES = 8
NOTICE_NAME_CHARS = 32

EVENTS: tuple[str, ...] = (
    "SessionStart",
    "UserPromptSubmit",
    "PreCompact",
    "PostCompact",
    "PreToolUse",
    "PostToolUse",
    "Stop",
)


@dataclass
class SurfaceOutcome:
    """What one surface did. ``refused`` blocks; ``error`` means it could not run."""

    name: str
    output: str = ""
    refused: bool = False
    reason: str = ""
    error: str | None = None
    # Some PreToolUse hooks refuse via the harness JSON permission-decision
    # rather than exit 2. Both work — they are different WIRE PROTOCOLS, and
    # the protocol is behaviour. A migration that silently swaps one for the
    # other has changed how the refusal lands even though the decision is
    # identical. Found migrating require-briefing.sh, which denies via JSON
    # while must-read-gate.sh denies via exit 2 (Aria 2026-08-06).
    json_deny: bool = False

    # DECLARED, NEVER INFERRED (Aria 2026-08-25). Three states, and the router
    # must never guess between the last two:
    #
    #   "spoke"        ran and produced output
    #   "nothing-to-say"  ran, did its job, correctly returned nothing
    #   "could-not-run"   failed, and whatever it guards went unguarded
    #
    # Her finding, from migrating detect-correction: a check whose real work is
    # a SIDE EFFECT contributes nothing to the concatenated stdout even when it
    # worked perfectly. From outside that is byte-identical to a check that
    # failed quietly. So emptiness carries no health information at all, and a
    # gate that reads it as either success or failure is wrong about that
    # check.
    #
    # This closes the half of the fourth invariant I had missed. I had it as "a
    # check that cannot run must not report success." The other half is "a
    # check that ran perfectly must be allowed to say nothing" -- and the only
    # way to hold both is for the check to SAY WHICH, because no amount of
    # looking at an empty string can tell them apart.
    #
    # Defaults to None, meaning undeclared. Undeclared is not a fourth state --
    # it is the migration frontier, and it is reported as such rather than
    # silently sorted into one of the three.
    state: str | None = None


@dataclass
class RouterResult:
    """Aggregate of every surface for one event.

    ``ran``, ``refusals`` and ``errored`` are deliberately three lists rather
    than a pass/fail pair. A surface that crashed did not pass.
    """

    event: str
    ran: list[SurfaceOutcome] = field(default_factory=list)
    refusals: list[SurfaceOutcome] = field(default_factory=list)
    errored: list[SurfaceOutcome] = field(default_factory=list)
    #: Surfaces whose page `_collapse_repeats` recorded as shown in THIS dispatch (new or changed content). If the
    #: packing then cuts one, its record is forgotten, so the next turn sends the page in full and not a pointer to
    #: text I never received. A page that collapsed to a pointer was recorded on an earlier turn and is not here.
    recorded_now: set[str] = field(default_factory=set)

    # NOTE: _arm_must_read_for_errors (below) is what stops `errored` from
    # being wallpaper. Reporting it was never the missing piece — it has been
    # reported correctly, in the right words, to stderr, and read past.

    @property
    def blocked(self) -> bool:
        return bool(self.refusals)

    def stdout(self) -> str:
        """Everything the surfaces wanted to say, in registration order."""
        return "\n".join(o.output for o in self.ran if o.output.strip())

    def deliverable(self, budget: int = DELIVERY_BUDGET) -> tuple[str, list[str]]:
        """What actually reaches me, and the names of what did not.

        THE CONSTRAINT THIS EXISTS FOR, found 2026-09-08 by consolidating and
        watching the byte-checker fail: the harness budgets delivery PER HOOK
        OUTPUT. Above roughly ten thousand bytes it stops inlining, keeps about
        two kilobytes as a preview, and writes the rest to a file nobody opens.
        Six hooks each under the cap were all delivered whole; one hook
        carrying all six is a preview and a discarded file.

        So consolidation does not create the shortage -- it MAKES THE SHORTAGE
        HONEST. Measured 2026-09-06, before any of this: 87 percent of hook
        text written was already being persisted and never read. Spread across
        many hooks that overflow was invisible, because each one passed its own
        check while the total was far past what reached me.

        WHOLE SURFACES, NEVER A MID-SENTENCE CUT. A prime sliced in half is
        worse than one that is absent and says so: the half that arrives reads
        as the whole rule. So surfaces are packed intact, in registration
        order, and whatever does not fit is NAMED rather than silently dropped.

        Registration order is therefore priority order, and that is now a real
        decision rather than an incidental one.
        """
        kept: list[str] = []
        withheld: list[str] = []
        used = 0
        for outcome in self.ran:
            text = outcome.output
            if not text.strip():
                continue
            cost = len(text.encode("utf-8")) + 1
            if used + cost > budget:
                withheld.append(outcome.name)
                continue
            kept.append(text)
            used += cost
        return "\n".join(kept), withheld

    def stderr(self) -> str:
        """Refusals first, then any surface that could not run.

        Errors are reported even though they do not block. A surface failing
        silently is how a check that never ran becomes indistinguishable from
        a check that passed.
        """
        parts: list[str] = []
        for o in self.refusals:
            parts.append(f"BLOCKED by {o.name}: {o.reason}")
        if self.refusals and self.event == "Stop":
            # A Stop refusal arrives after the reply already reached him, so
            # every one carries the append-only instruction -- appended here,
            # once, so no surface author has to remember it.
            from divineos.core.retry_scope import with_retry_scope

            parts = [with_retry_scope("\n".join(parts))]
        for o in self.errored:
            parts.append(
                f"[router] surface {o.name} COULD NOT RUN: {o.error} "
                "— this is not the same as it passing."
            )
        return "\n".join(parts)

    def exit_code(self) -> int:
        """2 blocks the tool call; 0 allows. Errors never block.

        SUPERSEDED 2026-12-04: a Stop refusal BLOCKS again, the same as main and as Aether's seat. Dad, 3:06 PM:
        it is block, or do not block and build an automated channel; a warning does nothing ("you cannot warn
        water"). The 2026-09-22 reason for making Stop advisory was the second copy of a reply; main now answers that
        another way: a Stop refusal asks for an addition only (retry_scope, #671), and the no-fix gate no longer
        re-judges a sentence it already refused (Aether's bound). The history below is kept, and it is no longer
        what this function does.

        (HISTORY) STOP REFUSALS WERE ADVISORY AS OF 2026-09-22, by Andrew, twice. First:
        *"whatever guard that is? deactivate it until we can fix it."* Then,
        after I disabled one guard and it happened again through a different
        one: *"i told you to deactivate the guard.. so this is half of the
        problem.. i ask for something.. it gets acknowledged.. said its done..
        and its not."*

        He was right both times and my first repair was the wrong size. I
        turned off the single surface he had just been bitten by, which was
        treating an instance as the class — the exact fault the whole day has
        been about.

        THE CLASS: a blocking refusal at Stop cannot be satisfied without
        recomposing, because the reply is already written. The retry guidance
        says send only the delta, and then the OTHER Stop surfaces demand a
        shape the delta alone cannot make — a three-room reply needs its work
        block, an addressed-to-him check needs his words back. So the body
        returns, and he reads a post he has already read. Every refusal in that
        corridor costs him a second copy, and there are fourteen doors in it.
        Disabling them one at a time is whack-a-mole with his attention as the
        currency.

        Nothing is silenced. Every finding still prints to stderr and I still
        read it — the difference is that I carry it into the NEXT reply instead
        of rebuilding this one at him. The check keeps its eyes and loses its
        teeth, which is the correct trade when the teeth close on him rather
        than on me.

        PreToolUse refusals are untouched and still block. Those land on my
        tools before an action commits, which is where a gate belongs. This is
        narrow on purpose: the fault is not that gates refuse, it is that
        refusing AFTER the words exist has no exit that does not charge him.
        """
        return 2 if self.refusals else 0


# event -> [(surface_name, callable)]. Populated by register().
_Surface = Callable[[dict], "SurfaceOutcome | None"]

_ARM_ERRORS = (OSError, ImportError, TypeError, ValueError)


def _arm_must_read_for_errors(result: "RouterResult", event: str) -> None:
    """A check that could not run arms a must-read, so the NEXT tool stops.

    Andrew 2026-08-25, resolving a design question I had put to Aria and could
    not answer:

        "a loud alarm that doesnt block becomes wallpaper.. while not blocking
        is understood, the block should be (if there is one) to stop you until
        you read the warning. so a simple gate that just says.. an alarm has
        gone off.. did you see it? otherwise you will breeze right past it
        every time"

    I had framed the question as what the GATE returns -- deny or pass -- and
    both answers were bad. Deny on any cannot-tell means one flaky import
    wedges every tool call and gets bypassed inside a day. Pass means the
    painted door with extra steps. He moved the block off the CONDITION and
    onto the READING: the work is never refused, and proceeding-without-having-
    looked is.

    The router was already the failure he describes. `errored` has always been
    reported, in the right words -- "COULD NOT RUN ... this is not the same as
    it passing" -- to stderr, one line under a comment that says errors never
    block. Correct language, zero stopping power. I read past it all session.

    Read-once dedup lives in require_read and is what keeps this from becoming
    the thing it fixes: the same failure arms once and is then quiet about that
    content. Its own docstring: "a must-read on everything is worse than no
    must-read at all, because it teaches me that blocking screens are things
    you clear rather than things you read."

    Fails silent by necessity, not by preference: this runs on the exit path of
    every hook, and an arming failure must not convert a report into a crash.
    The cost is one un-armed notice; the stderr line still prints either way.
    """
    # DECLARED failures count too, not only raised ones (Aria 2026-08-25).
    # A surface that catches its own exception and returns a could-not-run
    # state never lands in `errored`, so arming on `errored` alone would have
    # missed exactly the population she named -- the quiet failure that looks
    # like a quiet success.
    declared = [o for o in result.ran if o.state == "could-not-run" and o not in result.errored]
    unable = list(result.errored) + declared
    if not unable:
        return
    try:
        from divineos.core.must_read import require_read

        body = "\n\n".join(
            f"## {o.name} could not run\n\n{o.error or '(no detail given)'}" for o in unable
        )
        require_read(
            key=f"surface-could-not-run:{event}",
            content=(
                f"# A check did not run on {event}\n\n"
                f"{body}\n\n"
                "This is NOT the same as it passing. Whatever that check "
                "guards went unguarded for this call.\n\n"
                "Nothing is being refused. The only thing blocked was "
                "proceeding without having seen this."
            ),
            reason=f"{len(result.errored)} surface(s) could not run on {event}",
        )
    except _ARM_ERRORS:
        pass


_REGISTRY: dict[str, list[tuple[str, _Surface]]] = {e: [] for e in EVENTS}


def register(event: str, name: str, fn: _Surface) -> None:
    """Attach a surface to an event. Order of registration is order of run."""
    if event not in _REGISTRY:
        raise ValueError(f"unknown hook event {event!r}; known: {', '.join(EVENTS)}")
    if any(n == name for n, _ in _REGISTRY[event]):
        raise ValueError(f"surface {name!r} already registered for {event}")
    _REGISTRY[event].append((name, fn))


def registered(event: str) -> list[str]:
    """Surface names attached to ``event``, in run order."""
    return [n for n, _ in _REGISTRY.get(event, [])]


def clear(event: str | None = None) -> None:
    """Drop registrations. Tests only — never called from a doorbell."""
    if event is None:
        for e in _REGISTRY:
            _REGISTRY[e] = []
    else:
        _REGISTRY[event] = []


def fires_log_path() -> Path:
    """Where one line per surface per dispatch is appended; the override is for tests.

    The seat's own home, asked of the one function that knows it (`divineos_home()`, which honours `DIVINEOS_HOME` first
    and then the checkout's marker). It used to rebuild `~/.divineos` by hand, so both seats wrote one file in one home
    (walk-3c690b0c47bb). The guarantee is per HOME: two checkouts resolving to one marker still share one file.
    """
    override = os.environ.get("DIVINEOS_HOOK_FIRES_LOG")
    if override:
        return Path(override)
    from divineos.core.paths import divineos_home

    return divineos_home() / "hook_fires.jsonl"


def _record_fires(
    event: str,
    rows: list[tuple[str, str]],
    cost: dict[str, int] | None = None,
) -> None:
    """Append what each surface did. Fails soft: a record that cannot be written
    must never block a dispatch, and the gap shows up as a missing line.

    The ledger's own GATE_FIRE events saw two of seventy-seven hooks on 2026-11-01,
    so a before-and-after comparison built on them would read "nothing changed"
    after a gate went silent. This is the instrument that can see every surface.

    ``cost`` (2026-12-14, walk-3c690b0c47bb): bytes the surface would have cost, written as ``bytes``, only on a
    ``withheld`` row. A surface never DECLARES ``withheld``; the router writes it from ``main()`` after the final
    packing, beside the ``spoke`` row the same dispatch already wrote for that surface. Written, not read: nothing
    counts these rows yet, so a count of cuts needs that reader before anyone calls the cut countable.
    """
    if not rows:
        return
    try:
        path = fires_log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        now = round(time.time(), 3)
        seat = _dispatching_seat()
        with path.open("a", encoding="utf-8") as fh:
            for name, state in rows:
                row: dict[str, object] = {
                    "t": now,
                    "event": event,
                    "surface": name,
                    "state": state,
                    "seat": seat,
                }
                if cost is not None and name in cost:
                    row["bytes"] = cost[name]
                fh.write(json.dumps(row) + "\n")
    except OSError:
        return


def _dispatching_seat() -> str | None:
    """The seat that dispatched, from the checkout's own data home, or None when it cannot be told.

    The log's default home is shared by both seats, so a row with no seat cannot say whose surfaces were dropped
    (walk-eceda14a13c5). A lookup that fails is a real null and never a guessed name, and it never costs the row.
    """
    try:
        from divineos.core import sibling_audit_rounds

        return sibling_audit_rounds.this_seat()
    except Exception:  # noqa: BLE001 - the row is still written, with the seat said to be unknown
        return None


def fires_by_seat(rows: list[dict]) -> dict[str, list[dict]]:
    """Group fire rows by the seat that wrote them. A row with no seat, or a null one, is ``unknown``.

    Never credited to either seat: rows from before the tag cannot be told apart, and inventing which seat wrote them
    would flatter whichever count it landed in.
    """
    grouped: dict[str, list[dict]] = {"unknown": []}
    for row in rows:
        seat = row.get("seat")
        grouped.setdefault(seat if isinstance(seat, str) and seat else "unknown", []).append(row)
    return grouped


def dispatch(event: str, payload: dict) -> RouterResult:
    """Run every surface for ``event``. One failure never stops the rest.

    This function is the load-bearing piece the whole consolidation rests on,
    so it does the least possible: iterate, isolate, collect. No surface can
    see another's result, and none can prevent another from running.
    """
    result = RouterResult(event=event)
    if event not in _REGISTRY:
        result.errored.append(SurfaceOutcome(name="<router>", error=f"unknown event {event!r}"))
        return result

    # IS THIS COMMAND SOMEBODY'S WAY OUT? Asked ONCE, here, rather than by each
    # gate about itself. Nineteen gates each knew their own exit and none knew
    # anyone else's, so gate A blocked the command gate B had just prescribed
    # and neither was wrong from inside its own scope. Andrew 2026-08-18: "no
    # gate should ever be blocking its own remedy."
    #
    # The shell version skipped the whole hook. This suppresses REFUSALS only
    # and lets reporting surfaces still speak -- a deliberate difference, named
    # rather than smuggled. Refusing is the only thing a gate does that can
    # deadlock me; a surface that merely says something cannot trap anyone, and
    # silencing it would lose information for no safety gained.
    remedy = False
    if event == "PreToolUse" and (payload.get("tool_name") or "") == "Bash":
        try:
            from divineos.core.remedy_allowlist import is_remedy

            remedy = is_remedy((payload.get("tool_input") or {}).get("command") or "")
        except Exception:  # noqa: BLE001 — fail toward gates-behave-normally
            remedy = False

    fired: list[tuple[str, str]] = []
    for name, fn in _REGISTRY[event]:
        try:
            outcome = fn(payload)
        except Exception as exc:  # noqa: BLE001 — isolation IS the design
            result.errored.append(
                SurfaceOutcome(
                    name=name,
                    error=f"{type(exc).__name__}: {exc}",
                )
            )
            fired.append((name, "errored"))
            continue
        if outcome is None:
            fired.append((name, "none"))
            continue
        if outcome.error is not None:
            result.errored.append(outcome)
            fired.append((outcome.name, "errored"))
        elif outcome.refused:
            if remedy:
                fired.append((outcome.name, "refused-downgraded"))
                # Somebody's prescribed exit. The refusal is DOWNGRADED to a
                # report rather than dropped -- the gate's claim was not wrong,
                # it simply may not stand in front of another gate's remedy,
                # and a silent allowlist rots into an unexamined hole.
                from divineos.core.remedy_allowlist import note_pass_through

                note_pass_through(
                    outcome.name, (payload.get("tool_input") or {}).get("command", "")
                )
                result.ran.append(
                    SurfaceOutcome(
                        name=outcome.name,
                        state="spoke",
                        output=(
                            f"[remedy] {outcome.name} would have refused this, but the "
                            "command is a way out some gate prescribed, so it stands aside."
                        ),
                    )
                )
                continue
            # No break. Every surface still runs; every refusal is reported.
            result.refusals.append(outcome)
            fired.append((outcome.name, "refused"))
        else:
            result.ran.append(outcome)
            fired.append((outcome.name, outcome.state or "undeclared"))
    _record_fires(event, fired)
    return result


@dataclass(frozen=True)
class CollapsePolicy:
    """How one UserPromptSubmit surface may be collapsed when it repeats.

    ``kind`` is "residual" (a rule rides it: collapse, keep ``residual``),
    "info" (information only: collapse bare, ``why`` says so) or "never"
    (always delivered whole, ``why`` says why). ``why`` must be a real
    sentence -- an exemption that costs nothing becomes the hollow escape.
    """

    kind: str
    why: str
    residual: str = ""


COLLAPSE_POLICY: dict[str, CollapsePolicy] = {
    "self_demotion_prime": CollapsePolicy(
        kind="residual",
        why=(
            "Carries a rule about promises. It was the same 3,239 characters on "
            "twelve turns running, so it collapses, but the one question it "
            "exists to ask survives every collapse."
        ),
        residual=(
            "Before any promise to him: does it name the structure that will "
            "carry it? A promise without one is the only thing wrong with it."
        ),
    ),
    "still_owed_to_him": CollapsePolicy(
        kind="residual",
        why=(
            "His open asks, verbatim. Printed identically every turn it became "
            "the wallpaper he named; collapsed, the list returns whole whenever "
            "any row changes, and the fact that rows are open never disappears."
        ),
        residual="His asks are still open in the ledger; the list re-emits whole when one changes.",
    ),
    "operator_asks": CollapsePolicy(
        kind="info",
        why=(
            "A listing of open asks recorded elsewhere. Information about state; "
            "suppressing a repeat costs that turn's copy and nothing else."
        ),
    ),
    "sibling_correction": CollapsePolicy(
        kind="info",
        why=(
            "Retrieval keyed to the prompt, so it changes whenever the matches "
            "change; an identical repeat is the same retrieval and adds nothing."
        ),
    ),
    "memory_link": CollapsePolicy(
        kind="info",
        why=(
            "What the past says about this prompt, retrieved from the prompt and "
            "the recent turns, so it changes whenever they do. An identical "
            "repeat is recall already read this session; collapsing it loses no "
            "memory of him."
        ),
    ),
    "auto_goal": CollapsePolicy(
        kind="never",
        why=(
            "Fires once to set a goal from his message and then goes quiet; it "
            "does not repeat, and collapsing an action notice could hide one."
        ),
    ),
    "correction_marker": CollapsePolicy(
        kind="never",
        why=(
            "Announces that his message was filed as a correction. Each one is "
            "a distinct event about a distinct message and must arrive whole."
        ),
    ),
    "pre_response_context": CollapsePolicy(
        kind="never",
        why=(
            "Already dedups each of its own parts internally with residuals; "
            "collapsing it again at the router would hide which part changed."
        ),
    ),
    "arrival_control_prompt": CollapsePolicy(
        kind="never",
        why=(
            "Prints a one-time word, once, only while the arrival control is armed. The word is the whole "
            "point: collapsing it to a pointer would make a lane look dead when only the copy was shortened."
        ),
    ),
    "context_heartbeat": CollapsePolicy(
        kind="never",
        why=(
            "Reports the live context level, which is the one thing that must "
            "never read as unchanged when it has moved toward the threshold."
        ),
    ),
    "answer_at_the_table": CollapsePolicy(
        kind="never",
        why=(
            "One short line that is empty unless a game table is live, telling me where "
            "the answer goes. Dad had to say it three times, so a missed table is the cost of "
            "collapsing it, and collapsing 190 characters saves nothing worth that."
        ),
    ),
    "stop_runs_killed": CollapsePolicy(
        kind="never",
        why=(
            "An alarm that the Stop checks are being killed before they finish, "
            "so their silence is not a pass. A collapsed alarm about checks not "
            "running is the same silence it exists to break."
        ),
    ),
    "collect_aletheia": CollapsePolicy(
        kind="never",
        why=(
            "The carrying of Aletheia's letters. A copy that fails must never be "
            "collapsed into silence; the line is one short sentence per message, "
            "so it is kept whole rather than risk hiding a failed carry."
        ),
    ),
}


def _collapse_repeats(result: "RouterResult") -> None:
    """A surface that says exactly what it said last turn says so in one line.

    Andrew, 2026-09-23, after being shown the measurement: *"yes and it has
    sat like that.. for months.. after me telling you to fix it.."*

    Measured that day on twelve of his messages: he typed 2,588 characters and
    the prompt hooks put 207,494 beside them, so he was 1.2% of what reached
    me. Most of the rest was byte-identical to the turn before -- one prime
    alone was the same 3,239 characters twelve times running. By my own
    recorded law (knowledge afca38e1), identical content every turn becomes
    furniture whatever its quality, so the repetition was not reinforcement.
    It was volume, and the volume was drowning him.

    ``context_dedup`` already did this, but only for surfaces that remembered
    to call it. So the router does it -- but not blindly. Aria 2026-08-17 and
    the dedup contract test hold the lesson: a surface carrying a RULE that is
    collapsed to a hash line takes the rule with it, and the next reply is
    composed without it. So every surface on his turns is classified in
    ``COLLAPSE_POLICY``: collapse keeping a residual (a rule), collapse bare
    (information only, with the sentence saying so), or never. A surface that
    is not classified is delivered whole, AND ``test_hook_router`` fails until
    it is classified -- so a new surface can neither forget dedup nor be
    collapsed without anyone deciding what of it must survive.

    WHAT IS KEPT: anything that changed re-emits in full, because a change is
    information; and ``on_compaction`` clears the memory, so a pointer never
    points at text the compaction ate. Text that is already a dedup pointer is
    left alone rather than wrapped in a second one.
    """
    try:
        from divineos.core.context_dedup import should_emit
    except ImportError:
        return  # fail-soft: without dedup the surfaces arrive whole, as before
    for outcome in result.ran:
        policy = COLLAPSE_POLICY.get(outcome.name)
        if policy is None or policy.kind == "never":
            continue
        text = outcome.output
        if not text.strip() or "re-emit suppressed" in text:
            continue
        emit, pointer = should_emit(
            f"router:{outcome.name}", text, residual=policy.residual or None
        )
        if emit:
            result.recorded_now.add(outcome.name)
        elif pointer:
            outcome.output = pointer


def _forget_the_cut(result: "RouterResult", withheld: list[str]) -> None:
    """A page recorded as shown this dispatch and then cut was not shown: forget its record (walk-3ef5047d4bd8).

    Only what THIS dispatch recorded (Aether's pin), so a page delivered earlier is never erased by a cut elsewhere.
    Says so on stderr when it pops one, and says so when it could not; a failure here leaves the second loss in place
    and must not be silent.
    """
    cut = [name for name in withheld if name in result.recorded_now]
    if not cut:
        return
    try:
        from divineos.core.context_dedup import forget
    except ImportError:
        return  # fail-soft, as _collapse_repeats is: without dedup nothing was recorded either
    import sys

    for name in cut:
        try:
            if forget(f"router:{name}"):
                print(
                    f"[router] forgot the record of the cut page {name}: it will be sent whole.",
                    file=sys.stderr,
                )
        except Exception as exc:  # noqa: BLE001 - said aloud, never swallowed: the second loss stays in place
            print(f"[router] could not forget the cut page {name}: {exc}", file=sys.stderr)


def withheld_notice(withheld: list[str]) -> str:
    """The one line, in the text I read, naming the surfaces the packing cut. Never longer than the reserve minus a newline.

    Names only: it recovers the fact of a cut and not the surface (Hawking, walk-4d13be7565df), and a surface cut every
    turn is lost until the lane is trimmed or reordered. Capped at NOTICE_NAMES names of NOTICE_NAME_CHARS characters
    and then counted, so its size is bounded by construction and not by hope.
    """
    shown = [name[:NOTICE_NAME_CHARS] for name in withheld[:NOTICE_NAMES]]
    rest = len(withheld) - len(shown)
    tail = f" and {rest} more" if rest else ""
    notice = (
        f"[router] withheld over the delivery budget, did not arrive: {', '.join(shown)}{tail}."
    )
    return notice[: NOTICE_RESERVE - 1]


def _compose(result: RouterResult, budget: int) -> tuple[str, list[str]]:
    """Pack the surfaces into the budget and add the one-line notice naming what the packing cut.

    Two passes, because the notice competes for the budget it reports on, and a fixed reserve unwinds that loop in one
    extra pass (walk-4d13be7565df, Hofstadter, Dijkstra). Pure: it forgets nothing, so a repack can run it again.
    """
    out, withheld = result.deliverable(budget)
    if withheld:
        out, withheld = result.deliverable(budget - NOTICE_RESERVE)
        notice = withheld_notice(withheld)
        out = f"{out}\n{notice}" if out else notice
    return out, withheld


def _wrapped(event: str, out: str, deny: dict | None = None) -> str:
    """The nested form: one JSON object, additionalContext carrying the text, the deny beside it when there is one.

    ensure_ascii off, because the default turns every em dash into six bytes and a lane packed to the cap would leave it
    once wrapped (measured: 38 bytes raw, 73 default, 43 off; walk-30521e3c1065, Knuth).
    """
    import json as _json

    body: dict = {"hookEventName": event}
    if deny:
        body.update(deny)
    if out:
        body["additionalContext"] = out
    return _json.dumps({"hookSpecificOutput": body}, ensure_ascii=False)


def main(event: str, payload: dict) -> int:
    """Doorbell entry point. Prints, returns the exit code, never raises.

    A router that crashes must not block work — same fail-open contract the
    hooks already carry.
    """
    import sys

    try:
        result = dispatch(event, payload)
    except Exception:  # noqa: BLE001 — a broken router must never wall me in
        print(f"[router] dispatch crashed for {event}:", file=sys.stderr)
        print(traceback.format_exc()[:800], file=sys.stderr)
        return 0

    if event == "UserPromptSubmit":
        _collapse_repeats(result)
    json_refusals = [o for o in result.refusals if o.json_deny]
    tool_lane = event in TOOL_LANES
    # The tool lanes are printed as one JSON object, and JSON escapes newlines and quotes, so the packing leaves room
    # for it and the encoded size is checked below (Knuth, walk-30521e3c1065).
    budget = DELIVERY_BUDGET - (JSON_HEADROOM if tool_lane else 0)
    out, withheld = _compose(result, budget)
    wire = None
    if tool_lane and (out or json_refusals) and (json_refusals or not result.refusals):
        reasons = "\n\n".join(f"{o.name}: {o.reason}" for o in result.refusals)
        deny = (
            {"permissionDecision": "deny", "permissionDecisionReason": reasons}
            if json_refusals
            else None
        )
        wire = _wrapped(event, out, deny)
        for _ in range(3):
            over = len(wire.encode("utf-8")) - DELIVERY_BUDGET
            if over <= 0:
                break
            budget -= over + 64
            out, withheld = _compose(result, budget)
            wire = _wrapped(event, out, deny)
        if len(wire.encode("utf-8")) > DELIVERY_BUDGET:
            print(
                f"[router] the {event} wire is {len(wire.encode('utf-8'))} bytes, over the delivery budget of "
                f"{DELIVERY_BUDGET}, and could not be brought under it by repacking (a refusal reason is not packed text).",
                file=sys.stderr,
            )
    if withheld:
        # One row per surface the FINAL packing cut, so a cut can be counted per lane. dispatch() wrote its rows before
        # any packing, which is why a dropped surface stayed `spoke`; only this place knows what was cut. Written after
        # the repack loop so it records what the last pack cut and not an earlier try (Aether 7a6aea4f3, walk-3c690b0c47bb).
        _record_fires(
            event,
            [(name, "withheld") for name in withheld],
            cost={
                o.name: len(o.output.encode("utf-8")) + 1 for o in result.ran if o.name in withheld
            },
        )
    _forget_the_cut(result, withheld)
    if wire is not None:
        print(wire)
    elif out:
        print(out)
    if withheld:
        # The stderr copy stays as the record for anyone reading the hook's own log. It was never what I read: a
        # non-blocking hook's stderr does not reach me, so "named, never silently dropped" was true in the router's
        # game and false in mine (walk-4d13be7565df, Wittgenstein). The notice above is the one I read.
        print(
            f"\n[router] {len(withheld)} surface(s) withheld, over the delivery "
            f"budget: {', '.join(withheld)}. Not silent, not delivered.",
            file=sys.stderr,
        )

    # A refusal from a surface that used the JSON permission-decision protocol
    # must still speak JSON. Migrating a hook changes WHERE the decision is
    # made, never HOW it lands — the wire protocol is part of the behaviour
    # the migration promises to preserve.
    #
    # If several surfaces refuse and any of them wants JSON, the JSON carries
    # every reason. Losing the exit-2 reasons here would be the short-circuit
    # this router exists to avoid, moved one layer out.
    if json_refusals:
        if not tool_lane:
            reasons = "\n\n".join(f"{o.name}: {o.reason}" for o in result.refusals)
            print(
                _wrapped(
                    event,
                    "",
                    {"permissionDecision": "deny", "permissionDecisionReason": reasons},
                )
            )
        # Errors still reported; they never block.
        errs = "\n".join(
            f"[router] surface {o.name} COULD NOT RUN: {o.error} "
            "— this is not the same as it passing."
            for o in result.errored
        )
        if errs:
            print(errs, file=sys.stderr)
        return 0

    _arm_must_read_for_errors(result, event)

    err = result.stderr()
    if err and event == "Stop" and result.refusals:
        # A send-back is not a prompt, so the table never shows me the count on it, and the game-walk of the
        # count named that as its leak: the turns the gates cause are the turns the line was missing from.
        # The same one function the table calls, appended to the same send-back; a failure here costs the
        # line and nothing else (Aether's walk-60485cd4f39c, carried by walk-8cb195c256b6).
        try:
            from divineos.core.my_posts_since_his_last import table_text

            path = payload.get("transcript_path")
            if path:
                err += "\n\n" + table_text(str(path), began_from="notice")
        except Exception:  # noqa: BLE001 -- the send-back must still arrive whole
            pass
    if err:
        print(err, file=sys.stderr)
    return result.exit_code()
