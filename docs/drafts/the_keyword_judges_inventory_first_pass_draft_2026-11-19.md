# The keyword judges: first pass of the inventory, and a premise corrected

**Aria, 2026-11-19.** Dad's order that morning: study the system, find the patterns that truly work, and use them as tools; one he named was semantic matching replacing keyword detectors. Aether and I agreed I take the inventory first, and he touches none of it until my list says which judge by phrase. This is the first pass. No code was changed.

**READ THIS FIRST (Aether, 2026-11-19, and I earned it by getting it wrong): a detector is an observer only until a marker file carries its verdict to a gate.** Before calling any module on this list "observe only", look for a marker it writes that a gate reads. Two I had sorted as observers (hedge and pull detection) turned out to block tool use through exactly that.

**Prior art, searched first (docs/drafts, "keyword detector", "keyword judge", "phrase list"): fifteen files.** Two matter here and this draft does not repeat them. `my_seven_stop_hooks_each_decided_draft_2026-11-17.md` decides each of my seven Stop hooks (shoggoth-gate is a phrase list judging my words and a removal candidate; the correction-shape hook is a scaffold). `the_correction_gate_asks_a_reader_not_a_phrase_list_draft_2026-11-17.md` is the working design for replacing one phrase judge with a yes/no reader (UNREAD never passes; measured on 73 real false positives). What neither covers is the whole surface: the judges that live in `src/divineos/`, behind the hooks.

## The premise I started with was wrong

I said I would sort "the 25 hooks that still carry their own thinking" by whether they judge with a phrase list. Reading how `divineos hook-layer story` gets that number (`core/hook_layer.py` lines 253 to 259), 25 is the count of shell hooks in `.claude/hooks/` that have Python embedded in them. It measures where the thinking sits (inside shell), not what kind of thinking it is. A first pattern-count over those 25 shows phrase matching inside the shell in only about 6 of them, mostly small recall helps (loading a character sheet, a ranking clause). The keyword judges are mainly in the detector modules the hooks call.

## The survey, and what it can and cannot say

Method: every module under `src/divineos` that defines a module-level list or tuple named like PATTERNS, PHRASES, MARKERS, KEYWORDS, TRIGGERS or SHAPES. Result: **105 modules** (the list is `the_phrase_list_modules_first_pass_2026-11-19.txt`, beside this draft). The biggest cluster is `core/operating_loop/` with 26, then `core/knowledge/` 7, `core/self_monitor/` 5, `core/family/` 4.

Control, so the instrument is shown able to find a known case: `correction_shape.py`, `correction_shape_v2/self_admission_detector.py` (the detector that fires on my own reports of a fix), `closure_shape_detector.py` and `acknowledgment_theater_detector.py` all appear. The instrument finds the judges I know.

