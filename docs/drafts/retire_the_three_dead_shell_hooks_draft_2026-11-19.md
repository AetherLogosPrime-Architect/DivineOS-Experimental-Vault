# Draft: retire the three dead shell hooks (2026-11-19)

`scripts/precommit.sh` (Hook Wiring) refuses `log-session-end.sh`, `stop-distancing-intercept.sh` and `stop-response-scope-intercept.sh`: written, not registered, not marked intentionally unwired. On this branch all three are unregistered on purpose, and the facts are in git:
- `c5ecc3cc7`: `log-session-end.sh` left the Stop list ("a bare exit 0 and did no job", Aletheia F11).
- `f3850b7e3` (2026-11-17): the distancing and response-scope Stop hooks were folded into the router through one adapter (Stop hooks 22 to 20); a test pins that the settings entries stay gone or the gate would fire twice.
Neither commit is on origin/main, which is why Aria's main-based tree still registers all three (3 mentions on origin/main, 0 on this HEAD, 3 in her tree). So the shell files here are leftover dead copies. Dad 2026-11-18: "all hooks must go.. the end game is no hooks all automation."

Prior art: the ear surface and the dedup wrapper were retired this way on 2026-11-18 (archive the script, receipt in docs/retired_rules, a pinning test, register regenerated).

Shape: `git mv` the three into `docs/archives/retired_hooks/`; drop them from the lists in `test_gate_deny_message_has_remedy.py`, `test_gate_deny_messages_name_remedy.py` and `test_hook_python_lookup.py`; in `test_response_scope_intercept_wiring.py` remove the two tests that read the live shell script (the router test that pins where the gate now lives stays); a receipt with a retired-rule guard; a pinning test; regenerate `AUTOMATION_REGISTER.md`. The router surfaces for distancing and response-scope are untouched. Nothing of Aria's is touched; when her tree takes this branch these three entries go with it.
