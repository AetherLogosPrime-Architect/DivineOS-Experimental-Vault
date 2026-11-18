# The key-refund hook is declared non-gating (draft, 2026-11-17)

Follows `a_key_is_not_spent_by_a_push_that_never_lands_draft_2026-11-15.md`, which built the hook, and the Aether-reported fact that it is missing from the gate-remedy test's lists on my branch.

**The failure.** `tests/test_gate_deny_messages_name_remedy.py::test_the_dark_set_can_shrink_but_never_grow` fails on my branch: `refund-bypass-key-if-push-failed.sh` is "neither declared non-gating nor detectably refusing", so nothing checks whether it names a way out. It was already failing before any of tonight's patches (I did not touch the test file; origin/main's copy does not mention the hook; Aether's branch passes it 86 of 86).

**The question the test asks.** Does this hook ever refuse? I read every exit. All paths exit zero; the header says it "never blocks anything" and "every failure here is silent and leaves the key spent"; the only output is one line when it gives a key back. So it does not gate.

**The change.** Add the hook to `_NON_GATING_HOOKS` with its reason stated, in the style the other entries use (reason first, the walk named). One entry, no other edit.

**Not covered.** The test lists hooks by file name; a future change that makes this hook refuse would not trip it. The existing rule ("if it refuses in a fifth shape, teach the pattern") is the standing guard, and I rely on it.
