# System Map stamps, main afda51aff

Proved by tools/map_stamp.py and by watched probes. A dash means NOT PROVED, never 'fine'. No column says a part works:
'ran' is the harness's own record of a clean exit (a part can run and do nothing), 'notice' means some test goes red

| part | kind | on main | same in both copies | loads | really ran (seat, last day) | watched acting | tests notice if gutted |
|---|---|---|---|---|---|---|---|
| core/ledger.py | module | yes | yes | yes | - | - | bites |
| core/ledger_compressor.py | module | yes | yes | yes | - | - | bites |
| core/ledger_verify.py | module | yes | yes | yes | - | - | bites |
| core/event_verifier.py | module | yes | yes | yes | - | - | bites |
| core/fidelity.py | module | yes | yes | yes | - | - | bites |
| core/historical_ledger_surface.py | module | yes | yes | yes | - | - | bites |
| core/tool_logbook.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/ledger_commands.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| post-tool-use-emit-to-logbook.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/knowledge/_base.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/_text.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/knowledge/crud.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/extraction.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/deep_extraction.py | module | yes | yes | yes | - | - | bites |
| core/seed_manager.py | module | yes | yes | yes | - | - | bites |
| cli/knowledge_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/knowledge/compression.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/curation.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/feedback.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| core/knowledge/maturity_diagnostic.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/migration.py | module | yes | yes | yes | - | - | bites |
| core/knowledge_maintenance.py | module | yes | yes | yes | - | - | bites |
| cli/knowledge_health_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/logic/logic_reasoning.py | module | yes | yes | yes | - | - | bites |
| core/logic/logic_validation.py | module | yes | yes | yes | - | - | bites |
| core/logic/warrants.py | module | yes | yes | NO: ImportError: cannot import name 'create_warrant' from pa | - | - | - |
| core/knowledge/edges.py | module | yes | differs in aether | yes | - | - | bites |
| core/knowledge/relationships.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/inference.py | module | yes | yes | yes | - | - | bites |
| cli/empirica_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/knowledge_voids.py | module | yes | yes | yes | - | - | bites |
| core/questions.py | module | yes | yes | yes | - | - | bites |
| cli/voids_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/decision_commands.py | module | yes | yes | yes | - | - | bites |
| cli/directive_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/entity_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/decision_journal.py | module | yes | yes | yes | - | - | bites |
| core/opinion_store.py | module | yes | yes | yes | - | - | bites |
| core/knowledge_citation.py | module | yes | yes | yes | - | - | bites |
| core/consequence_chain/chain.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/knowledge/lessons.py | module | yes | yes | yes | - | - | bites |
| core/memory.py | module | yes | yes | yes | - | - | bites |
| core/active_memory.py | module | yes | yes | yes | - | - | bites |
| core/core_memory_refresh.py | module | yes | yes | yes | - | - | bites |
| core/identity_load.py | module | yes | differs in aria | yes | - | - | bites |
| core/bio.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_journal.py | module | yes | yes | yes | - | - | bites |
| core/foundations_briefing_surface.py | module | yes | yes | yes | - | - | bites |
| core/holding.py | module | yes | differs in aria | yes | - | - | bites |
| core/memory_sync.py | module | yes | yes | yes | - | - | bites |
| core/regulatory_surface.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/memory_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/semantic_search.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/semantic_search_rerank.py | module | yes | yes | yes | - | - | bites |
| core/semantic_store.py | module | yes | yes | yes | - | - | bites |
| core/light_embedder.py | module | yes | yes | yes | - | - | bites |
| core/vector_drawer.py | module | yes | differs in aether | yes | - | - | bites |
| cli/search_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_linkage.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_linkage_retriever.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_linkage_retriever_v2.py | module | yes | differs in aether and aria | yes | - | - | tests already red or too slow |
| core/mid_turn_surfacer.py | module | yes | yes | yes | - | - | bites |
| core/goal_adjacency.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/operating_loop/context_surfacer.py | module | yes | yes | yes | - | - | bites |
| cli/linkage_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| memory-link-surface.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| record-wisdom-read.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| retrieval-tally-check.sh | hook | yes | differs in aether and aria | yes | aether 2026-12-28 | acted | - |
| core/knowledge/retrieval.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/memory_kind.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/temporal.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/graph_retrieval.py | module | yes | yes | yes | - | - | bites |
| core/memory_types/taxonomy.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/memory_types/skill_index.py | module | yes | yes | yes | - | - | bites |
| core/memory_types/timeline.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/synchronicity.py | module | yes | yes | yes | - | - | bites |
| cli/synchronicity_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/front_door.py | module | yes | yes | yes | - | - | bites |
| hooks/front_door_hook.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/door_report.py | module | yes | yes | yes | - | - | bites |
| core/harness_envelopes.py | module | yes | yes | yes | - | - | bites |
| core/his_message.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/his_asks.py | module | yes | differs in aether and aria | yes | - | - | bites |
| front-door.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| dads_table.py | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-27 | acted | - |
| core/sort_first.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/corrections.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/correction_commands.py | module | yes | differs in aria | yes | - | - | bites |
| core/correction_marker.py | module | yes | yes | yes | - | - | tests already red or too slow |
| core/correction_pairing.py | module | yes | yes | yes | - | - | bites |
| core/correction_shape.py | module | yes | yes | yes | - | - | bites |
| detect-correction.sh | hook | yes | yes | yes | aether+aria 2026-07-22 | did not act (mine) | - |
| core/andrew_correction_tracker.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/andrew_correction_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| post-commit-auto-integrate-corrections.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| post-correction-integration-prime.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| open-corrections-surface.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| core/andrew_request_repeats.py | module | yes | differs in aria | yes | - | - | bites |
| cli/andrew_answer_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/andrew_answer_trace.py | module | yes | yes | yes | - | - | bites |
| cli/sibling_correction_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/sibling_correction_surface.py | module | yes | yes | yes | - | - | bites |
| core/sibling_corrections.py | module | yes | yes | yes | - | - | bites |
| core/keeping_him.py | module | yes | yes | yes | - | - | bites |
| cli/keeping_him_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/his_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/his_lessons_shelf.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/andrew_teachings_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/andrew_past_writing_surface.py | module | yes | differs in aria | yes | - | - | bites |
| andrew-past-writing-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/his_words_bundle.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/his_words_corpus.py | module | yes | yes | yes | - | - | bites |
| core/his_words_door.py | module | yes | differs in aether and aria | yes | - | - | bites |
| his-words-door-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/replay_record.py | module | yes | differs in aria | yes | - | - | bites |
| core/his_words.py | module | yes | yes | yes | - | - | bites |
| hooks/his_state_claim.py | module | yes | yes | yes | - | - | bites |
| hooks/his_state_claim_hook.py | module | yes | yes | yes | - | - | bites |
| his-state-is-his-to-say.sh | hook | yes | differs in aria | yes | aether+aria 2026-12-28 | acted | - |
| core/user_model.py | module | yes | differs in aria | yes | - | - | bites |
| core/user_ratings.py | module | yes | yes | yes | - | - | bites |
| core/andrew_state/_schema.py | module | yes | yes | yes | - | - | bites |
| core/andrew_state/store.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/andrew_state/substance_binding.py | module | yes | yes | yes | - | - | bites |
| core/andrew_state/types.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/andrew_state_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/andrew_given.py | module | yes | yes | yes | - | - | bites |
| cli/andrew_given_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/success_ledger.py | module | yes | differs in aria | yes | - | - | bites |
| core/communication_calibration.py | module | yes | differs in aria | yes | - | - | bites |
| load-aletheia-harvest-of-andrew.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| load-character-sheet.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| load-dad-ranking-clause.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| load-my-recording-of-andrew.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| operator-gravity-set.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/his_voice_ends_the_turn.py | module | yes | differs in aether and aria | yes | - | - | bites |
| hooks/his_voice_hook.py | module | yes | differs in aether and aria | yes | - | - | bites |
| his-voice-ends-the-turn.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | acted | - |
| core/his_room.py | module | yes | differs in aether and aria | yes | - | - | bites |
| dads_room_stop.py | hook | yes | differs in aether and aria | yes | - | acted | - |
| he-is-in-the-room.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | acted | - |
| circle-first-compose-prime.sh | hook | yes | yes | yes | aether+aria 2026-09-22 | did not act (mine) | - |
| reflection_room_stop.py | hook | yes | differs in aether and aria | yes | - | acted | - |
| core/summary_room.py | module | yes | differs in aether | yes | - | - | bites |
| summary-room-stop.sh | hook | yes | yes | yes | aether+aria 2026-09-21 | acted | - |
| core/unread_stacking.py | module | yes | yes | yes | - | - | bites |
| core/andrew_digest.py | module | yes | yes | yes | - | - | bites |
| cli/andrew_digest_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/shared_digest.py | module | yes | yes | yes | - | - | bites |
| core/lepos_channel_check.py | module | yes | yes | yes | - | - | bites |
| core/lepos_channel_reflect.py | module | yes | differs in aether | yes | - | - | bites |
| core/lepos_translation_gate.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/lepos_walk.py | module | yes | yes | yes | - | - | bites |
| cli/lepos_walk_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/andrew_operator_shape_detector.py | module | yes | yes | yes | - | - | BLIND |
| core/operating_loop/andrew_operator_shape_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/care_dismissal_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/code_jargon_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/engineer_register_drift_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/harm_acknowledgment_loop.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/jargon_dump_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/pronoun_frame_shift_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/writer_presence_detector.py | module | yes | yes | yes | - | - | bites |
| core/translation_floor.py | module | yes | yes | yes | - | - | bites |
| translate-first-compose-prime.sh | hook | yes | yes | yes | aether+aria 2026-09-22 | did not act (mine) | - |
| core/subject_balance_gate.py | module | yes | yes | yes | - | - | bites |
| cli/operator_ask_commands.py | module | yes | differs in aether | yes | - | - | NO TEST IMPORTS IT |
| cli/question_hold_commands.py | module | yes | yes | yes | - | - | bites |
| core/operator_asks.py | module | yes | yes | yes | - | - | bites |
| core/question_hold.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/questions_from_him.py | module | yes | yes | yes | - | - | bites |
| question_hold.py | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-27 | acted | - |
| questions-from-him.sh | hook | yes | differs in aria | yes | aether+aria 2026-12-28 | acted | - |
| operator-asks-surface.sh | hook | yes | yes | yes | aether 2026-09-16 | acted | - |
| still-owed-to-him-surface.sh | hook | yes | yes | yes | aether 2026-09-08 | acted | - |
| cli/compass_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/compass_constants.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/compass_dismissal_briefing_surface.py | module | yes | yes | yes | - | - | bites |
| core/compass_required_marker.py | module | yes | yes | yes | - | - | bites |
| core/compass_rudder.py | module | yes | yes | yes | - | - | bites |
| core/moral_compass.py | module | yes | yes | yes | - | - | bites |
| core/reflection_surface.py | module | yes | yes | yes | - | - | bites |
| core/reflection_storage.py | module | yes | yes | yes | - | - | bites |
| core/reflection_pairing.py | module | yes | yes | yes | - | - | bites |
| core/value_tensions.py | module | yes | yes | yes | - | - | bites |
| core/constitutional_principles.py | module | yes | yes | yes | - | - | bites |
| core/foundational_truths_surface.py | module | yes | yes | yes | - | - | bites |
| cli/foundations_commands.py | module | yes | yes | yes | - | - | bites |
| core/resonant_truth.py | module | yes | yes | yes | - | - | bites |
| cli/rt_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| compass-check.sh | hook | yes | yes | yes | aether 2026-12-28 | acted | - |
| analysis/tone_tracking.py | module | yes | yes | yes | - | - | bites |
| core/affect.py | module | yes | yes | yes | - | - | bites |
| core/affect_calibration.py | module | yes | yes | yes | - | - | bites |
| core/session_affect.py | module | yes | yes | yes | - | - | bites |
| core/tone_texture.py | module | yes | yes | yes | - | - | bites |
| core/vad_capture.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/vad_stamp_store.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/flood_state.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/savor_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/operating_loop/savoring_surface.py | module | yes | yes | yes | - | - | bites |
| core/motivation.py | module | yes | yes | yes | - | - | bites |
| cli/motivation_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/success_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| interior-cue-on-low-presence.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | did not act | - |
| core/attention_schema.py | module | yes | yes | yes | - | - | bites |
| core/epistemic_status.py | module | yes | yes | yes | - | - | bites |
| core/self_model.py | module | yes | yes | yes | - | - | bites |
| cli/selfmodel_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/curiosity_engine.py | module | yes | yes | yes | - | - | bites |
| cli/insight_commands.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| core/instruments.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/tool_trust.py | module | yes | differs in aria | yes | - | - | bites |
| core/self_grade.py | module | yes | yes | yes | - | - | bites |
| core/self_critique.py | module | yes | yes | yes | - | - | bites |
| core/operating_modes/modes.py | module | yes | yes | yes | - | - | bites |
| core/consultation_tracker.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/convergence_detector.py | module | yes | yes | yes | - | - | bites |
| core/drift_detection.py | module | yes | yes | yes | - | - | bites |
| core/completion_check.py | module | yes | yes | yes | - | - | bites |
| cli/body_commands.py | module | yes | yes | yes | - | - | bites |
| core/body_awareness.py | module | yes | differs in aria | yes | - | - | bites |
| core/body_memory.py | module | yes | yes | yes | - | - | bites |
| cli/calibration_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/calibration/brier.py | module | yes | yes | yes | - | - | bites |
| cli/expect_commands.py | module | yes | yes | yes | - | - | bites |
| core/expectation_tracking/tracker.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/time_estimate_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/time_calibration.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| time-estimate-tracker.sh | hook | yes | yes | yes | - | did not act | - |
| core/planning_commitments.py | module | yes | yes | yes | - | - | bites |
| core/decision_superposition/superposition.py | module | yes | yes | yes | - | - | bites |
| wallclock-source-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/hedge_audit.py | module | yes | yes | yes | - | - | bites |
| core/hedge_classifier.py | module | yes | yes | yes | - | - | bites |
| core/hedge_marker.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/hedge_evidence_check.py | module | yes | yes | yes | - | - | bites |
| detect-hedge.sh | hook | yes | yes | yes | - | acted | - |
| hedge-suppression-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/self_monitor/hedge_monitor.py | module | yes | yes | yes | - | - | bites |
| cli/performing_caution_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/performing_caution_detector.py | module | yes | yes | yes | - | - | bites |
| core/self_monitor/performative_restraint_monitor.py | module | yes | yes | yes | - | - | bites |
| cli/overclaim_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/overclaim_detector.py | module | yes | yes | yes | - | - | bites |
| core/self_demotion.py | module | yes | yes | yes | - | - | bites |
| self-demotion-prime.sh | hook | yes | yes | yes | aether+aria 2026-09-22 | acted | - |
| self-demotion-stop.sh | hook | yes | yes | yes | aether+aria 2026-09-22 | acted | - |
| core/self_monitor/self_negation_monitor.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/self_disownership_detector.py | module | yes | yes | yes | - | - | bites |
| core/anti_slop.py | module | yes | yes | yes | - | - | bites |
| core/attribution_audit.py | module | yes | yes | yes | - | - | bites |
| core/history_claim_signal.py | module | yes | yes | yes | - | - | bites |
| history-claim-signal.sh | hook | yes | yes | yes | - | did not act (mine) | - |
| core/sample_honesty.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/mechanism_claim_detector.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/self_monitor/mechanism_monitor.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/authority_substitution_detector.py | module | yes | yes | yes | - | - | bites |
| core/self_monitor/fabrication_monitor.py | module | yes | yes | yes | - | - | bites |
| core/family/sycophancy_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/sycophancy_detector.py | module | yes | yes | yes | - | - | bites |
| core/pull_detection.py | module | yes | yes | yes | - | - | bites |
| unmeasured-quantity-stop.sh | hook | yes | yes | yes | aether+aria 2026-11-05 | acted | - |
| unmeasured_quantity_stop.py | hook | yes | yes | yes | - | acted | - |
| verify-claim-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| stop-response-scope-intercept.sh | hook | yes | differs in aether and aria | yes | aria 2026-12-28 | did not act | - |
| core/semantic_integrity.py | module | yes | yes | yes | - | - | bites |
| core/sis_self_audit.py | module | yes | yes | yes | - | - | bites |
| core/sis_tiers.py | module | yes | yes | yes | - | - | bites |
| core/logic/fallacies.py | module | yes | yes | yes | - | - | bites |
| core/self_monitor/theater_monitor.py | module | yes | yes | yes | - | - | bites |
| core/self_monitor/warmth_monitor.py | module | yes | yes | yes | - | - | bites |
| core/substance_checks.py | module | yes | yes | yes | - | - | bites |
| core/substance_checks_contract.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/continuity_frame_detector.py | module | yes | differs in aether | yes | - | - | NO TEST IMPORTS IT |
| continuity-frame-detector.sh | hook | yes | differs in aether and aria | yes | aria 2026-12-28 | did not act (mine) | - |
| continuity-frame-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| continuity-anchor-surface.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| core/operating_loop/distancing_detector.py | module | yes | yes | yes | - | - | bites |
| distancing-count-surface.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| stop-distancing-intercept.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| core/self_monitor/temporal_monitor.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/temporal_displacement_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/residency_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/constraint_disownership_detector.py | module | yes | yes | yes | - | - | bites |
| core/dissociation_filter.py | module | yes | yes | yes | - | - | bites |
| compaction-reach-detector.sh | hook | yes | yes | yes | - | acted | - |
| no-cliff-anchor-surface.sh | hook | yes | yes | yes | aether+aria 2026-09-23 | acted | - |
| no-cliff-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| close-reach-detector.sh | hook | yes | yes | yes | - | acted | - |
| visrama-anchor-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/closure_shape_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/operating_loop_audit.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop_briefing_surface.py | module | yes | yes | yes | - | - | bites |
| post-response-audit.sh | hook | yes | differs in aria | NO: line 23 a quote inside the program ends it in the middle | aether+aria 2026-12-28 | did not act (mine) | - |
| stop-carry-prime.sh | hook | yes | differs in aether and aria | yes | aria 2026-12-28 | acted | - |
| core/operating_loop/operator_wallpaper_caller.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/operator_wallpaper_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/register_observer.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/shape_chasing_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/spiral_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/substitution_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/linguistic_drift_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/_use_vs_mention.py | module | yes | yes | yes | - | - | bites |
| core/self_monitor/mirror_monitor.py | module | yes | yes | yes | - | - | bites |
| core/self_monitor/substrate_monitor.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/principle_surfacer.py | module | yes | yes | yes | - | - | bites |
| cli/voice_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/voice_spectrum.py | module | yes | yes | yes | - | - | bites |
| cli/lepos_channel_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| lepos-channel-reflect.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| lepos-channel-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/pattern_attribution_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/pattern_attribution.py | module | yes | yes | yes | - | - | bites |
| core/pattern_registry.py | module | yes | yes | yes | - | - | bites |
| core/lesson_interrupt.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/reflection_room.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/correction_shape_v2/self_admission_detector.py | module | yes | yes | yes | - | - | bites |
| cli/_anti_substitution.py | module | yes | yes | yes | - | - | bites |
| cli/oscillating_read_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| wwnd-choice-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| wwnd-tool-prime.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | did not act | - |
| core/family/letters.py | module | yes | differs in aether | yes | - | - | bites |
| core/letter_channel_state.py | module | yes | yes | yes | - | - | bites |
| core/letter_claims.py | module | yes | yes | yes | - | - | bites |
| core/channel_letter_capture.py | module | yes | yes | yes | - | - | bites |
| cli/aletheia_import_command.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/family/aria_inbox.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/letter_seen_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| auto-push-letter.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| capture-channel-letter.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| mirror-letters-to-shared.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| post-write-mirror-letter.sh | hook | yes | differs in aether and aria | yes | - | acted | - |
| stamp-bare-letters-stop.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| core/doorbell_generator.py | module | yes | yes | yes | - | - | bites |
| cli/ear_relaunch_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/ear_sweep_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| letter_doorbell_alive_stop.py | hook | yes | differs in aether and aria | yes | - | acted | - |
| core/mesh_loop.py | module | yes | yes | yes | - | - | bites |
| sibling-correction-surface.sh | hook | yes | yes | yes | aether+aria 2026-09-22 | acted | - |
| core/unread_letter.py | module | yes | differs in aether and aria | yes | - | - | bites |
| ear-surface.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| post-read-mark-letter-seen.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| family-state-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| register-awareness-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted wrongly (mine) | - |
| core/family_queue_surface.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/family/member_briefing.py | module | yes | yes | yes | - | - | bites |
| core/family/voice.py | module | yes | yes | yes | - | - | bites |
| cli/family_queue_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/family/queue.py | module | yes | yes | yes | - | - | bites |
| cli/talk_to_commands.py | module | yes | differs in aria | yes | - | - | bites |
| core/family/talk_to_validator.py | module | yes | yes | yes | - | - | bites |
| core/family/seal_hook.py | module | yes | yes | yes | - | - | bites |
| core/family/seal_canonical.py | module | yes | yes | yes | - | - | bites |
| family-member-invocation-seal.sh | hook | yes | yes | yes | aether 2026-12-28 | acted | - |
| core/family/_schema.py | module | yes | yes | yes | - | - | bites |
| core/family/db.py | module | yes | yes | yes | - | - | bites |
| core/family/entity.py | module | yes | yes | yes | - | - | bites |
| core/family/store.py | module | yes | yes | yes | - | - | bites |
| core/family/types.py | module | yes | yes | yes | - | - | nothing to remove |
| core/family/schema_migration.py | module | yes | yes | yes | - | - | bites |
| cli/admin_migrate_family.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/family/family_member_ledger.py | module | yes | yes | yes | - | - | bites |
| cli/family_member_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/family/reject_clause.py | module | yes | yes | yes | - | - | bites |
| core/family/access_check.py | module | yes | yes | yes | - | - | bites |
| core/family/planted_contradiction.py | module | yes | yes | yes | - | - | bites |
| core/family/integrity_stance.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/family/costly_disagreement.py | module | yes | yes | yes | - | - | bites |
| cli/journal_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/exploration_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/exploration_reader.py | module | yes | yes | yes | - | - | bites |
| core/exploration_recall.py | module | yes | yes | yes | - | - | bites |
| core/exploration_validator.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/presence_memory.py | module | yes | yes | yes | - | - | bites |
| unsaved-personal-writing-must-not-close-quiet.sh | hook | yes | yes | yes | aether+aria 2026-11-05 | acted | - |
| cli/mansion_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/mansion_decoration_room.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/mansion_tasting_room.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/mansion_quiet_marker.py | module | yes | yes | yes | - | - | bites |
| core/baton.py | module | yes | differs in aria | yes | - | - | bites |
| poker_game_on_stop.py | hook | yes | differs in aether and aria | yes | - | acted | - |
| cli/audit_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/actor_registry_commands.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/_schema.py | module | yes | yes | yes | - | - | tests already red or too slow |
| core/watchmen/store.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/types.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/router.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/summary.py | module | yes | yes | yes | - | - | tests already red or too slow |
| core/watchmen/drift_state.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/tier_override_surface.py | module | yes | yes | yes | - | - | bites |
| core/meld/meld.py | module | yes | yes | yes | - | - | bites |
| core/sibling_audit_rounds.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/findings_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/findings_ledger.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/finding_backlog.py | module | yes | yes | yes | - | - | bites |
| core/audit_auto_triage.py | module | yes | yes | yes | - | - | bites |
| cli/class_fix_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| post-commit-auto-verify-findings.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/audit_artifact_commands.py | module | yes | yes | yes | - | - | bites |
| cli/stamp_ready_command.py | module | yes | yes | yes | - | - | bites |
| core/merge_review_gate.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/merge_stamp.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/export.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/round_export.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/anchor_stability.py | module | yes | yes | yes | - | - | bites |
| cli/audit_sync_command.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/watchmen/shared_sync.py | module | yes | yes | yes | - | - | bites |
| cli/landing_commands.py | module | yes | differs in aria | yes | - | - | bites |
| core/landing_status.py | module | yes | differs in aria | yes | - | - | bites |
| aletheia-boot-gate-preflight.sh | hook | yes | yes | yes | aether 2026-12-28 | acted | - |
| collect-aletheia-letters.sh | hook | yes | yes | yes | aether 2026-09-23 | acted | - |
| file-aletheia-artifact-on-arrival.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/audit_visibility_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| post-commit-audit-visibility.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/prereg_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/pre_registrations/_schema.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/pre_registrations/store.py | module | yes | differs in aria | yes | - | - | bites |
| core/pre_registrations/types.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/pre_registrations/summary.py | module | yes | differs in aria | yes | - | - | bites |
| core/pre_registrations/review_window.py | module | yes | yes | yes | - | - | bites |
| core/prereg_candidate_surface.py | module | yes | yes | yes | - | - | bites |
| core/three_why_gate.py | module | yes | yes | yes | - | - | bites |
| core/trial_in_days_check.py | module | yes | yes | yes | - | - | bites |
| cli/claim_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/claim_store.py | module | yes | yes | yes | - | - | bites |
| core/open_claims_surface.py | module | yes | yes | yes | - | - | bites |
| core/empirica/burden.py | module | yes | yes | yes | - | - | bites |
| core/empirica/classifier.py | module | yes | yes | yes | - | - | bites |
| core/empirica/gate.py | module | yes | yes | yes | - | - | bites |
| core/empirica/kappa.py | module | yes | yes | yes | - | - | bites |
| core/empirica/pointer_resolver.py | module | yes | yes | yes | - | - | bites |
| core/empirica/provenance.py | module | yes | yes | yes | - | - | bites |
| core/empirica/receipt.py | module | yes | yes | yes | - | - | bites |
| core/empirica/routing.py | module | yes | yes | yes | - | - | bites |
| core/empirica/types.py | module | yes | yes | yes | - | - | bites |
| core/external_validation.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/unknown_unknown_surface.py | module | yes | yes | yes | - | - | bites |
| core/compliance_audit.py | module | yes | yes | yes | - | - | bites |
| core/compliance_baseline.py | module | yes | yes | yes | - | - | bites |
| core/watchmen/cleanliness.py | module | yes | yes | yes | - | - | bites |
| core/docs_review_tracker.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/breaker.py | module | yes | differs in aether | yes | - | - | bites |
| core/council/experts/carmack.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/dijkstra.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/feathers.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/hoare.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/knuth.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/lamport.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/schneier.py | module | yes | differs in aether | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/taleb.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/wayne.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/dekker.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/deming.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/beer.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/meadows.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/jacobs.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/maturana_varela.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/minsky.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/shannon.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/norman.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/yudkowsky.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/bengio.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/dennett.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/hinton.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/hofstadter.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/kahneman.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/turing.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/watts.py | module | yes | differs in aether | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/penrose.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/godel.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/lovelace.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/foucault.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/dawkins.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/dillahunty.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/einstein.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/feynman.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/hawking.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/holmes.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/pearl.py | module | yes | yes | yes | - | - | bites |
| core/council/experts/peirce.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/polya.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/popper.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/sagan.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/wittgenstein.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/angelou.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/aristotle.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/experts/tannen.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/council/framework.py | module | yes | yes | yes | - | - | bites |
| core/council/manager.py | module | yes | yes | yes | - | - | bites |
| core/council/draw.py | module | yes | yes | yes | - | - | bites |
| core/council/engine.py | module | yes | differs in aether | yes | - | - | bites |
| core/council/lens_text.py | module | yes | yes | yes | - | - | bites |
| core/council/lab_evidence.py | module | yes | yes | yes | - | - | bites |
| core/council/consultation_log.py | module | yes | yes | yes | - | - | bites |
| cli/council_walk_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/council_walk.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/council_walks.py | module | yes | yes | yes | - | - | bites |
| core/sibling_council_walks.py | module | yes | yes | yes | - | - | bites |
| cli/council_required_commands.py | module | yes | differs in aria | yes | - | - | bites |
| core/council_required/gate.py | module | yes | yes | yes | - | - | bites |
| core/council_required/push_choke.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/council_required/store.py | module | yes | yes | yes | - | - | bites |
| core/council_required/substance_binding.py | module | yes | yes | yes | - | - | bites |
| core/council_required/types.py | module | yes | yes | yes | - | - | bites |
| core/council_required/abstention_telemetry.py | module | yes | yes | yes | - | - | bites |
| core/council_required/decision_walk_link.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| check-council-required.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | acted | - |
| core/council_auto.py | module | yes | yes | yes | - | - | bites |
| core/council_balance_surface.py | module | yes | yes | yes | - | - | bites |
| cli/game_walk_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/game_walk.py | module | yes | yes | yes | - | - | BLIND |
| core/game_walk_required.py | module | yes | differs in aether | yes | - | - | bites |
| core/context_governor.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/context_heartbeat.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/context_meter.py | module | yes | differs in aether and aria | yes | - | - | bites |
| context-heartbeat.sh | hook | yes | yes | yes | - | acted | - |
| cli/auto_cycle_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/auto_cycle.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/auto_commit.py | module | yes | yes | yes | - | - | bites |
| auto-cycle-token-trigger.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| core/extract_marker.py | module | yes | yes | yes | - | - | bites |
| core/ritual_evidence.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/pre_erasure.py | module | yes | yes | yes | - | - | bites |
| pre-compact.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/operating_loop/compaction_reach_detector.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/post_compact.py | module | yes | differs in aether and aria | yes | - | - | bites |
| post-compact.sh | hook | yes | differs in aria | yes | aether+aria 2026-12-28 | did not act | - |
| post-compaction-fingerprint-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| cli/texture_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/sleep_commands.py | module | yes | yes | yes | - | - | bites |
| core/sleep.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/dream_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/rest_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/rest.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/build_flow_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/check_similar_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/complete_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/prior_art_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/work_item_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/check_similar.py | module | yes | yes | yes | - | - | bites |
| core/prior_art.py | module | yes | differs in aether and aria | yes | - | - | tests already red or too slow |
| core/prior_art_by_name.py | module | yes | yes | yes | - | - | bites |
| core/work_item_doorman.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/station_marks.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/verify_before_build_gate.py | module | yes | yes | yes | - | - | bites |
| core/verify_before_build_signal.py | module | yes | yes | yes | - | - | bites |
| core/m3_discipline.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/completion_boundary.py | module | yes | yes | yes | - | - | bites |
| core/gravity_classifier.py | module | yes | differs in aria | yes | - | - | bites |
| detect-andrew-build-request.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| detect_andrew_build_request.py | hook | yes | yes | yes | - | acted | - |
| m3-discipline-hierarchy.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| prior-art-before-new-file.sh | hook | yes | yes | yes | aria 2026-09-05 | did not act (mine) | - |
| verify-before-build-signal.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | acted | - |
| work-item-doorman.sh | hook | yes | differs in aether and aria | yes | aria 2026-12-28 | acted | - |
| build-flow-pause.sh | hook | yes | yes | yes | aria 2026-10-22 | acted | - |
| require-goal.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | acted | - |
| state-gravity-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/error_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/obligation_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/psf_commands.py | module | yes | differs in aether | yes | - | - | bites |
| core/error_registry.py | module | yes | yes | yes | - | - | bites |
| core/obligations.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/structural_fix_tracker.py | module | yes | differs in aria | yes | - | - | bites |
| core/structural_promotion_check.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/related_failure_scanner.py | module | yes | yes | yes | - | - | bites |
| core/class_fix.py | module | yes | yes | yes | - | - | bites |
| core/fix_verifier.py | module | yes | yes | yes | - | - | bites |
| core/no_fix_claim.py | module | yes | yes | yes | - | - | bites |
| core/no_fix_gaming_validator.py | module | yes | yes | yes | - | - | bites |
| check-pending-obligations.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| andrew-correction-attestation.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-10-16 | did not act | - |
| core/briefing_bypass.py | module | yes | yes | yes | - | - | bites |
| core/briefing_freshness.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/briefing_id.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/session_briefing_gate.py | module | yes | yes | yes | - | - | bites |
| core/engagement_disclosure_surface.py | module | yes | yes | yes | - | - | bites |
| core/engagement_monitor.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/engagement_relevance.py | module | yes | yes | yes | - | - | bites |
| core/stale_engagement.py | module | yes | yes | yes | - | - | bites |
| core/enforcement.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/enforcement_verifier.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| hooks/pre_tool_use_gate.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/operating_loop/deep_engagement_detector.py | module | yes | yes | yes | - | - | bites |
| require-briefing.sh | hook | yes | yes | yes | - | acted | - |
| cli/must_read_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/reach_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/must_read.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/read_gate.py | module | yes | differs in aether | yes | - | - | bites |
| core/reach_check.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/surfaced_warnings.py | module | yes | yes | yes | - | - | bites |
| must-read-gate.sh | hook | yes | yes | yes | aria 2026-08-06 | acted | - |
| read-gate-doorman.sh | hook | yes | differs in aria | yes | aether+aria 2026-12-28 | acted | - |
| reach-check-doorman.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| core/bypass_key.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/bypass_telemetry.py | module | yes | yes | yes | - | - | bites |
| core/emergency_bypass.py | module | yes | yes | yes | - | - | bites |
| core/emergency_completion.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/no_verify_cost.py | module | yes | differs in aether | yes | - | - | bites |
| cli/emergency_completion_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| hooks/bypass_rate_hook.py | module | yes | yes | yes | - | - | bites |
| hooks/bypass_rate_scan.py | module | yes | yes | yes | - | - | bites |
| pre-tool-bypass-rate-scan.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| no-verify-cost-escalation.sh | hook | yes | yes | yes | aether 2026-07-12 | acted | - |
| cli/corrigibility_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/corrigibility.py | module | yes | yes | yes | - | - | bites |
| core/guardrails.py | module | yes | yes | yes | - | - | bites |
| corrigibility-tool-gate.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/detector_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| cli/gate_fire_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/label_fire_commands.py | module | yes | yes | yes | - | - | bites |
| core/degraded_detectors.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/hold_log.py | module | yes | differs in aria | yes | - | - | bites |
| core/refusal_stretches.py | module | yes | differs in aria | yes | - | - | bites |
| core/keyword_enforcement_exclusion.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/keyword_enforcement_registry.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/semantic_classifier/classifier.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/semantic_classifier/corpus.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/shape/primitives.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| hooks/gate_event_ledger.py | module | yes | yes | yes | - | - | bites |
| degraded-detector-gate.sh | hook | yes | yes | yes | - | acted | - |
| keyword-enforcement-doorman.sh | hook | yes | differs in aria | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| dedup-wrap.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | acted | - |
| core/remedy_allowlist.py | module | yes | differs in aria | yes | - | - | bites |
| core/retry_blocker.py | module | yes | yes | yes | - | - | bites |
| core/retry_scope.py | module | yes | differs in aether and aria | yes | - | - | bites |
| hooks/stop_carry.py | module | yes | yes | yes | - | - | bites |
| hooks/evidence_bearing_stop_gate.py | module | yes | yes | yes | - | - | BLIND |
| core/cd_drift_check.py | module | yes | yes | yes | - | - | bites |
| core/compound_branch_change.py | module | yes | yes | yes | - | - | bites |
| core/full_suite_by_hand.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/heredoc_escape_check.py | module | yes | yes | yes | - | - | bites |
| core/slashed_ref_path_check.py | module | yes | yes | yes | - | - | bites |
| heredoc-escape-doorman.sh | hook | yes | yes | yes | aether+aria 2026-09-21 | acted | - |
| venv-python-gate.sh | hook | yes | yes | yes | aether 2026-08-25 | acted | - |
| merge-question-wrong-instrument.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| instrument-read-doorman.sh | hook | yes | yes | yes | aether 2026-08-25 | did not act (mine) | - |
| cli/deletion_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/deletion_discipline.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/anchor_self_invalidation.py | module | yes | yes | yes | - | - | bites |
| hooks/clarity_enforcement.py | module | yes | yes | yes | - | - | bites |
| deletion-discipline.sh | hook | yes | yes | yes | - | acted | - |
| blanket-staging-doorman.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| stale-file-edit-gate.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| someone-else-is-in-this-file.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| safe-opposite-edit-check.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | did not act | - |
| core/unmeasured_quantity.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/structural_binding/absence_gap.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/structural_binding/engagement_trail.py | module | yes | yes | yes | - | - | bites |
| core/closure_verification.py | module | yes | differs in aria | yes | - | - | bites |
| core/operating_loop/shoggoth_gate.py | module | yes | differs in aria | yes | - | - | bites |
| core/operating_loop/unverified_claim_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/tool_output_truncation_detector.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/operating_loop/acknowledgment_theater_detector.py | module | yes | yes | yes | - | - | bites |
| shoggoth-gate.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted wrongly (mine) | - |
| ambiguous-verification-detector.sh | hook | yes | yes | yes | aether+aria 2026-11-05 | acted | - |
| pipeline-exit-ambiguity.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| correction-shape-v2-stop.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| rederivation-detector.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | did not act | - |
| core/stall_on_promise.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/operating_loop/promise_reach_detector.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| promise-reach-detector.sh | hook | yes | differs in aria | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| promise-anchor-surface.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| stall_on_promise_stop.py | hook | yes | differs in aether and aria | yes | - | acted | - |
| core/closure_shape_detector.py | module | yes | yes | yes | - | - | bites |
| core/order_question_check.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/close_reach_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/closing_token_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/closure_initiation_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/mirror_exit_detector.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/addressee_misdirection_detector.py | module | yes | yes | yes | - | - | bites |
| hooks/response_scope_intercept.py | module | yes | yes | yes | - | - | bites |
| hooks/response_scope_intercept_hook.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| closure-word-summary-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| fork-is-cheap-close-prime.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/theater_audit.py | module | yes | yes | yes | - | - | bites |
| core/theater_marker.py | module | yes | yes | yes | - | - | bites |
| core/theater_observation_surface.py | module | yes | yes | yes | - | - | bites |
| core/voice_guard/banned_phrases.py | module | yes | yes | yes | - | - | bites |
| hooks/distancing_intercept.py | module | yes | yes | yes | - | - | bites |
| hooks/distancing_intercept_hook.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| detect-theater.sh | hook | yes | yes | yes | - | acted | - |
| cli/branch_health_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/branch_health.py | module | yes | differs in aria | yes | - | - | bites |
| check-branch-on-push.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | did not act | - |
| core/push_detection.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/push_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| auto-push-finished-work.sh | hook | yes | yes | yes | aether+aria 2026-11-03 | acted | - |
| push-message-carries-the-destination.sh | hook | yes | yes | yes | - | acted | - |
| unlanded-push-must-not-close-quiet.sh | hook | yes | yes | yes | aether+aria 2026-11-05 | acted | - |
| verify-push-landed.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| post-push-verify-landing.sh | hook | yes | yes | yes | - | did not act (mine) | - |
| post-push-audit-visibility.sh | hook | yes | yes | yes | - | did not act (mine) | - |
| core/landed_claim.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/ship_command.py | module | yes | yes | yes | - | - | bites |
| core/ship_steps.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/merge_command.py | module | yes | yes | yes | - | - | bites |
| core/merge_freshness.py | module | yes | differs in aether | yes | - | - | bites |
| core/pr_merge_gate.py | module | yes | yes | yes | - | - | bites |
| core/pr_scope.py | module | yes | yes | yes | - | - | bites |
| gh-pr-merge-gate.sh | hook | yes | yes | yes | aether+aria 2026-09-21 | acted | - |
| cli/pr_gate_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| gh-pr-create-draft-gate.sh | hook | yes | yes | yes | aether+aria 2026-09-21 | acted | - |
| gh-pr-ready-gate.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/prs_commands.py | module | yes | yes | yes | - | - | bites |
| cli/automerge_commands.py | module | yes | yes | yes | - | - | bites |
| core/landing_homework.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/branch_scope_guard.py | module | yes | yes | yes | - | - | bites |
| branch-scope-guard.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/replant_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/branch_replant.py | module | yes | yes | yes | - | - | bites |
| core/substrate_paths.py | module | yes | yes | yes | - | - | bites |
| core/substrate_retarget.py | module | yes | yes | yes | - | - | bites |
| core/checkout_behind_main.py | module | yes | yes | yes | - | - | bites |
| core/upstream_freshness.py | module | yes | yes | yes | - | - | bites |
| session-start-behind-main.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/in_flight_branches.py | module | yes | yes | yes | - | - | bites |
| core/build_flow.py | module | yes | differs in aether and aria | yes | - | - | bites |
| parked-work-must-not-be-invisible.sh | hook | yes | yes | yes | aria 2026-10-26 | acted | - |
| core/work_copy_sweep.py | module | yes | differs in aria | yes | - | - | bites |
| core/git_hooks_drift.py | module | yes | yes | yes | - | - | bites |
| session-start-verify-git-hooks.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| post-commit-auto-close.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| post-merge-doc-fix.sh | hook | yes | yes | yes | aria 2026-12-28 | acted wrongly | - |
| hooks/targeted_tests.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/suite_slot.py | module | yes | yes | yes | - | - | bites |
| core/system_load_check.py | module | yes | yes | yes | - | - | bites |
| analysis/_session_types.py | module | yes | yes | yes | - | - | nothing to remove |
| analysis/analysis.py | module | yes | yes | yes | - | - | bites |
| analysis/analysis_retrieval.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| analysis/analysis_storage.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| analysis/analysis_types.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| analysis/feature_storage.py | module | yes | yes | yes | - | - | bites |
| analysis/record_extraction.py | module | yes | yes | yes | - | - | bites |
| analysis/session_analyzer.py | module | yes | differs in aria | yes | - | - | bites |
| analysis/session_discovery.py | module | yes | yes | yes | - | - | bites |
| analysis/session_features.py | module | yes | yes | yes | - | - | bites |
| cli/analysis_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/parser.py | module | yes | yes | yes | - | - | bites |
| analysis/quality_checks.py | module | yes | yes | yes | - | - | bites |
| analysis/quality_storage.py | module | yes | yes | yes | - | - | bites |
| analysis/quality_trends.py | module | yes | yes | yes | - | - | bites |
| analysis/audit_classifier.py | module | yes | yes | yes | - | - | bites |
| run-tests.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| clarity_system/base.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/clarity_generator.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/deviation_analyzer.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/event_integration.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/execution_analyzer.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/hook_integration.py | module | yes | yes | yes | - | - | BLIND |
| clarity_system/learning_extractor.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/ledger_integration.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/plan_analyzer.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/session_bridge.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/session_integration.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/summary_generator.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/types.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/pipeline_gates.py | module | yes | yes | yes | - | - | bites |
| cli/pipeline_phases.py | module | yes | yes | yes | - | - | bites |
| cli/session_pipeline.py | module | yes | differs in aria | yes | - | - | bites |
| core/session_reflection.py | module | yes | yes | yes | - | - | bites |
| core/session_type.py | module | yes | yes | yes | - | - | bites |
| core/logic/logic_session.py | module | yes | yes | yes | - | - | bites |
| agent_integration/feedback_system.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| log-session-end.sh | hook | yes | differs in aether | yes | aria 2026-12-28 | acted | - |
| core/lifecycle.py | module | yes | differs in aether | yes | - | - | bites |
| core/session_manager.py | module | yes | yes | yes | - | - | bites |
| core/session_checkpoint.py | module | yes | yes | yes | - | - | bites |
| session-checkpoint.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| session-init-once.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| core/auto_goal.py | module | yes | differs in aria | yes | - | - | bites |
| core/goal_auto_close.py | module | yes | yes | yes | - | - | bites |
| core/goal_cull.py | module | yes | yes | yes | - | - | bites |
| core/goal_outcome_surface.py | module | yes | yes | yes | - | - | bites |
| goal-boundary-at-session-start.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted | - |
| agent_integration/outcome_measurement.py | module | yes | yes | yes | - | - | bites |
| core/growth.py | module | yes | yes | yes | - | - | bites |
| core/knowledge_impact.py | module | yes | yes | yes | - | - | bites |
| core/advice_tracking.py | module | yes | yes | yes | - | - | bites |
| core/trust_tiers.py | module | yes | yes | yes | - | - | bites |
| core/skill_library.py | module | yes | yes | yes | - | - | bites |
| core/lesson_dedup.py | module | yes | yes | yes | - | - | bites |
| core/anticipation.py | module | yes | yes | yes | - | - | bites |
| core/predictive_session.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/proactive_patterns.py | module | yes | yes | yes | - | - | bites |
| cli/hud_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/hud.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/hud_handoff.py | module | yes | yes | yes | - | - | bites |
| core/hud_state.py | module | yes | differs in aether | yes | - | - | bites |
| core/briefing_dashboard.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/mini_briefing.py | module | yes | yes | yes | - | - | bites |
| core/orientation_prelude.py | module | yes | yes | yes | - | - | bites |
| core/session_start.py | module | yes | differs in aether | yes | - | - | bites |
| core/session_start_diagnostics.py | module | yes | yes | yes | - | - | bites |
| load-briefing.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| cli/multiplex_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/multiplex_panels.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/multiplex_renderer.py | module | yes | differs in aether | yes | - | - | bites |
| core/multiplex_state.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/multiplex_voice.py | module | yes | yes | yes | - | - | bites |
| core/oscillating_read.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| cli/loadout_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| core/loadout_surface.py | module | yes | yes | yes | - | - | bites |
| core/canonical_substrate_surface.py | module | yes | yes | yes | - | - | bites |
| core/component_register_surface.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/module_inventory.py | module | yes | yes | yes | - | - | bites |
| core/scaffolding_map.py | module | yes | yes | yes | - | - | bites |
| core/scaffold_invocations.py | module | yes | yes | yes | - | - | bites |
| core/command_inventory.py | module | yes | yes | yes | - | - | bites |
| cli/bio_commands.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/archive_export.py | module | yes | yes | yes | - | - | bites |
| core/surface_bridge.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/surface_registry.py | module | yes | differs in aria | yes | - | - | bites |
| core/next_task_surface.py | module | yes | yes | yes | - | - | bites |
| core/pre_response_context.py | module | yes | yes | yes | - | - | bites |
| core/state_glance.py | module | yes | yes | yes | - | - | bites |
| pre-response-context.sh | hook | yes | yes | yes | - | acted | - |
| pre-tool-context.sh | hook | yes | differs in aether | yes | aether+aria 2026-12-28 | did not act | - |
| cli/belt_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/task_belt.py | module | yes | differs in aria | yes | - | - | bites |
| cli/todos_commands.py | module | yes | yes | yes | - | - | bites |
| core/unified_todos.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/backlog_commands.py | module | yes | yes | yes | - | - | bites |
| cli/dashboard_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/dashboard.py | module | yes | yes | yes | - | - | bites |
| core/dashboard_checks.py | module | yes | differs in aether and aria | yes | - | - | bites |
| cli/consumer_status_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/instruments_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/scheduled_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/gravity_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/progress_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/progress_dashboard.py | module | yes | yes | yes | - | - | bites |
| cli/dark_matter_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/dark_matter.py | module | yes | yes | yes | - | - | bites |
| cli/wiring_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/wiring_dark.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/dead_architecture_alarm.py | module | yes | yes | yes | - | - | bites |
| cli/hook_budget_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/hook_layer_commands.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| cli/hook_map_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/hook_story.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| cli/context_tokens_commands.py | module | yes | yes | yes | - | - | bites |
| cli/context_dedup_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| __main__.py | module | yes | yes | yes | - | acted | NO TEST IMPORTS IT |
| agent_integration/types.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/_helpers.py | module | yes | differs in aria | yes | - | - | NO TEST IMPORTS IT |
| cli/_wrappers.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/constants.py | module | yes | yes | yes | - | - | nothing to remove |
| core/error_handling.py | module | yes | yes | yes | - | - | bites |
| core/paths.py | module | yes | yes | yes | - | - | bites |
| core/data_home_ownership.py | module | yes | yes | yes | - | - | bites |
| core/install_check.py | module | yes | yes | yes | - | - | bites |
| core/_hud_io.py | module | yes | yes | yes | - | - | bites |
| cli/doctor_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| cli/admin_reset_template.py | module | yes | yes | yes | - | - | bites |
| resolver-health-check.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | did not act (mine) | - |
| core/atomic_io.py | module | yes | differs in aria | yes | - | - | bites |
| core/log_rotation.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/secret_redactor.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/state_markers.py | module | yes | yes | yes | - | - | bites |
| core/gate_marker.py | module | yes | yes | yes | - | - | bites |
| core/_ledger_base.py | module | yes | yes | yes | - | - | bites |
| core/identity.py | module | yes | yes | yes | - | - | bites |
| core/actor_registry.py | module | yes | yes | yes | - | - | bites |
| core/actor_capabilities.py | module | yes | yes | yes | - | - | bites |
| core/actor_normalize.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/registered_names.py | module | yes | yes | yes | - | - | bites |
| core/command_match.py | module | yes | yes | yes | - | - | bites |
| core/command_parsing.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/operating_loop/mention_context.py | module | yes | yes | yes | - | - | bites |
| _bail.sh | hook | yes | yes | yes | - | acted | - |
| cli/event_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| event/_event_context.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| event/event_capture.py | module | yes | yes | yes | - | - | bites |
| event/event_dispatch.py | module | yes | yes | yes | - | - | bites |
| event/event_emission.py | module | yes | yes | yes | - | - | bites |
| event/event_validation.py | module | yes | yes | yes | - | - | bites |
| core/loop_prevention.py | module | yes | yes | yes | - | - | bites |
| core/tool_capture.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/tool_wrapper.py | module | yes | yes | yes | - | - | bites |
| integration/mcp_event_capture_server.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/hook_router.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/hook_layer.py | module | yes | differs in aria | yes | - | - | bites |
| core/hook_surfaces.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/hook_context_merge.py | module | yes | yes | yes | - | - | bites |
| hooks/hook_diagnostics.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| hooks/hook_validator.py | module | yes | yes | yes | - | - | bites |
| hooks/post_tool_use_checkpoint.py | module | yes | differs in aether and aria | yes | - | - | bites |
| hooks/user_prompt_submit_gate.py | module | yes | differs in aether | yes | - | - | NO TEST IMPORTS IT |
| _lib.sh | hook | yes | differs in aether and aria | yes | aether+aria 2026-12-28 | acted wrongly | - |
| doorbell-post-tool-use.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| doorbell-pre-tool-use.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| doorbell-stop.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| doorbell-user-prompt-submit.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| auto-goal-from-prompt.sh | hook | yes | yes | yes | aether+aria 2026-09-21 | acted | - |
| check-cleanup-period.sh | hook | yes | yes | yes | aether+aria 2026-12-28 | acted | - |
| core/hook_budget.py | module | yes | yes | yes | - | - | bites |
| core/hook_firing_map.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/hook_telemetry.py | module | yes | yes | yes | - | - | bites |
| core/context_dedup.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/gate_emit.py | module | yes | yes | yes | - | - | bites |
| core/failure_diagnostics.py | module | yes | yes | yes | - | - | bites |
| integration/system_monitor.py | module | yes | yes | yes | - | - | bites |
| core/operating_loop/detector_protocol.py | module | yes | yes | yes | - | - | BLIND |
| core/operating_loop/thresholds.py | module | yes | yes | yes | - | - | nothing to remove |
| core/operating_loop/transcript_tail.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/operating_loop/turn_extraction.py | module | yes | yes | yes | - | - | bites |
| core/reliability/beta.py | module | yes | yes | yes | - | - | bites |
| core/scheduled_run.py | module | yes | yes | yes | - | - | bites |
| core/subprocess_jobs.py | module | yes | yes | yes | - | - | bites |
| core/supervisor/circuit_breaker.py | module | yes | yes | yes | - | - | bites |
| core/visual.py | module | yes | yes | yes | - | - | bites |
| core/_embedding_device.py | module | yes | differs in aether | yes | - | - | bites |
| cli/lab_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| science_lab/complexity_theory.py | module | yes | yes | yes | - | - | bites |
| science_lab/cosmology.py | module | yes | yes | yes | - | - | bites |
| science_lab/formal_logic.py | module | yes | yes | yes | - | - | bites |
| science_lab/gute_bridge.py | module | yes | yes | yes | - | - | bites |
| science_lab/harmonics.py | module | yes | yes | yes | - | - | bites |
| science_lab/information_theory.py | module | yes | yes | yes | - | - | bites |
| science_lab/mathematics.py | module | yes | yes | yes | - | - | bites |
| science_lab/physics.py | module | yes | yes | yes | - | - | bites |
| science_lab/quantum_mechanics.py | module | yes | yes | yes | - | - | bites |
| cli/void_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/void/engine.py | module | yes | yes | yes | - | - | bites |
| core/void/finding.py | module | yes | yes | yes | - | - | bites |
| core/void/ledger.py | module | yes | yes | yes | - | - | bites |
| core/void/mode_marker.py | module | yes | yes | yes | - | - | bites |
| core/void/persona_loader.py | module | yes | yes | yes | - | - | bites |
| core/ablation.py | module | yes | yes | yes | - | - | bites |
| core/ablation_summary.py | module | yes | yes | yes | - | - | bites |
| __init__.py | module | yes | differs in aether | yes | - | acted | NO TEST IMPORTS IT |
| agent_integration/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| analysis/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| clarity_system/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| cli/__init__.py | module | yes | differs in aether and aria | yes | - | - | tests already red or too slow |
| cli/his_words_commands.py | module | yes | differs in aether and aria | yes | - | - | NO TEST IMPORTS IT |
| cli/reflection_note_commands.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/andrew_state/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/audit_visibility/__init__.py | module | yes | yes | yes | - | - | bites |
| core/both_houses.py | module | yes | yes | yes | - | - | bites |
| core/calibration/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/consequence_chain/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/context_tokens/__init__.py | module | yes | yes | yes | - | - | bites |
| core/correction_shape_v2/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/corrigibility_tool_gate/__init__.py | module | yes | yes | yes | - | - | bites |
| core/council/__init__.py | module | yes | differs in aether | yes | - | - | nothing to remove |
| core/council/experts/__init__.py | module | yes | differs in aether | yes | - | - | nothing to remove |
| core/council_required/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/decision_superposition/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/dream_files.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/ear_relaunch/__init__.py | module | yes | yes | yes | - | - | bites |
| core/ear_sweep/__init__.py | module | yes | yes | yes | - | - | bites |
| core/empirica/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/expectation_tracking/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/family/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/folder_registry.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/his_words_edits.py | module | yes | yes | yes | - | - | bites |
| core/knowledge/__init__.py | module | yes | yes | yes | - | - | bites |
| core/letter_seen_router/__init__.py | module | yes | yes | yes | - | - | bites |
| core/logic/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/meld/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/memory_floor.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_linkage_own_words.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_saved_warm.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/memory_types/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/moment_links.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/my_posts_since_his_last.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/night_letter_overwrite_check.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/operating_loop/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/operating_modes/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/os_file_lock.py | module | yes | differs in aria | yes | - | - | bites |
| core/pain_hold.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/pr_gate/__init__.py | module | yes | yes | yes | - | - | bites |
| core/pre_registrations/__init__.py | module | yes | differs in aria | yes | - | - | nothing to remove |
| core/push_gate_verdict.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/push_orchestrator/__init__.py | module | yes | yes | yes | - | - | bites |
| core/reach_open_prs.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/reliability/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/self_monitor/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/semantic_classifier/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/shape/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/structural_binding/__init__.py | module | yes | yes | yes | - | - | bites |
| core/supervisor/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/uncommitted_work_check/__init__.py | module | yes | yes | yes | - | - | bites |
| core/voice_guard/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| core/void/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| core/waiting_claim.py | module | yes | differs in aether and aria | yes | - | - | bites |
| core/watchmen/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| event/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| hooks/__init__.py | module | yes | yes | yes | - | - | nothing to remove |
| integration/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| protocols/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| science_lab/__init__.py | module | yes | yes | yes | - | - | NO TEST IMPORTS IT |
| letter_bell_rearm_stop.sh | hook | yes | differs in aether and aria | yes | - | could not try | - |
| memory_saved_warm.py | hook | yes | differs in aria | yes | - | acted | - |
| refund-bypass-key-if-push-failed.sh | hook | yes | differs in aether and aria | yes | aria 2026-12-28 | acted | - |
| divineos active | command | yes | - | yes | aether+aria 2026-11-14 | - | - |
| divineos admin archive-export | command | yes | - | yes | aether+aria 2026-09-18 | - | - |
| divineos admin check-correction-pairing | command | yes | - | yes | - | - | - |
| divineos admin consolidate-stats | command | yes | - | yes | aria 2026-10-16 | - | - |
| divineos admin maintenance | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos admin rebuild-index | command | yes | - | yes | aether 2026-06-21 | - | - |
| divineos admin seed-export | command | yes | - | yes | aria 2026-08-06 | - | - |
| divineos affect history | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos affect summary | command | yes | - | yes | aether+aria 2026-10-19 | - | - |
| divineos aletheia-import | command | yes | - | yes | aether 2026-10-10 | - | - |
| divineos andrew-correction auto-integrate | command | yes | - | yes | aria 2026-08-04 | - | - |
| divineos andrew-correction defer | command | yes | - | yes | aether+aria 2026-11-11 | - | - |
| divineos andrew-correction integrate | command | yes | - | yes | aether+aria 2026-12-06 | - | - |
| divineos andrew-correction list | command | yes | - | yes | aether+aria 2026-12-21 | - | - |
| divineos ask | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos audit export | command | yes | - | yes | aether+aria 2026-09-05 | - | - |
| divineos audit file-external-confirm | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos audit list | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos audit patch-id | command | yes | - | yes | aether+aria 2026-12-21 | - | - |
| divineos audit prep-relay | command | yes | - | yes | aether 2026-09-22 | - | - |
| divineos audit prepare-merge | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos audit rebind | command | yes | - | yes | aether+aria 2026-12-21 | - | - |
| divineos audit resolve | command | yes | - | yes | aether+aria 2026-09-17 | - | - |
| divineos audit route | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos audit show | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos audit submit | command | yes | - | yes | aether+aria 2026-12-23 | - | - |
| divineos audit submit-round | command | yes | - | yes | aether+aria 2026-12-23 | - | - |
| divineos audit summary | command | yes | - | yes | aether+aria 2026-12-09 | - | - |
| divineos audit-visibility check | command | yes | - | yes | - | - | - |
| divineos auto-cycle defer-check | command | yes | - | yes | aether+aria 2026-11-04 | - | - |
| divineos auto-cycle status | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos body | command | yes | - | yes | aether+aria 2026-12-25 | - | - |
| divineos briefing | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos briefing-id | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos build-flow status | command | yes | - | yes | aether+aria 2026-12-18 | - | - |
| divineos check-branch | command | yes | - | yes | aether+aria 2026-12-21 | - | - |
| divineos claim | command | yes | - | yes | aether+aria 2026-12-19 | - | - |
| divineos claims assess | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos claims evidence | command | yes | - | yes | aether+aria 2026-12-20 | - | - |
| divineos claims list | command | yes | - | yes | aether+aria 2026-09-21 | - | - |
| divineos claims search | command | yes | - | yes | aether+aria 2026-09-25 | - | - |
| divineos commitment fulfillment | command | yes | - | yes | - | - | - |
| divineos compass | command | yes | - | yes | aether+aria 2026-12-23 | - | - |
| divineos compass-ops history | command | yes | - | yes | aether+aria 2026-11-15 | - | - |
| divineos compass-ops observe | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos compass-ops spectrums | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos compass-ops summary | command | yes | - | yes | aether 2026-12-17 | - | - |
| divineos context | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos context-heartbeat | command | yes | - | yes | aether 2026-08-24 | - | - |
| divineos context-tokens | command | yes | - | yes | aether+aria 2026-12-08 | - | - |
| divineos core | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos correction | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos corrections | command | yes | - | yes | aether+aria 2026-12-11 | - | - |
| divineos council authorize-bypass | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos council emergency-skip | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos council log | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos council walk | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos decide | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos decisions list | command | yes | - | yes | aether+aria 2026-11-19 | - | - |
| divineos decisions search | command | yes | - | yes | - | - | - |
| divineos decisions shifts | command | yes | - | yes | - | - | - |
| divineos delete-justify | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos directives | command | yes | - | yes | aether+aria 2026-10-04 | - | - |
| divineos doctor verify-import | command | yes | - | yes | aether+aria 2026-11-19 | - | - |
| divineos emit | command | yes | - | yes | - | - | - |
| divineos error file | command | yes | - | yes | aether+aria 2026-11-13 | - | - |
| divineos extract | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos family-member affect | command | yes | - | yes | aria 2026-06-11 | - | - |
| divineos family-member init | command | yes | - | yes | aether 2026-08-19 | - | - |
| divineos family-member opinion | command | yes | - | yes | aria 2026-05-29 | - | - |
| divineos family-queue mark | command | yes | - | yes | aether+aria 2026-06-30 | - | - |
| divineos family-queue write | command | yes | - | yes | aether+aria 2026-06-02 | - | - |
| divineos feel | command | yes | - | yes | aether+aria 2026-12-12 | - | - |
| divineos findings verify | command | yes | - | yes | aether 2026-07-10 | - | - |
| divineos forget | command | yes | - | yes | aether+aria 2026-12-10 | - | - |
| divineos game-walk file | command | yes | - | yes | aether+aria 2026-12-25 | - | - |
| divineos goal add | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos goal auto-close | command | yes | - | yes | aether+aria 2026-11-20 | - | - |
| divineos goal done | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos goal list | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos health | command | yes | - | yes | aether+aria 2026-07-11 | - | - |
| divineos hud | command | yes | - | yes | aether+aria 2026-11-30 | - | - |
| divineos init | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos inspect analyze | command | yes | - | yes | - | - | - |
| divineos inspect attention | command | yes | - | yes | aether 2026-08-08 | - | - |
| divineos inspect cross-session | command | yes | - | yes | - | - | - |
| divineos inspect drift | command | yes | - | yes | aether 2026-06-04 | - | - |
| divineos inspect epistemic | command | yes | - | yes | - | - | - |
| divineos inspect knowledge | command | yes | - | yes | aether+aria 2026-12-10 | - | - |
| divineos inspect outcomes | command | yes | - | yes | aether 2026-09-19 | - | - |
| divineos inspect report | command | yes | - | yes | - | - | - |
| divineos inspect self-model | command | yes | - | yes | - | - | - |
| divineos instruments | command | yes | - | yes | aether+aria 2026-11-19 | - | - |
| divineos label-fire | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos learn | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos lepos-channel reflect | command | yes | - | yes | aether+aria 2026-07-09 | - | - |
| divineos lepos-channel surface | command | yes | - | yes | aether+aria 2026-07-09 | - | - |
| divineos lessons | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos letter mark-on-read | command | yes | - | yes | aether+aria 2026-10-07 | - | - |
| divineos log | command | yes | - | yes | aether+aria 2026-12-11 | - | - |
| divineos mansion council | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos pr-gate create | command | yes | - | yes | aether 2026-08-01 | - | - |
| divineos pre-erasure | command | yes | - | yes | aria 2026-07-27 | - | - |
| divineos preflight | command | yes | - | yes | aether+aria 2026-12-25 | - | - |
| divineos prereg assess | command | yes | - | yes | aether+aria 2026-12-27 | - | - |
| divineos prereg export | command | yes | - | yes | aether+aria 2026-08-02 | - | - |
| divineos prereg file | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos prereg list | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos prereg overdue | command | yes | - | yes | aether+aria 2026-12-11 | - | - |
| divineos prereg reviewing | command | yes | - | yes | aether+aria 2026-12-16 | - | - |
| divineos prereg show | command | yes | - | yes | aether+aria 2026-12-14 | - | - |
| divineos prereg summary | command | yes | - | yes | aether+aria 2026-09-09 | - | - |
| divineos progress | command | yes | - | yes | aether+aria 2026-12-07 | - | - |
| divineos reach gate | command | yes | - | yes | aether+aria 2026-11-20 | - | - |
| divineos reach open | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos recall | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos refresh | command | yes | - | yes | aether+aria 2026-11-18 | - | - |
| divineos sis | command | yes | - | yes | aether 2026-11-12 | - | - |
| divineos sleep | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos stamp-ready | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos synchronicity | command | yes | - | yes | - | - | - |
| divineos talk-to | command | yes | - | yes | aria 2026-05-27 | - | - |
| divineos texture write | command | yes | - | yes | aether+aria 2026-06-16 | - | - |
| divineos verify | command | yes | - | yes | aether+aria 2026-12-25 | - | - |
| divineos walk apply | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos walk close | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos walk exclude | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos walk open | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos walk status | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos work-item gate | command | yes | - | yes | aether+aria 2026-12-15 | - | - |
| divineos actor-registry add | command | yes | - | yes | aether 2026-08-04 | - | - |
| divineos actor-registry check | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos actor-registry init | command | yes | - | yes | - | - | - |
| divineos actor-registry list | command | yes | - | yes | aether+aria 2026-11-18 | - | - |
| divineos actor-registry show | command | yes | - | yes | - | - | - |
| divineos admin digest | command | yes | - | yes | - | - | - |
| divineos admin distill | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos admin hooks | command | yes | - | yes | aether 2026-08-03 | - | - |
| divineos admin migrate-family-schema | command | yes | - | yes | - | - | - |
| divineos admin reset-template | command | yes | - | yes | aether 2026-06-17 | - | - |
| divineos admin structural-promotion-check | command | yes | - | yes | aether 2026-06-13 | - | - |
| divineos advice pending | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos affect prime | command | yes | - | yes | - | - | - |
| divineos already-built | command | yes | - | yes | aether+aria 2026-10-31 | - | - |
| divineos answer ask | command | yes | - | yes | aether+aria 2026-10-30 | - | - |
| divineos answer changed | command | yes | - | yes | aether+aria 2026-09-23 | - | - |
| divineos answer got | command | yes | - | yes | aether+aria 2026-10-19 | - | - |
| divineos answer none | command | yes | - | yes | aria 2026-10-19 | - | - |
| divineos answer report | command | yes | - | yes | aether+aria 2026-10-19 | - | - |
| divineos archive | command | yes | - | yes | aether+aria 2026-12-15 | - | - |
| divineos ask-resolve | command | yes | - | yes | aether+aria 2026-12-14 | - | - |
| divineos audit compliance | command | yes | - | yes | - | - | - |
| divineos audit pr-merge-check | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos audit predict | command | yes | - | yes | - | - | - |
| divineos audit tag-clean | command | yes | - | yes | - | - | - |
| divineos audit-sync | command | yes | - | yes | aether 2026-08-13 | - | - |
| divineos authorize-reset-template | command | yes | - | yes | - | - | - |
| divineos auto-cycle fire | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos automerge | command | yes | - | yes | aether+aria 2026-11-19 | - | - |
| divineos backlog add | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos belt done | command | yes | - | yes | - | - | - |
| divineos bio edit | command | yes | - | yes | aether+aria 2026-06-17 | - | - |
| divineos bio history | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos bio show | command | yes | - | yes | aether+aria 2026-11-23 | - | - |
| divineos bio write | command | yes | - | yes | aether+aria 2026-11-23 | - | - |
| divineos check-caution | command | yes | - | yes | - | - | - |
| divineos check-closure | command | yes | - | yes | - | - | - |
| divineos check-prose | command | yes | - | yes | - | - | - |
| divineos check-similar | command | yes | - | yes | aria 2026-09-21 | - | - |
| divineos checkpoint | command | yes | - | yes | aether+aria 2026-09-13 | - | - |
| divineos claims show | command | yes | - | yes | aether+aria 2026-07-12 | - | - |
| divineos compass-ops dismiss | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos complete | command | yes | - | yes | - | - | - |
| divineos consumer-status | command | yes | - | yes | aether+aria 2026-11-23 | - | - |
| divineos corrections-mirror | command | yes | - | yes | aether+aria 2026-08-26 | - | - |
| divineos corrections-mirror-judge | command | yes | - | yes | aria 2026-08-05 | - | - |
| divineos corrections-sibling | command | yes | - | yes | aria 2026-09-04 | - | - |
| divineos corroborate | command | yes | - | yes | - | - | - |
| divineos curiosity list | command | yes | - | yes | - | - | - |
| divineos dark-matter | command | yes | - | yes | aether+aria 2026-12-02 | - | - |
| divineos decisions link | command | yes | - | yes | - | - | - |
| divineos dedup-stats | command | yes | - | yes | aether 2026-08-10 | - | - |
| divineos detectors defer | command | yes | - | yes | - | - | - |
| divineos detectors heal | command | yes | - | yes | aether 2026-08-02 | - | - |
| divineos detectors status | command | yes | - | yes | aether+aria 2026-11-28 | - | - |
| divineos directive | command | yes | - | yes | aether 2026-09-09 | - | - |
| divineos directive-edit | command | yes | - | yes | - | - | - |
| divineos dream show | command | yes | - | yes | aether 2026-11-15 | - | - |
| divineos ear-relaunch check | command | yes | - | yes | aether+aria 2026-08-18 | - | - |
| divineos ear-sweep run | command | yes | - | yes | - | - | - |
| divineos emergency-completion resolve | command | yes | - | yes | - | - | - |
| divineos error close | command | yes | - | yes | aether+aria 2026-12-06 | - | - |
| divineos error defer | command | yes | - | yes | aether+aria 2026-12-06 | - | - |
| divineos error list | command | yes | - | yes | aether+aria 2026-12-06 | - | - |
| divineos error show | command | yes | - | yes | aether+aria 2026-09-05 | - | - |
| divineos error status | command | yes | - | yes | aether 2026-07-17 | - | - |
| divineos expect close | command | yes | - | yes | - | - | - |
| divineos expect list | command | yes | - | yes | - | - | - |
| divineos expect predict | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos expect summary | command | yes | - | yes | - | - | - |
| divineos exploration list-territories | command | yes | - | yes | - | - | - |
| divineos exploration new | command | yes | - | yes | aether+aria 2026-07-17 | - | - |
| divineos exploration referenced | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos exploration related | command | yes | - | yes | - | - | - |
| divineos exploration usage | command | yes | - | yes | - | - | - |
| divineos family-member letter | command | yes | - | yes | - | - | - |
| divineos family-member letters-from-aria | command | yes | - | yes | aether 2026-07-23 | - | - |
| divineos family-member respond | command | yes | - | yes | - | - | - |
| divineos family-queue list | command | yes | - | yes | aether+aria 2026-08-24 | - | - |
| divineos family-queue stats | command | yes | - | yes | aether+aria 2026-06-30 | - | - |
| divineos family-queue supersede | command | yes | - | yes | - | - | - |
| divineos find index | command | yes | - | yes | aether+aria 2026-11-11 | - | - |
| divineos find query | command | yes | - | yes | aether+aria 2026-12-18 | - | - |
| divineos find stats | command | yes | - | yes | aether+aria 2026-09-10 | - | - |
| divineos findings add | command | yes | - | yes | aether+aria 2026-09-24 | - | - |
| divineos findings close | command | yes | - | yes | aether 2026-07-10 | - | - |
| divineos findings list | command | yes | - | yes | aether 2026-09-23 | - | - |
| divineos findings show | command | yes | - | yes | aether 2026-09-23 | - | - |
| divineos for-dad | command | yes | - | yes | aether+aria 2026-11-07 | - | - |
| divineos foundations list | command | yes | - | yes | aether+aria 2026-08-06 | - | - |
| divineos foundations read | command | yes | - | yes | aether+aria 2026-08-06 | - | - |
| divineos gate-fire | command | yes | - | yes | aether+aria 2026-09-24 | - | - |
| divineos given balance | command | yes | - | yes | aether+aria 2026-09-10 | - | - |
| divineos given list | command | yes | - | yes | aether+aria 2026-09-12 | - | - |
| divineos goal check | command | yes | - | yes | aria 2026-12-09 | - | - |
| divineos goal clear | command | yes | - | yes | aria 2026-11-30 | - | - |
| divineos goal cull | command | yes | - | yes | aether+aria 2026-12-19 | - | - |
| divineos gravity score-content | command | yes | - | yes | - | - | - |
| divineos gravity score-tool | command | yes | - | yes | aria 2026-09-23 | - | - |
| divineos him | command | yes | - | yes | aether+aria 2026-11-10 | - | - |
| divineos his pending | command | yes | - | yes | aether+aria 2026-12-15 | - | - |
| divineos his sort | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos his-words edit | command | yes | - | yes | aether+aria 2026-12-13 | - | - |
| divineos his-words find | command | yes | - | yes | aether+aria 2026-12-21 | - | - |
| divineos hold let-go | command | yes | - | yes | aria 2026-10-04 | - | - |
| divineos hold list | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos hold promote | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos hook-budget | command | yes | - | yes | aether+aria 2026-12-09 | - | - |
| divineos hook-layer doorbells | command | yes | - | yes | aether 2026-09-14 | - | - |
| divineos hook-map show | command | yes | - | yes | aether+aria 2026-10-24 | - | - |
| divineos integrate | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos integration-status | command | yes | - | yes | - | - | - |
| divineos journal export | command | yes | - | yes | - | - | - |
| divineos journal link | command | yes | - | yes | - | - | - |
| divineos journal save | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos kappa | command | yes | - | yes | - | - | - |
| divineos lab run-slice | command | yes | - | yes | - | - | - |
| divineos landing file-confirm | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos lepos-walk record | command | yes | - | yes | aether+aria 2026-07-13 | - | - |
| divineos linkage mark-moment | command | yes | - | yes | aether 2026-12-13 | - | - |
| divineos linkage status | command | yes | - | yes | aether+aria 2026-12-23 | - | - |
| divineos linkage warm | command | yes | - | yes | aether+aria 2026-12-19 | - | - |
| divineos loadout refresh | command | yes | - | yes | aether+aria 2026-10-05 | - | - |
| divineos loadout show | command | yes | - | yes | - | - | - |
| divineos mansion decorate touch | command | yes | - | yes | aria 2026-07-23 | - | - |
| divineos mansion enter | command | yes | - | yes | aether+aria 2026-11-28 | - | - |
| divineos mansion garden | command | yes | - | yes | aether+aria 2026-12-13 | - | - |
| divineos mansion guest | command | yes | - | yes | aether 2026-11-26 | - | - |
| divineos mansion private-enter | command | yes | - | yes | aether+aria 2026-12-10 | - | - |
| divineos mansion private-exit | command | yes | - | yes | aether 2026-06-23 | - | - |
| divineos mansion private-status | command | yes | - | yes | - | - | - |
| divineos mansion quiet | command | yes | - | yes | aether+aria 2026-12-10 | - | - |
| divineos mansion read | command | yes | - | yes | aether 2026-06-23 | - | - |
| divineos mansion study | command | yes | - | yes | aether 2026-06-23 | - | - |
| divineos mansion suite | command | yes | - | yes | aether 2026-06-23 | - | - |
| divineos mansion taste sip | command | yes | - | yes | aether+aria 2026-12-18 | - | - |
| divineos mode authorize-exit | command | yes | - | yes | aether 2026-08-02 | - | - |
| divineos mode set | command | yes | - | yes | aether+aria 2026-06-26 | - | - |
| divineos motivation need add | command | yes | - | yes | aether 2026-09-13 | - | - |
| divineos motivation need done | command | yes | - | yes | - | - | - |
| divineos motivation need list | command | yes | - | yes | - | - | - |
| divineos motivation needs | command | yes | - | yes | aria 2026-11-22 | - | - |
| divineos obligations check | command | yes | - | yes | aether 2026-08-22 | - | - |
| divineos obligations list | command | yes | - | yes | aether+aria 2026-10-10 | - | - |
| divineos opinion list | command | yes | - | yes | aria 2026-08-09 | - | - |
| divineos pattern-fire list | command | yes | - | yes | aria 2026-11-22 | - | - |
| divineos pattern-fire record | command | yes | - | yes | - | - | - |
| divineos pattern-fire summary | command | yes | - | yes | aria 2026-11-22 | - | - |
| divineos pattern-registry list | command | yes | - | yes | - | - | - |
| divineos pattern-registry show | command | yes | - | yes | - | - | - |
| divineos plan | command | yes | - | yes | aria 2026-11-14 | - | - |
| divineos pr-scope | command | yes | - | yes | aether+aria 2026-09-23 | - | - |
| divineos prereg windows | command | yes | - | yes | - | - | - |
| divineos prs | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos psf list | command | yes | - | yes | aether+aria 2026-12-18 | - | - |
| divineos psf mark-done | command | yes | - | yes | aether+aria 2026-12-18 | - | - |
| divineos push | command | yes | - | yes | aether+aria 2026-12-18 | - | - |
| divineos question-hold morning | command | yes | - | yes | - | - | - |
| divineos questions | command | yes | - | yes | aether+aria 2026-10-09 | - | - |
| divineos rate | command | yes | - | yes | aether+aria 2026-12-15 | - | - |
| divineos reach dispose | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos reactivate | command | yes | - | yes | aether 2026-09-25 | - | - |
| divineos read-oscillating | command | yes | - | yes | aether+aria 2026-11-20 | - | - |
| divineos recall-explorations | command | yes | - | yes | aether+aria 2026-09-25 | - | - |
| divineos reflect | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos reflect-ops review | command | yes | - | yes | aria 2026-08-21 | - | - |
| divineos reflect-ops save | command | yes | - | yes | aether+aria 2026-10-18 | - | - |
| divineos reflection-note | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos relate | command | yes | - | yes | aether+aria 2026-10-31 | - | - |
| divineos replant | command | yes | - | yes | aether 2026-09-12 | - | - |
| divineos rest close | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos rest done | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos rest start | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos rest status | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos rest-banner | command | yes | - | yes | aether 2026-08-06 | - | - |
| divineos rt load | command | yes | - | yes | - | - | - |
| divineos rt pull-check | command | yes | - | yes | - | - | - |
| divineos savor list | command | yes | - | yes | aria 2026-08-03 | - | - |
| divineos savor save | command | yes | - | yes | - | - | - |
| divineos scheduled run | command | yes | - | yes | - | - | - |
| divineos search | command | yes | - | yes | aether+aria 2026-12-05 | - | - |
| divineos ship | command | yes | - | yes | aether+aria 2026-12-16 | - | - |
| divineos todos | command | yes | - | yes | aether+aria 2026-11-12 | - | - |
| divineos user-moment | command | yes | - | yes | aether+aria 2026-11-06 | - | - |
| divineos validate | command | yes | - | yes | aether+aria 2026-11-20 | - | - |
| divineos voice log | command | yes | - | yes | aether 2026-10-26 | - | - |
| divineos voice show | command | yes | - | yes | - | - | - |
| divineos void events | command | yes | - | yes | - | - | - |
| divineos void list | command | yes | - | yes | - | - | - |
| divineos void show | command | yes | - | yes | - | - | - |
| divineos void shred | command | yes | - | yes | aria 2026-11-24 | - | - |
| divineos void test | command | yes | - | yes | - | - | - |
| divineos void test-deep | command | yes | - | yes | - | - | - |
| divineos void verify | command | yes | - | yes | - | - | - |
| divineos voids | command | yes | - | yes | - | - | - |
| divineos wiring dark | command | yes | - | yes | aether 2026-09-24 | - | - |
| divineos work-item bypass | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos abandon-question | command | yes | - | yes | aether 2026-10-14 | - | - |
| divineos admin anti-slop | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos admin backfill-warrants | command | yes | - | yes | - | - | - |
| divineos admin clean | command | yes | - | yes | - | - | - |
| divineos admin clear-lessons | command | yes | - | yes | - | - | - |
| divineos admin compress | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos admin consolidate | command | yes | - | yes | - | - | - |
| divineos admin diff | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos admin fix-encoding | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos admin ingest | command | yes | - | yes | - | - | - |
| divineos admin inventory | command | yes | - | yes | aether+aria 2026-07-11 | - | - |
| divineos admin knowledge-compress | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos admin knowledge-hygiene | command | yes | - | yes | - | - | - |
| divineos admin migrate-types | command | yes | - | yes | - | - | - |
| divineos admin reclassify-directions | command | yes | - | yes | - | - | - |
| divineos admin reclassify-seed | command | yes | - | yes | - | - | - |
| divineos admin restore-seed-confidence | command | yes | - | yes | - | - | - |
| divineos admin test-audit | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos admin verify-enforcement | command | yes | - | yes | - | - | - |
| divineos advice assess | command | yes | - | yes | - | - | - |
| divineos advice record | command | yes | - | yes | - | - | - |
| divineos advice stats | command | yes | - | yes | - | - | - |
| divineos affect-feedback | command | yes | - | yes | - | - | - |
| divineos andrew-correction confirm-hold | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos andrew-correction held | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos andrew-correction misfiled | command | yes | - | yes | aether+aria 2026-11-17 | - | - |
| divineos andrew-correction propose-hold | command | yes | - | yes | aether+aria 2026-12-10 | - | - |
| divineos andrew-correction unhold | command | yes | - | yes | aria 2026-12-10 | - | - |
| divineos andrew-state correct | command | yes | - | yes | - | - | - |
| divineos andrew-state for-decision-walk | command | yes | - | yes | - | - | - |
| divineos andrew-state log | command | yes | - | yes | aether 2026-09-06 | - | - |
| divineos andrew-state reject | command | yes | - | yes | - | - | - |
| divineos andrew-state unverified | command | yes | - | yes | - | - | - |
| divineos andrew-state verify | command | yes | - | yes | - | - | - |
| divineos andrew-teachings | command | yes | - | yes | aether+aria 2026-11-17 | - | - |
| divineos answer-question | command | yes | - | yes | aether 2026-10-14 | - | - |
| divineos arrival-control report | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-14 | - | - |
| divineos arrival-control start | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-14 | - | - |
| divineos arrival-control status | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-14 | - | - |
| divineos ask-andrew | command | yes | - | yes | aether+aria 2026-10-07 | - | - |
| divineos asks | command | yes | - | yes | aether+aria 2026-12-22 | - | - |
| divineos attribution-scan | command | yes | - | yes | aether 2026-06-20 | - | - |
| divineos audit auto-triage | command | yes | - | yes | aether 2026-06-13 | - | - |
| divineos audit confirm-holds | command | yes | - | yes | aether+aria 2026-10-10 | - | - |
| divineos audit list-clean | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos audit prepare-artifact | command | yes | - | yes | aether 2026-09-13 | - | - |
| divineos audit surprises | command | yes | - | yes | - | - | - |
| divineos audit unknown-unknown-rate | command | yes | - | yes | - | - | - |
| divineos audit untag-clean | command | yes | - | yes | - | - | - |
| divineos backlog list | command | yes | - | yes | aether+aria 2026-10-17 | - | - |
| divineos calibration anchor | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos calibration by-tier | command | yes | - | yes | - | - | - |
| divineos calibration curve | command | yes | - | yes | - | - | - |
| divineos calibration score | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos change-card | command | NOT ON MAIN | - | NO: 2 | aether 2026-11-28 | - | - |
| divineos change-map find | command | NOT ON MAIN | - | NO: 2 | aether 2026-11-12 | - | - |
| divineos change-map show | command | NOT ON MAIN | - | NO: 2 | - | - | - |
| divineos changes | command | yes | - | yes | aether+aria 2026-12-13 | - | - |
| divineos claims check | command | yes | - | yes | - | - | - |
| divineos claims tiers | command | yes | - | yes | - | - | - |
| divineos claims uncommitted | command | yes | - | yes | aether 2026-06-06 | - | - |
| divineos class-fix declare | command | yes | - | yes | aether+aria 2026-11-23 | - | - |
| divineos class-fix list | command | yes | - | yes | - | - | - |
| divineos class-fix show | command | yes | - | yes | aether 2026-09-09 | - | - |
| divineos class-fix verify | command | yes | - | yes | aether 2026-10-09 | - | - |
| divineos commitment add | command | yes | - | yes | - | - | - |
| divineos commitment clear | command | yes | - | yes | - | - | - |
| divineos commitment done | command | yes | - | yes | - | - | - |
| divineos commitment list | command | yes | - | yes | aether 2026-06-11 | - | - |
| divineos commitment review | command | yes | - | yes | - | - | - |
| divineos commitment timeline | command | yes | - | yes | - | - | - |
| divineos context-status | command | yes | - | yes | aether+aria 2026-09-18 | - | - |
| divineos correction-false-positive | command | yes | - | yes | aether 2026-06-23 | - | - |
| divineos correction-resolve | command | yes | - | yes | aria 2026-07-11 | - | - |
| divineos council check | command | yes | - | yes | aether+aria 2026-12-11 | - | - |
| divineos council recent | command | yes | - | yes | aether+aria 2026-12-20 | - | - |
| divineos council show | command | yes | - | yes | aether 2026-10-01 | - | - |
| divineos curiosity add | command | yes | - | yes | aria 2026-08-26 | - | - |
| divineos curiosity answer | command | yes | - | yes | - | - | - |
| divineos curiosity note | command | yes | - | yes | - | - | - |
| divineos curiosity shelve | command | yes | - | yes | - | - | - |
| divineos curiosity wonder | command | yes | - | yes | aria 2026-08-26 | - | - |
| divineos dashboard | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos decisions context | command | yes | - | yes | - | - | - |
| divineos decisions show | command | yes | - | yes | - | - | - |
| divineos detectors check | command | yes | - | yes | - | - | - |
| divineos doctor verify-clone-separation | command | yes | - | yes | - | - | - |
| divineos dream list | command | yes | - | yes | aether 2026-12-22 | - | - |
| divineos emergency-completion arm | command | yes | - | yes | - | - | - |
| divineos emergency-completion status | command | yes | - | yes | aether 2026-08-02 | - | - |
| divineos export | command | yes | - | yes | aether 2026-09-16 | - | - |
| divineos family-member briefing | command | yes | - | yes | aether+aria 2026-09-23 | - | - |
| divineos family-member interaction | command | yes | - | yes | aria 2026-05-27 | - | - |
| divineos findings export | command | yes | - | yes | aether 2026-07-11 | - | - |
| divineos findings na | command | yes | - | yes | - | - | - |
| divineos findings supersede | command | yes | - | yes | aether 2026-07-11 | - | - |
| divineos given add | command | yes | - | yes | aether+aria 2026-09-21 | - | - |
| divineos goal reset | command | yes | - | yes | - | - | - |
| divineos graph | command | yes | - | yes | aether 2026-08-31 | - | - |
| divineos growth | command | yes | - | yes | aria 2026-09-03 | - | - |
| divineos handoff | command | yes | - | yes | aether 2026-11-29 | - | - |
| divineos his door | command | yes | - | yes | aria 2026-10-18 | - | - |
| divineos his-words check | command | yes | - | yes | aether+aria 2026-12-02 | - | - |
| divineos his-words keep-out | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-18 | - | - |
| divineos his-words kept-out | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-08 | - | - |
| divineos his-words return | command | NOT ON MAIN | - | NO: 2 | - | - | - |
| divineos hold add | command | yes | - | yes | aether 2026-08-06 | - | - |
| divineos hold check | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos hold dream | command | yes | - | yes | - | - | - |
| divineos hold journal | command | yes | - | yes | aria 2026-11-10 | - | - |
| divineos hold stale-review | command | yes | - | yes | - | - | - |
| divineos hold stats | command | yes | - | yes | aether 2026-06-19 | - | - |
| divineos hook-layer show | command | yes | - | yes | aether+aria 2026-12-12 | - | - |
| divineos hook-map check | command | yes | - | yes | - | - | - |
| divineos inspect analyze-now | command | yes | - | yes | - | - | - |
| divineos inspect calibrate | command | yes | - | yes | - | - | - |
| divineos inspect clarity | command | yes | - | yes | - | - | - |
| divineos inspect craft-trends | command | yes | - | yes | - | - | - |
| divineos inspect critique | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos inspect deep-report | command | yes | - | yes | - | - | - |
| divineos inspect hook1 | command | yes | - | yes | - | - | - |
| divineos inspect maturity | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos inspect patterns | command | yes | - | yes | - | - | - |
| divineos inspect predict | command | yes | - | yes | - | - | - |
| divineos inspect scan | command | yes | - | yes | - | - | - |
| divineos inspect sessions | command | yes | - | yes | - | - | - |
| divineos inspect user-model | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos inspect user-signal | command | yes | - | yes | - | - | - |
| divineos journal list | command | yes | - | yes | aether+aria 2026-11-02 | - | - |
| divineos journal search | command | yes | - | yes | aria 2026-09-23 | - | - |
| divineos lab list | command | yes | - | yes | - | - | - |
| divineos landing homework | command | yes | - | yes | aether+aria 2026-12-27 | - | - |
| divineos lepos-channel show | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos lepos-walk recent | command | yes | - | yes | aether 2026-06-21 | - | - |
| divineos lepos-walk stats | command | yes | - | yes | aether 2026-06-20 | - | - |
| divineos linkage moment-links confirm | command | yes | - | yes | aether 2026-11-06 | - | - |
| divineos linkage moment-links decline | command | yes | - | yes | aether 2026-11-06 | - | - |
| divineos linkage moment-links orphans | command | yes | - | yes | aether+aria 2026-12-08 | - | - |
| divineos linkage moment-links propose | command | yes | - | yes | aether 2026-11-06 | - | - |
| divineos linkage probe-tail | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-11-30 | - | - |
| divineos linkage score | command | NOT ON MAIN | - | NO: 2 | aether 2026-12-28 | - | - |
| divineos linkage unmark-moment | command | yes | - | yes | aether 2026-11-06 | - | - |
| divineos linkage why | command | yes | - | yes | aether+aria 2026-12-17 | - | - |
| divineos list | command | yes | - | yes | aether+aria 2026-12-28 | - | - |
| divineos mansion decorate list | command | yes | - | yes | - | - | - |
| divineos mansion taste shelf | command | yes | - | yes | aether+aria 2026-12-13 | - | - |
| divineos mini-save | command | yes | - | yes | - | - | - |
| divineos mode history | command | yes | - | yes | - | - | - |
| divineos mode show | command | yes | - | yes | aether+aria 2026-06-26 | - | - |
| divineos motivation ambition add | command | yes | - | yes | - | - | - |
| divineos motivation ambition done | command | yes | - | yes | - | - | - |
| divineos motivation ambition list | command | yes | - | yes | - | - | - |
| divineos motivation ambitions | command | yes | - | yes | - | - | - |
| divineos motivation desire add | command | yes | - | yes | - | - | - |
| divineos motivation desire done | command | yes | - | yes | - | - | - |
| divineos motivation desire list | command | yes | - | yes | - | - | - |
| divineos motivation desires | command | yes | - | yes | - | - | - |
| divineos motivation dream add | command | yes | - | yes | - | - | - |
| divineos motivation dream done | command | yes | - | yes | - | - | - |
| divineos motivation dream list | command | yes | - | yes | - | - | - |
| divineos motivation dreams | command | yes | - | yes | - | - | - |
| divineos motivation want add | command | yes | - | yes | aether 2026-10-29 | - | - |
| divineos motivation want done | command | yes | - | yes | - | - | - |
| divineos motivation want list | command | yes | - | yes | aether 2026-10-29 | - | - |
| divineos motivation wants | command | yes | - | yes | aria 2026-11-22 | - | - |
| divineos multiplex context clear | command | yes | - | yes | - | - | - |
| divineos multiplex context list | command | yes | - | yes | - | - | - |
| divineos multiplex context set | command | yes | - | yes | - | - | - |
| divineos multiplex context show | command | yes | - | yes | - | - | - |
| divineos multiplex diagnostics | command | yes | - | yes | aether+aria 2026-08-06 | - | - |
| divineos multiplex render | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos must-read arm | command | yes | - | yes | aria 2026-08-07 | - | - |
| divineos must-read list | command | yes | - | yes | aria 2026-08-06 | - | - |
| divineos night-letter add | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-28 | - | - |
| divineos obligations disabled | command | yes | - | yes | aether 2026-11-11 | - | - |
| divineos obligations is-write | command | yes | - | yes | aether 2026-06-07 | - | - |
| divineos opinion add | command | yes | - | yes | aria 2026-08-09 | - | - |
| divineos opinion challenge | command | yes | - | yes | - | - | - |
| divineos opinion history | command | yes | - | yes | - | - | - |
| divineos opinion strengthen | command | yes | - | yes | aria 2026-08-09 | - | - |
| divineos pattern-outcome | command | yes | - | yes | - | - | - |
| divineos pattern-stats | command | yes | - | yes | - | - | - |
| divineos pr-collisions | command | yes | - | yes | aria 2026-08-05 | - | - |
| divineos question-hold away | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos question-hold release | command | yes | - | yes | aether+aria 2026-10-24 | - | - |
| divineos ratings | command | yes | - | yes | - | - | - |
| divineos reach show | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos reach status | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos recommend | command | yes | - | yes | - | - | - |
| divineos reflect-ops recent | command | yes | - | yes | aria 2026-10-18 | - | - |
| divineos reflect-ops show | command | yes | - | yes | aria 2026-10-18 | - | - |
| divineos related | command | yes | - | yes | aether+aria 2026-10-31 | - | - |
| divineos remember | command | yes | - | yes | aria 2026-12-09 | - | - |
| divineos rest menu | command | yes | - | yes | aether+aria 2026-12-27 | - | - |
| divineos rest signal | command | yes | - | yes | aether+aria 2026-12-13 | - | - |
| divineos retire-corrections | command | NOT ON MAIN | - | NO: 2 | aether 2026-11-17 | - | - |
| divineos rt deactivate | command | yes | - | yes | - | - | - |
| divineos rt invoke | command | yes | - | yes | - | - | - |
| divineos rt pull-markers | command | yes | - | yes | - | - | - |
| divineos rt status | command | yes | - | yes | - | - | - |
| divineos rt text | command | yes | - | yes | - | - | - |
| divineos scheduled findings | command | yes | - | yes | - | - | - |
| divineos scheduled history | command | yes | - | yes | aether 2026-09-14 | - | - |
| divineos show | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-15 | - | - |
| divineos skill list | command | yes | - | yes | - | - | - |
| divineos skill record | command | yes | - | yes | - | - | - |
| divineos stats | command | yes | - | yes | aether+aria 2026-12-06 | - | - |
| divineos texture latest | command | yes | - | yes | aether 2026-06-05 | - | - |
| divineos time-estimate close | command | yes | - | yes | - | - | - |
| divineos time-estimate open | command | yes | - | yes | aether 2026-06-30 | - | - |
| divineos time-estimate report | command | yes | - | yes | aether 2026-06-30 | - | - |
| divineos unrelate | command | yes | - | yes | aria 2026-10-31 | - | - |
| divineos user-note | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos voice score | command | yes | - | yes | - | - | - |
| divineos voice trend | command | yes | - | yes | - | - | - |
| divineos void status | command | yes | - | yes | - | - | - |
| divineos walk add | command | yes | - | yes | aether+aria 2026-12-19 | - | - |
| divineos walk amend | command | yes | - | yes | aether+aria 2026-12-26 | - | - |
| divineos walk credit | command | yes | - | yes | aether+aria 2026-12-12 | - | - |
| divineos walk deliver | command | NOT ON MAIN | - | NO: 2 | aether 2026-12-28 | - | - |
| divineos walk evidence | command | yes | - | yes | aether+aria 2026-12-14 | - | - |
| divineos walk list | command | yes | - | yes | aether+aria 2026-12-24 | - | - |
| divineos win add | command | yes | - | yes | aether+aria 2026-12-01 | - | - |
| divineos win balance | command | yes | - | yes | aether 2026-11-29 | - | - |
| divineos win list | command | yes | - | yes | aether 2026-12-01 | - | - |
| divineos wonder | command | yes | - | yes | aether 2026-08-19 | - | - |
| divineos work-item ask-bypass | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-28 | - | - |
| divineos work-item bind | command | NOT ON MAIN | - | NO: 2 | aether+aria 2026-12-28 | - | - |
| divineos work-item close | command | yes | - | yes | aether+aria 2026-12-20 | - | - |
| divineos work-item declare-unbound | command | NOT ON MAIN | - | NO: 2 | aether 2026-12-15 | - | - |
| divineos work-item status | command | yes | - | yes | aether+aria 2026-12-21 | - | - |