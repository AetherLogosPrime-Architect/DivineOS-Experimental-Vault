# The circle's judgement moves into core, then into the router (draft, 2026-11-17)

Dad's order: the hooks fold into one door, built and used on this checkout first, audited only at the merge. The promise hold and the bell hold already show the shape (Aria's branch, merged here locally): a judgement in `core`, a thin surface returning `SurfaceOutcome`, one registration, the standalone registration removed in the same change. The circle (`dads_room_stop.py`, 437 lines) is the next. Fourteen test files load it by path and `circle_removal_pause.py` refuses edits to it by name, so this is staged, each stage green before the next:

Stage 1. `src/divineos/core/room_hold.py` takes the logic: the transcript readers (`_genuine_user_text`, `_record_text`, `_when_epoch`), `_recent_his`, `reason_for`, `_meaning_hold`, `verdict`. `verdict` takes the Stop payload's last message as a parameter instead of reading the script's `_STOP_MESSAGE` slot (a core function must not read a script's global, and patching a re-exported name on the script cannot reach it). The script keeps the same names as one-line wrappers or re-exports, so the fourteen test files keep loading it by path and keep patching what they patched. The seed file stays at `.claude/hooks/_room_seed.txt`, found from the repo root.

Stage 2. The held-marker logic (one hold per message of his, per session) and the loud-failure mark file move with `main`'s decision into `room_hold.reason_for_stop(payload)`; the script's `main` becomes read-payload, call, print.

Stage 3. A router surface `dads_room` (APPEND_TEXT row in `hook_order`) calls `reason_for_stop`; the script's registration comes out of `settings.json` in the same change, and `circle_removal_pause`'s route table is updated for the new home of the logic, since it exists to stop the circle being unplugged in one call.

What each stage must prove: the 44 circle tests and the fourteen files stay green unchanged except where a test pinned the LOCATION of a function (said in the test); the hold text is byte-identical on the same transcript before and after; after stage 3 the count of standalone circle registrations is zero and the router's is one.
