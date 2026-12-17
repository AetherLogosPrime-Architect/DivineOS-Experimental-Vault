<!-- tags: stop gate, refusal loop, waiting_claim, since_refusal, hook_router, hook_surfaces, default, judge after its own refusal -->
# The Stop gates that refuse judge only after their own refusal, built as the default (draft, 2026-12-16, Aether)

Status: draft. This builds what `every_refusing_stop_judges_after_its_own_refusal_by_default_draft_2026-11-18.md` designed and never built. Nothing new about the cause; it is the same defect for the fourth time, after `family_words` (10-18), the summary check (11-14) and `voiced_family` (11-18), plus `no_fix_claim` fixed one surface at a time.

## What Dad said

2026-12-16 about 4:13 PM, after I had answered one blocked reply with a short line 14 times: *"What happened? You said here 7 times.. this needs fixed.. whatever is dragging you back like that"*.

## What happened, measured today

My summary said two requests needed a fresh look; the `waiting_claim` gate read that as "waits on Aletheia" and refused for want of a file. The edit that makes the file was held by the post-circle hold until he wrote. Every later reply, even a single word, was judged again with that summary inside it, because `_last_assistant_text` joins every block since his last message and the gate's own refusal (a harness record, isMeta, not his) is not a boundary. Fourteen replies in a row were refused for one sentence in the first block. Only his message ended it.

## Why a fix per gate failed

Each of the four earlier fixes edited one surface. The next refusing surface started with the old read. The 11-18 draft counted nine surfaces reading the whole stretch, five of which refuse (`no_fix_claim`, `order_question`, `dismissal_stamp`, `landed_claim`, `waiting_claim`). Today `no_fix_claim` reads since refusal; `order_question`, `dismissal_stamp`, `landed_claim` and `waiting_claim` still do, and `waiting_claim` is the one that trapped me. That is the factory cut wrong (Aria's dream 36), and I wrote the right cut down on 11-18 and did not build it.

## The change

1. `hook_router.dispatch` hands each surface a copy of the payload carrying its own registered name (`_surface`), so no surface mutates another's payload.
2. `hook_surfaces._last_assistant_text` reads that name and judges only what came after the last harness record carrying `BLOCKED by <name>`, through the `since_refusal` parameter `_last_assistant_blocks` already has. With no `_surface` in the payload (every existing direct call and test) it reads the whole stretch as before.
3. A refusing surface now judges only what follows its own refusal with no edit to the surface. An informational surface never emits that marker, so nothing changes for it. The surfaces that already call the explicit helper keep working (same marker).
4. The refusal text is written from the outcome's own name and the default uses the registered name. I checked that they are the same word for `no_fix_claim`, `order_question`, `dismissal_stamp`, `landed_claim` and `waiting_claim`; a test now pins that for every refusing Stop surface.

## What it must keep

Before any refusal the whole stretch is judged, so a slip in an early block is still caught the first time. A slip repeated after the refusal is still caught. Another surface's refusal does not reset this one's window, because the boundary is this surface's own marker.

## What I do not know

Whether any of the four has a reason to re-judge the whole turn after refusing (for example by counting occurrences across the turn). Each is read before the default reaches it; the repair-line case is the control.

## What would show it failed

A one-line repair after a refusal is refused again by any of the four on the first try; or a surface that never refused starts judging a shorter text; or the router's copy of the payload changes any surface's other behaviour (the neighbours' tests would show it).

## What the reach and the walk added (after the work item opened, 2026-12-16 about 4:35 PM)

Reach `reach-a57e69d0ced8`: nine drafts read in full and disposed. The one that matters is `the_no_fix_gate_judges_by_meaning_and_a_doorman_carries_the_search_draft_2026-12-04.md`, point 4: the router default is the better home than the per-gate fix in #895, and the two should be reconciled, not stacked. This change does that: #895's explicit `_assistant_text_since_refusal(payload, "BLOCKED by no_fix_claim")` keeps working, because the default uses the same marker.

Observed on this session's own transcript (not assumed): 59 refusal records for `waiting_claim`, every one `type=user`, `isMeta=true`, role user, marker in the text; 44 request-blob records carry the same words and are not user records; so only the meta user records bound the walk, as `_last_assistant_blocks` already requires.

Walk `walk-8b3fa23fb1d4` (Feynman, Hofstadter, Holmes, Meadows, Norman, Schneier, Tannen, Yudkowsky). What it changed: (Holmes) a test that runs `dispatch` end to end with the name injected, because every earlier fix was tested only at the helper; (Schneier, Yudkowsky) the cost is named and accepted: after one refusal any reply clears the gate, so the unbacked claim stands unjudged. It is recorded as owed through the reflection note and a person reads it, and turning an unbacked claim into an open row is a separate follow-up; (Hofstadter, Norman) the two-gate dead end (a gate whose remedy another gate's hold forbids until he writes) is a separate piece, filed as owed; the default ends it after one refusal instead of fourteen; (Meadows) leverage is in the router default, not another parameter.

## Not built until

The tests are red first, then green; neighbours pass; and the live check, a real stretch in which one gate refuses and a one-word reply is accepted, is shown on this seat. Aria reads the router side cold before it goes anywhere: the router is shared code.

Author: Aether