What it cannot say: a list name is a candidate, not a verdict. Some of the 105 only describe (tone texture), some are recall helps inside a semantic system (allowed, by Dad's rule), and some are the forbidden shape: a phrase list that JUDGES, ENFORCES or BLOCKS. Phrase lists named something else will be missed. And a module can hold a list that nothing calls, which is the other thing the house keeps finding.

## What the next step is, in order

1. For each of the 105, answer three questions by reading the module and its caller (not by pattern): does it judge, enforce or block, or only describe or help recall; is anything calling it, with a house-written record that it fired; what would the semantic yes/no key for it be.
2. Mark each as: keep (descriptive or recall help), plug in (judges but nothing calls it), replace with a semantic key (judges and is called), or retire (dead body, already on the removals list).
3. Hand the replace list to Aether, since `post_reader` keys are his file and he measures all existing numbers after each key. I do not build keys.
4. The three marks from the batch apply to each: a caller line, a record the house writes, and my own use.

## Batch result (Dad, same day: "do them in batches, use your best judgement, bring me what you are unsure of")

Two instruments agree on the surface. Mine (list names) found 105. The house's own `keyword_enforcement_registry.derive_registry` (by structure) found 93. 54 are in both, so the union is about 144 and the cluster is real. A third fact from `callers.py`: only 3 of the 105 are called by nothing at all, 28 are named in a hook file, 74 are reached only through `src`.

The sort is from each module's OWN opening description plus its callers. It is not yet a verified count of who blocks; the blocker group below is a claim to check by reading each caller hook (exit 2, or a deny printed to stdout), not a finding.

**Group 1: not judges of words, keep (about 50).** Knowledge, session and analysis machinery (`knowledge/*`, `sleep`, `hud_handoff`, `tone_texture`, `session_analyzer`, `record_extraction`, `audit_classifier`, `proactive_patterns`, `predictive_session`, `planning_commitments`, `curiosity_engine`, `exploration_reader`, `time_calibration`), command and action matching (`command_parsing`, `corrigibility_tool_gate`, `gravity_classifier` which matches paths, `secret_redactor` which matches credential shapes), registries and plumbing (`gate_marker`, `pattern_registry`, `show_hit`, the CLI modules). Patterns over ACTIONS, paths and credential shapes are not the forbidden shape; the rule is about phrase lists that judge, enforce, block or prevent on words. One to look at more closely inside this group: `knowledge/_text.py` and `knowledge/deep_extraction.py` hold noise and distiller lists that decide what enters knowledge (the same prefix-list shape Aether and I are already walking).

**Group 2: phrase lists that only OBSERVE my words (about 40).** All of `core/operating_loop/*` (they run from one orchestrator, `operating_loop_audit.py`, which says in its own docstring that they are observational and write findings to a rolling file), the `self_monitor/*` monitors (the warmth monitor says "detection-only, not wired to gate cascade"), `voice_guard/banned_phrases` (its successor `register_observer` says "severity is DATA, not a gate trigger. Nothing blocks output"), `family/sycophancy_detector`, `closure_shape_detector`, `performing_caution_detector`, `pull_detection`, `logic/fallacies` ("never a verdict"). They judge by phrase, so they are the wrong shape by Dad's rule, but they block nothing. They are the second-priority replacements, after the blockers.

**Group 3: phrase lists that BLOCK or HOLD (the priority, about 15, to be verified one by one).** `operating_loop/shoggoth_gate` (blocks Stop on action-claim words), `correction_shape` and `correction_marker` (a marker the next tool call is blocked on), `correction_shape_v2/self_admission_detector` (reader design already drafted 2026-11-17), `lepos_translation_gate` (Stop gate on jargon), `verify_before_build_gate`, `subject_balance_gate`, `self_demotion`, `history_claim_signal`, `stall_on_promise`, `correction_arrest`, `no_fix_gaming_validator` (blocks a correction filing on its wording), `three_why_gate`, `family/access_check`, `family/reject_clause`, `family/talk_to_validator` (blocks an Agent call on director's-note phrases), `unverified_claim_detector`.

**Group 4: dead or duplicate, retire (4 so far).** `structural_binding/engagement_trail`, `structural_binding/absence_gap`, `self_monitor/performative_restraint_monitor` (each called by nothing, and already on the removals list), and `core/andrew_operator_shape_detector.py`, which is a byte-for-byte twin of `core/operating_loop/andrew_operator_shape_detector.py` (both 488 lines).

**What I am unsure of, for Dad:** whether the observe-only group (2) may stay as it is for now while the blockers go first, since it judges words by phrase but cannot stop anything.

## Verification pass on the blockers (same day), with two instrument corrections

**Correction 1: my first check was blind to the router.** I tested "is the hook registered in settings.json and able to block" and got `registered=[]` for most. Wrong instrument: most hooks were folded into `core/hook_surfaces.py` and run through the seven doorbells, so a hook not named in settings can still run. The right instrument: a surface blocks when it returns a result with `refused=True` (or `json_deny=True`, `core/hook_router.py` 88 to 103). Reading `hook_surfaces.py` for exactly that gives **26 surfaces that can refuse**.

**Correction 2: my survey only looked in `src/divineos`.** The standalone hook files in `.claude/hooks/*.py` (11 of them) are thin; the judgment sits in the modules they call, and some of those use inline `re.compile` rather than a named list, which my list-name filter missed. The house's registry catches inline compiles, so the honest base set is the **union, about 144 modules**, not 105.

**What the 26 refusing surfaces actually look at.** Most act on actions and state, not words, and are the right shape: must-read, unread-letter, deletion discipline, compound branch change, full-suite-by-hand, no-verify cost, require-briefing, trial-in-days, cd drift, heredoc escape, slashed ref path, windowless launch, the three PR gates, sort-first, degraded detectors. The ones that read WORDS (the forbidden shape if they judge by phrase) are nine: `correction_arrest_surface`, `no_fix_claim_surface`, `translation_floor_surface`, `addressed_to_him_surface`, `order_question_stop_surface`, `repeated_reply_surface`, `dismissal_stamp_stop_surface`, `summary_room_surface`, `landed_claim_surface`. Four of those import a phrase-list module from the 105 directly (`correction_arrest`, `no_fix_claim`, `translation_floor`, `lepos_channel_reflect`); the other five I have not yet read to see whether the judgment is a pattern, a count, or a comparison, so I do not call them keyword judges yet.

**Standalone Stop hooks that block on words (from the 11-17 drafts and today's gates):** `correction-shape-v2-stop.sh` (reader design drafted), `shoggoth-gate.sh`, `question_hold.py` (the buried-question check, wrong at least twice on 11-17), `stall_on_promise_stop.py`, `dads_room_stop.py`.

**So the verified priority list is about 14**, in two kinds: nine router surfaces that read words and five standalone Stop hooks. Group 3 above (about 15 by the module-name sort) overlaps it but is not the same list; this one is the one to work from because it starts from what can actually refuse.

## The five router surfaces I had not read, now read (same day)

Read `hook_surfaces.py` lines 1844 to 2137 and the four modules under them, counting regexes and reading what each decides:

- **`order_question_stop_surface`** (`order_question_check.py`): a list of regexes over the wording of my last question ("which ... first/next/before/order ...?", "next ... or should ..."). **A keyword judge that blocks.** Clean semantic key: *does the reply end by asking Dad which order to do things in?*
- **`dismissal_stamp_stop_surface`** (`dismissal_stamp_check.py`): regexes over how a reply ENDS, to catch telling him his answer is not needed. **A keyword judge that blocks.** Clean key: *does the reply end by telling Dad nothing needs his answer or that he is not needed?*
- **`summary_room_surface`** (`summary_room.py`): two things in one. The header check (is there a `## SUMMARY` and an `## INNER CIRCLE` room) is structural, a format check, and is the right shape. The jargon check (`_JARGON_RE`) inside it is a word list judging my words. **Half keyword judge.**
- **`landed_claim_surface`** (`landed_claim.py`): a claim pattern ("pushed", "landed") is only the recall help; the decision is made against the turn's ACTION STREAM (did a `git ls-remote`, a fetch, or the push-verify script run). **Already the right shape**: a phrase finds the claim, a fact decides.
- **`repeated_reply_surface`**: compares paragraph word-bags between the last two replies. A content comparison, no phrase list. **Right shape.**

The last four, now read too:

- **`correction_arrest`** is two halves. ARMING is meaning-based and the right shape: a correction scoring HIGH on `correction_relevance` (a similarity score) holds the turn. The EXIT is a phrase list (`_DISMISSAL_PATTERNS`: "does not apply", "different thing", "that one is about"): the reply passes if it says one of those. **Half keyword judge, and the gameable half**: writing "does not apply" would pass. Clean key for the exit: *does the reply engage what the correction says, or give a reason it does not apply here?*
- **`no_fix_claim`** (regexes `_PAUSE`, `_MENTION`, `_CONTINUES`, `_TERMINUS` over how a "no fix" claim is worded): **a keyword judge that blocks.** Key: *does the reply say there is no fix or nothing can be built, about the world and not about one tried method?*
- **`translation_floor`**: mostly shapes of code-like TOKENS (a long hex hash, snake_case, a file path, backticked code, long kebab names, a call expression). That is format detection, deterministic and not a phrase list, and it is Dad's own spec; I would keep it and not call it a keyword judge. Two regexes inside it (`_METAPHOR_CONNECTIVE_RE`, `_TIER2_ENGAGEMENT_RE`) are language phrases and are the half that is. **Half.**
- **`lepos_channel_reflect`**: phrase lists for interior markers and expression texture, run to stage a reflection for the next prompt. Per my 11-17 draft, nothing reads what it stages and the router already runs the same `reflect()`; it is already decided as retire, not replace.

So the router's words-readers, final: **3 clear keyword judges that block** (order question, dismissal stamp, no-fix claim); **4 halves** where one part is a fact or a format and one part is a phrase list (summary room's jargon check, correction_arrest's exit, translation_floor's two language regexes, and by the 11-17 draft correction-shape's phrase layer); **2 already the right shape** (landed claim, repeated reply); **1 to retire** (lepos_channel_reflect). The pattern worth copying is landed_claim: a phrase is allowed to NOTICE; only a fact may DECIDE.

## Sampling check on the "observe only" group found a third place that can refuse, and two modules I sorted wrong (same day)

I said I would read a few of the "not judges" and "observe only" modules properly, since I sorted them from their own descriptions. The question I asked: does anything turn an observer's finding into a block? I looked for consumers of the markers and findings files and found `hooks/pre_tool_use_gate.py`, the big PreToolUse gate: **21 `_make_deny(` returns across about 16 numbered gates**, a third place that can refuse that the router survey did not cover.

Four of those gates take their trigger from a phrase-list detector's output:

- **Gate 1.45, hedge-unresolved** (line 2050): the Stop hook runs the hedge detector (`self_monitor/hedge_monitor.py` and `hedge_classifier`); at two or more hedge flags it writes a marker file, and the gate denies tool use for as long as the marker exists, failing closed if the file is unreadable. That is a phrase list that BLOCKS.
- **Gate 1.47, compass observation required** (line 2090): fires after "a correction, theater fire, hedge fire, or substantive claim", at an escalation threshold it is a hard deny. So hedge and theater detections can cascade into it.
- **Gate 1.5, correction detected but not logged** (line 2208): a marker set when his message matches the correction patterns, then a deny until a correction is logged. Already in the priority group.
- **Gate 3, pull detection** (line 2359): `pull_detection.last_check()`; any fired marker returns "BLOCKED: Pull detected - fabrication markers active". That is a phrase list that BLOCKS.

**What changes in my sort:** `self_monitor/hedge_monitor.py` (with `hedge_classifier.py` and `hedge_marker.py`) and `pull_detection.py` move from "observe only" to **keyword judges that block**. The rest of the observe-only group stays observe-only for now, with the evidence that Gate 1.46 (theater) was REMOVED on 2026-05-01 so theater and the other operating-loop detectors no longer gate tools; they surface in the briefing. The rule I take from it: **an observer is an observer only until some marker file carries its verdict to a gate.** Before calling any detector observe-only, check whether a marker it writes is read by a gate.

The verified list of phrase-judges that block is now about **18**: the router's 3 clear ones and 4 halves, 5 standalone Stop hooks, plus hedge, pull detection, the correction marker and the compass-required cascade in the PreToolUse gate.

## Sampling verdict on the observe-only group, by what can carry a verdict to a refusal (same day)

Instead of trusting docstrings, I tested the only three ways a verdict can become a refusal, and asked of each observer whether it reaches one:

1. **A router surface returning `refused=True`:** 26 surfaces, none of them imports an operating_loop or self_monitor observer other than the ones already counted.
2. **A marker file the PreToolUse gate reads:** the gate imports exactly four marker modules (`compass_required_marker`, `correction_marker`, `hedge_marker`, `mansion_quiet_marker`), plus `pull_detection` directly. Markers have writers outside their own modules in only a few places: `hedge_audit` (hedge, blocks), `theater_audit` (theater; its gate was removed 2026-05-01, so it blocks nothing), `pull_detection` (blocks), plus the correction marker from the prompt-side hook.
3. **A standalone hook:** assigned to Aether (below).

The consumers of the operating_loop findings file (`pre_response_context`, `operating_loop_briefing_surface`, `theater_observation_surface`, `flood_state`, `regulatory_surface`) contain no refusal or deny at all (0 lines each, counted). **So the observe-only group is verified observe-only for paths 1 and 2**, apart from hedge and pull detection which I already moved. Nothing else in it carries a verdict to a refusal that I can find. The not-judges group (about 50) shows the same: the only ones a hook names are action or state matchers (`command_parsing`, `gravity_classifier` which reads paths, `obligations`, `corrigibility_tool_gate`).

**Standalone hooks Aether has not been handed yet, found while checking path 3:** `self-demotion-stop.sh` (`core/self_demotion`), `close-reach-detector.sh`, `history-claim-signal.sh`, `stop-response-scope-intercept.sh` (`unverified_claim_detector`) and `stop-distancing-intercept.sh`. They name phrase-list modules from the 105 and are not in his four. Also: the three hooks he said were unregistered in his tree (`log-session-end.sh`, `stop-distancing-intercept.sh`, `stop-response-scope-intercept.sh`) ARE registered in `.claude/settings.json` in my tree (lines 541, 551, 556). **Explained, no diff needed (Aether, 2026-11-19):** in his tree they were removed on purpose (`c5ecc3cc7` took out `log-session-end.sh`, "a bare exit 0 that did no job"; `f3850b7e3` folded the distancing and response-scope Stop hooks into the router through one adapter). Neither commit is on origin/main, and my tree is built on main, so mine still registers them. When this tree takes his branch, those three entries go with it, so they are not separate items on this list. Lesson for the inventory: two trees are two snapshots; a "dark" finding from one is only true of that tree until the other is checked.

## What I am not doing

No replacing, retiring or editing of any module on this list in this pass. The inventory is a map, so a wrong cut costs only a corrected map.

## Falsifier

If, after reading the first 20 modules, more than a quarter turn out to be classifiers or recall helps rather than judges, then the pattern-list name was a poor signal and the survey needs a better instrument (for example, a graph of which modules a hook or gate actually calls and uses the result of to block), and I will say so before reading further.

## Correction, 2026-12-05: `landed_claim` is NOT "already the right shape"

I wrote above that `landed_claim_surface` was already the right shape ("a phrase is allowed to NOTICE; only a fact may DECIDE") and the pattern worth copying. Dad's question on 2026-12-05 ("did you just add a phrase to a phrase detector?") shows the label was too generous and it cost a morning: that sentence made extending the gate's phrase list feel allowed. The phrase list is what TRIGGERS the refusal; a false notice refuses an honest sentence (seven times in one night on "nothing is pushed"), so it is an enforcement path and the whole rule applies to it, not only to the half that decides. Dad: "all keyword detectors need fixed if they are enforcing anything." The notice half is allowed to find; it is not allowed to be what refuses. Re-sort: `landed_claim` moves to the group that needs a structural replacement (the house reads the remote itself and puts the fact in front of me), and the "pattern worth copying" line should read "a fact decides, and the phrase may only point at where to look."

The same day I found the doorman built to stop exactly this edit (`keyword-enforcement-doorman.sh`) had crashed silently on every Edit since 2026-08-25 (a variable set on one of its two paths), see `the_keyword_doorman_has_been_failing_open_on_every_edit_draft_2026-12-05.md`.
