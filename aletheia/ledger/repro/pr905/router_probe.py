"""#905: the router's budget, order and scope, run for real with a real clock. usage: python -X utf8 -B router_probe.py <src of the PR head>"""
import sys, time, pathlib, tempfile, os
os.environ["HOME"] = tempfile.mkdtemp(prefix="rp905_"); os.environ["USERPROFILE"] = os.environ["HOME"]
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core import hook_router as hr
from divineos.core.hook_router import SurfaceOutcome
results = []
def case(name, ok, seen): results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + "\n        saw: " + str(seen)[:300], flush=True)
BASH = {"tool_name": "Bash", "tool_input": {"command": "gh pr merge 5"}}
def fast(name, refuse=False):
    return lambda p: SurfaceOutcome(name=name, refused=True, reason=f"{name} says no", state="spoke") if refuse else None
def slow(sec):
    return lambda p: (time.sleep(sec), None)[1]

# 1. RUN_FIRST order holds whatever order they were registered in
hr.clear("PreToolUse")
for n in ["aaa_other", "pr_create_gate", "zzz_other", "pr_merge_freshness", "his_voice_ends_the_turn", "pr_merge_gate"]:
    hr.register("PreToolUse", n, fast(n), tools="*")
order = hr.registered("PreToolUse")
case("1 the priority surfaces run first in their declared order, the rest keep registration order",
     order == ["his_voice_ends_the_turn", "pr_merge_gate", "pr_merge_freshness", "pr_create_gate", "aaa_other", "zzz_other"], order)

# 2. an irreversible gate the doorbell ran out of time for is a DENIAL, not a pass
hr.clear("PreToolUse")
hr.register("PreToolUse", "his_voice_ends_the_turn", slow(5), tools="*")      # first in line, and slow
hr.register("PreToolUse", "pr_merge_gate", fast("pr_merge_gate"), tools="*")      # guards a merge
hr.register("PreToolUse", "ordinary_surface", fast("ordinary_surface"), tools="*")
t0 = time.monotonic(); res = hr.dispatch("PreToolUse", BASH, surface_budget=1.5, event_budget=1.0); took = time.monotonic() - t0
refused = [o.name for o in res.refusals]; errored = [(o.name, (o.error or "")[:60]) for o in res.errored]
case("2 out of time before the merge gate: the merge is HELD (denied), the ordinary surface is only reported", "pr_merge_gate" in refused and all(n != "ordinary_surface" for n in refused) and any(n == "ordinary_surface" for n, _ in errored), f"took {took:.2f}s; refused={refused}; could-not-run={errored}")
case("2b the whole call ended near its budget (1.0 s), not after the 5 s the slow surface wanted", took < 2.5, f"{took:.2f}s")

# 3. the same call with time to spare passes the merge gate normally (the control)
hr.clear("PreToolUse")
hr.register("PreToolUse", "his_voice_ends_the_turn", fast("his_voice_ends_the_turn"), tools="*")
hr.register("PreToolUse", "pr_merge_gate", fast("pr_merge_gate"), tools="*")
res = hr.dispatch("PreToolUse", BASH, surface_budget=1.5, event_budget=5.0)
case("3 control: with time to spare nothing is denied", not res.refusals and not res.errored, f"refusals={[o.name for o in res.refusals]} errored={[o.name for o in res.errored]}")

# 4. a surface that raises on an irreversible gate is a denial too
hr.clear("PreToolUse")
hr.register("PreToolUse", "pr_merge_gate", lambda p: 1 / 0, tools="*")
res = hr.dispatch("PreToolUse", BASH, surface_budget=1.5, event_budget=5.0)
case("4 a merge gate that crashes HOLDS the merge", [o.name for o in res.refusals] == ["pr_merge_gate"], [(o.name, o.reason[:70]) for o in res.refusals])

# 5. a refusal from a surface on a command that is somebody's remedy is downgraded to a report, never dropped
hr.clear("PreToolUse")
hr.register("PreToolUse", "pre_tool_use_gate", fast("pre_tool_use_gate", refuse=True), tools=("Bash",))
res = hr.dispatch("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "divineos goal add 'x'"}}, surface_budget=1.5, event_budget=5.0)
said = [o.output for o in res.ran if o.output]
case("5 a remedy command is not refused by a gate, and the gate says so out loud", not res.refusals and any("[remedy]" in s for s in said), said)
res = hr.dispatch("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": "divineos goal add 'x' && rm -rf y"}}, surface_budget=1.5, event_budget=5.0)
case("5b ...but a remedy with other work chained behind it is refused", [o.name for o in res.refusals] == ["pre_tool_use_gate"], [o.name for o in res.refusals])

# 6. scope: for a tool OUTSIDE the old eight (Task) only the '*' surfaces fire
hr.clear("PreToolUse")
hr.register("PreToolUse", "wide", lambda p: SurfaceOutcome(name="wide", output="ran", state="spoke"), tools="*")
hr.register("PreToolUse", "default_scope", lambda p: SurfaceOutcome(name="default_scope", output="ran", state="spoke"))
hr.register("PreToolUse", "goal_scope", lambda p: SurfaceOutcome(name="goal_scope", output="ran", state="spoke"), tools=("Edit", "Write", "NotebookEdit", "Bash"))
for tool, want in (("Task", {"wide"}), ("Read", {"wide", "default_scope"}), ("Edit", {"wide", "default_scope", "goal_scope"}), ("WebFetch", {"wide"}), ("", {"wide", "default_scope", "goal_scope"})):
    res = hr.dispatch("PreToolUse", {"tool_name": tool, "tool_input": {}}, surface_budget=1.5, event_budget=5.0)
    got = {o.name for o in res.ran}
    case(f"6 tool {tool!r:10s} runs exactly the surfaces scoped to it (a payload with no tool name keeps every gate on)", got == want, sorted(got))
print(f"\n{sum(results)} of {len(results)} passed"); sys.exit(0 if all(results) else 1)
