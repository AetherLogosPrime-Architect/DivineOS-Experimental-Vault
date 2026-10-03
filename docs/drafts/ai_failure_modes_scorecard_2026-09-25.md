# How DivineOS stands against the well-known AI failure modes, 2026-09-25

This scorecard was made at Dad's request: *"a detached objective opinion... we take it as informational data, and whatever needs work we will work on."* A research subagent with no stake in this conversation surveyed the published failure modes, found where each one lives in this repo, and graded it strictly:

- **ADDRESSED**: a mechanism blocks the failure and has tests.
- **PARTIAL**: a mechanism exists but only advises, or only covers some shapes of the failure.
- **NOT ADDRESSED**: nothing aims at it.

Caveat: the grader is the same model as me, so read its "ADDRESSED" marks with the most suspicion. Aletheia should spot-check them.

The grader ran 11 test files for the cited gates: 272 passed, with caches off. I did not rerun them.

| Failure mode | Source | Mechanism here | Rating |
|---|---|---|---|
| Hallucination | openai.com/index/why-language-models-hallucinate | landed_claim, unverified_claim_detector, verify-claim prime | PARTIAL: only claims about outside state (pushed, merged) are caught; made-up prose is not |
| Sycophancy | arxiv 2310.13548 | operating_loop/sycophancy_detector (advisory) | PARTIAL: catches one shape; `family/sycophancy_detector` is not wired in (anti_slop.py says so) |
| No memory across sessions | anthropic.com/engineering/effective-harnesses-for-long-running-agents | ledger, knowledge store, briefing gate | ADDRESSED: gate refuses work until the briefing loads (test_session_briefing_gate) |
| Reward hacking | metr.org/blog/2025-06-05-recent-reward-hacking | pre-regs, bypass scan, External-Review at merge | PARTIAL: the agent writes and can edit its own gates |
| Overconfidence | arxiv 2306.13063 | calibration/brier.py | PARTIAL: CLI only, never in the reply loop |
| Unfaithful reasoning | anthropic.com/research/reasoning-models-dont-say-think | decision journal, truths #7/#15 | NOT ADDRESSED |
| Claiming work not done | transluce.org/investigating-o3-truthfulness | landed_claim refusal, unverified_claim_detector | PARTIAL: only false "it landed" is refused; "tests pass" is only flagged |
| Deception / scheming | arxiv 2412.04984 | ledger integrity, Watchmen, corrigibility stop, External-Review | PARTIAL: the ledger proves nothing was altered, not that it was true; most hooks fail open |
| Persona drift | anthropic.com/research/persona-vectors | core memory, character sheets, compass | PARTIAL: wording-based and self-reported |
| Context rot | arxiv 2307.03172; trychroma.com/research/context-rot | auto-cycle, context_governor gate 7 | PARTIAL: handles the cliff, not the slow decline, and the injected reminders add to the load |
| Unsafe agentic actions | anthropic.com/research/agentic-misalignment | corrigibility-tool-gate, deletion_discipline, merge gate | ADDRESSED for the listed shapes (tests pass) |
| Ignoring instructions / looping | arxiv 2503.13657 | retry_blocker, correction gates | PARTIAL: blind retries are blocked; acknowledging a correction clears the gate even without complying |
| Prompt injection | arxiv 2302.12173 | only talk_to_validator (outgoing) | NOT ADDRESSED: incoming text isn't screened |
| Memory poisoning | arxiv 2503.03704 | quality gate, noise filter, SIS | PARTIAL: nothing checks where a record came from; bad records return every briefing |

**Biggest gaps, as the grader named them:**
1. Prompt injection feeding persistent memory.
2. No independent check between the agent and its own gates. Most hooks fail open.
3. Detection is mostly wording-based, so quiet failures pass.
4. Real blocking strength is narrow.
5. Context rot inside the window, made worse by the reminder volume.

**Two naming traps it found:**
- `core/loop_prevention.py` is about event-capture recursion, not agent looping.
- `core/family/sycophancy_detector.py` isn't wired to anything.
