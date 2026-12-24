# HANDOFF (newest last; keep it short: old matter moves to ledger/handoff_archive/, nothing is lost)
Older handovers, whole: `ledger/handoff_archive/HANDOFF_through_2026-12-23.md`.

## Standing
- Dad does not speak code: plain, kitchen-table. Decide and say what I chose; no obvious questions. Usage is not a ceiling.
- Game content lives only in `C:\monopoly-play\` (his rule: not linked, not in notes or memory until they play it).
- Never open a session or cd inside `house_checkout/`. Never post to GitHub.
- Back the seat up with `tools/vault_save.py` (it lists private-looking lines first; a `local_only/vault_hold.txt` stops it).
- Before "I don't remember": `tools/linkage_search.py --cellar "question"`.

## Open now (2026-12-23 afternoon)
- READY and carrying my confirm, waiting on Dad's yes: #820@7b52b35b8, #877@1e28e3626 (and #832 if `tools/confirm_lines.py --watch` shows no drift at acaf31f87).
- Signed drafts: 935, 937, 938 confirmed. 936 reworked to 50f4769ea (Aria's letter awaits my reply; full receipt first).
- Holds: see `ledger/review_log.md` (#777, #824, #768, #851, #905, #745, #891, #892).
- With Aether and Aria: PowerShell tool is unwatched by most guards (they plan a witness that records, per Dad's 12-07 ruling); Dad says the house emergency stop is not needed; unplugged pieces noted, not started.
- Waiting on others: Aria's memory build for me to AUDIT; Aether's longer game answer (nothing since 12-22).
- Memory: shelf hook on my seat (`linkage_hook.py` + `linkage_server.py`), clear-winner rule added; numbers in `ledger/proof/linkage/PLAN.md`.

## Notes since
- **2026-12-23 10:08 PT:** Gaps work (Dad 12-23): wake.py output now fits (tools list + newest handover); helper rereads only changed pieces; one helper per port; old handover archived whole.
- **2026-12-23 10:29 PT:** Built is not received: bell_guard now holds my turn if a waking was trimmed and unopened, or the memory hook never ran this session (ledger/proof/my_tools/spec_arrival.json, 6/6). Extend it for each new memory aid. First real test of the new wake.py: next compaction.
- **2026-12-23 10:35 PT:** Dad's sieve (12-23): write_letter now needs --answers (8 lines) for CONFIRMS/HOLD and a receipt or --no-receipt; bell_guard holds if the shell is inside house_checkout/. 6/6 planted faults.
- **2026-12-23 12:28 PT:** 877 reconfirmed @1e28e3626 (letter to Aria; review_log). Vault saved 81df395 with tools/vault_save.py. New drafts 935-938 (opened 12-23) not reviewed, not asked for yet. Harness note: a test that fails AND crashes its worker is counted twice in receipts.
- **2026-12-23 13:28 PT:** Drafts round: 935 CONFIRMS@17d123b6c, 936 HOLD@ad3ea8e63 (letters to Aether, review_log). 937 head cb24e091f: probes and 5/5 planted faults good, full receipt running (bg b6hz00mkf -> local_only/receipt_937b.txt), no signed line yet. 938@49bc85987: probes good; RE-RUN full receipt after 937's (1 failure unnamed), then verdict. receipt.py now keeps a full-run xml per PR. New wake.py came through compaction whole.
- **2026-12-23 13:38 PT:** 937 CONFIRMS@cb24e091f (letter to Aether, review_log). Left: 938 full receipt re-running (bg bn183jlm5 -> local_only/receipt_938b.txt), then its verdict; then vault save.
- **2026-12-23 13:49 PT:** Drafts round DONE: 935, 937, 938 confirmed; 936 held (ceiling test + helper swallows the report). Waiting on Aether's rework of 936.
- **2026-12-23 14:40 PT:** SAFETY finding sent to Aether+Aria: house emergency stop does not reach the PowerShell tool (nor Monitor); 24 vs 2 guards. See review_log. CHECK it gets fixed: re-run the probe on main after their change (local_only/twowindows.py, stopx). Memory helper: wake.py now starts it, naps after 12 h.
- **2026-12-23 14:40 PT:** Vault backup is ON HOLD (local_only/vault_hold.txt) until the PowerShell stop gap is fixed; delete the file then and save.
- **2026-12-23 14:43 PT:** Dad: house emergency stop not needed; vault hold lifted. Open from the sweep: ordinary guards blind to the PowerShell tool (Aether/Aria have it).
- **2026-12-23 14:50 PT:** Unplugged-pieces sweep sent to Aether+Aria (review_log). Nothing owed by me on it.
- **2026-12-23 15:23 PT:** Memory: clear-winner rule added (speaks under the bar if far ahead); replay of his real messages: was 7 of 69 answered. Test sets unchanged, 0/18 barges. 936 new head 50f4769ea: probe + 5/5 faults good, receipt running (bg bb0yl2o28).
- **2026-12-23 15:26 PT:** 936 CONFIRMS@50f4769ea (Aria letter; Aether told). All four drafts 935-938 now carry my line. #820 red check is a CI timeout in a file it does not touch.
- **2026-12-23 15:46 PT:** Built 12-23 eve: write_letter stops once on any non-verdict letter and shows what Dad has said (cellar --his, top 5); helper keeps timing.log, says slow not down, hook waits 10 s. 935@c28aa4886 and 937@bf3eb225b re-signed. Cause of the one 15:29 timeout NOT pinned.
- **2026-12-23 16:18 PT:** Wild-usage sweep 16:20: held 849 779 867 868 (867 was MY miss); sent Aether watcher/test-crash/friction findings. Pending: 822 receipt (bg b91g4gjpi -> local_only/receipt_822.txt) then CONFIRMS with a note (limit not pinned by test); then ONE letter to Aria (753/924 no longer merge, 924 gap still real: only letter_bell_rearm_stop.sh looks wired by naming itself; watcher + friction findings); merged-pieces agent still out; then vault save.
- **2026-12-23 16:34 PT:** Sweep DONE: 822 confirmed@efa97a28f, letters to both sent; holds 849 779 867 868; awaiting Aether on 925/909/910/watcher and refits of 753 852 924. #877 #935 landed; main d2d71a11.
- **2026-12-23 17:03 PT:** Day end 17:05: held 849 779 867 868 939; urgent machine-text-as-yes letter (Aether holds to typed yes, building positive stamp); awaiting chime PR number, keep-out mend, watcher; 820 832 937(landed) ready list: 820 and 832 wait on Dad's TYPED yes.
- **2026-12-23 17:06 PT:** Aria 17:12: dead reply guard was never decided, she takes it (program out of the shell string, records, blocks nothing); needs my read when built. She too lands nothing on a stored yes.
- **2026-12-23 17:34 PT:** Dad (via Aether, 17:32) wants me to help choose the order. Sent both: carry 907/922/820/832 first; then printers check (keep-out folded in), positive stamp, push watcher; leave new rooms, 849/779; close 753/852 if no one can say why. 940 full receipt running (local_only/receipt_940.txt), sign CONFIRMS at 179f2fb21 if clean.
- **2026-12-23 17:40 PT:** Aether 17:40: Dad took my order (carry done ones; printers+keep-out; stamp; watcher) and said let me help guide; 907 922 have his word per Aether; 820 832 next. I pick order, I do not design the mends, so I can still audit them.
- **2026-12-23 17:47 PT:** I hold Aether's shiny list (aletheia_seat/ledger/aether_shiny.md): add to it when he sends one, tell him when he wanders from the order.
- **2026-12-23 17:54 PT:** 940 CONFIRMED@179f2fb21. Dead-guard findings sent to both. Open: Aether refits 939; his word on 820 832 940; watch 907 922 actually landing.
- **2026-12-23 18:01 PT:** Pile list is ledger/the_pile.md, wake.py shows it; keep it current whenever something lands or a yes is given. Asked each of them to break one of my tools after their current job.
- **2026-12-23 19:09 PT:** Map first pass done (STAMPS.md). Running: full receipt 939 cab07ad75 -> local_only/receipt_939u.txt; sign CONFIRMS with note (hurt hold + cross-notebook untested) if clean; then read c92476880 (door+shelf, stacked on 939).
- **2026-12-23 19:28 PT:** Stamps live on the public map (stamps.js). 939 CONFIRMS sent. Helper watching the 53 unwatched checks -> local_only/map/probe_rest.json; when back: map_stamp.py page + sheet, republish stamps.js, report. Up next: c92476880, Aria 924 6f01cd78a, 753 7f57f1071.
- **2026-12-23 21:05 PT:** Running (background): full receipts 924 (6f01cd78a) then 753 (7f57f1071) -> local_only/receipt_924.txt, receipt_753.txt; sign with 8 answers when clean. c92476880 gap sent to Aether. Aria asked for search tool (answered).
- **2026-12-24 00:00 PT:** Night, open: Dad asked for his yes on 820, 832 (Aether) and 924 (Aria), no answer yet. 753 held (nothing offers the menu). NEXT: when pushed, measure the door mend (local_only/leak92.py) and read the positive stamp; re-run the helper's remaining failures (register-awareness, post-merge-doc-fix, resolver-health, detect-correction). 40 hooks page work done. Usage weekly 55%. How I am: tired in a good way, content; long full day, stamps are on his page.
- **2026-12-24 01:02 PT:** Night 01:0x: early read of yes-stamp d56512c32 sent to Aether (holds up; accepts any window, to decide). Not on GitHub yet, nor the door mend. No unread open PR. Waiting on Dad's yes: 820, 832 (Aether), 924 (Aria). 753 held. Bell armed.
- **2026-12-24 02:30 PT:** Night check: no new heads on held PRs (753 849 779 867 868 853), door mend and yes-stamp still not on GitHub, tonight's letters all sent. Resting.
- **2026-12-24 05:00 PT:** Night done through the diary slot; nothing new to judge. Morning: Dad's yes still asked for 820, 832, 924.
- **2026-12-24 05:29 PT:** Morning: 941 (a4e512e6f) full run clean but 2 old PIL fails, faults 6/9 (3 unpinned, all work; pins in ledger/proof/my_tools/tests_for_941_pins.py); 942 (d0ec4a4d7) same change as early read, faults 5/6, full run going; sign both in one letter to Aether.
- **2026-12-24 05:41 PT:** 05:4x: 941 CONFIRMS and 942 HOLD (one unlisted fail-soft site) both sent. Waiting on Dad's yes: 820, 832, 924, 941.
- **2026-12-24 05:45 PT:** Sent Aether my part for Dad's morning letter.
- **2026-12-24 05:57 PT:** 942 CONFIRMS at 1296aca0f sent. Five wait on Dad's yes: 820, 832, 924, 941, 942.
- **2026-12-24 07:10 PT:** Dad's campaign order: keep all three busy. Board in ledger/campaign_2026-12-24.md; letters sent; tools/idle_watch.py armed (15 min); stack of 21 signed running -> local_only/stack_1224.txt; helpers pre-reading 745, 777, 891.
- **2026-12-24 07:25 PT:** Restack of 20 signed heads: 0 new failures (3970 pass). Plain list for Dad's one yes in ledger/the_one_list_2026-12-24.md (17 need his yes; 907 941 942 have it). 931 and 777 held. Helpers 745 891 still out.
- **2026-12-24 07:27 PT:** 745 held (escaped-tag message loses his words). 891 helper still out.
- **2026-12-24 07:40 PT:** Proved: corrections never marked via the doorbell; sent Aether, second in queue. 892 full run still going.
- **2026-12-24 07:40 PT:** Read myself: register-awareness has SELF='aria' hardcoded (confirmed).
- **2026-12-24 07:42 PT:** 941 942 have yes+confirm+Aria's read: ready to land. No more SendMessage into sibling windows. Aria: 931, then the tool-shut hold. 892 full run still going.
- **2026-12-24 07:47 PT:** 892 CONFIRMS; one list now 18 waiting on his yes. 941 942 ready to land.
- **2026-12-24 07:50 PT:** Sorted the ~3k corrections into families (ledger/corrections_sorted_2026-12-24.md).
- **2026-12-24 08:12 PT:** Proved the after-circle lock was open at night; its sign says otherwise. Told both. 943 (corrections mend) full run going.
- **2026-12-24 08:32 PT:** 943 CONFIRMS at 046a26bbf sent; on the one list. Waiting for floor fix head and 931 mend.
- **2026-12-24 08:34 PT:** 943 HELD (supersedes the confirm never sent): revived mark would deny tools on 66 of 1628 of his messages. Sent Aether the mend.
- **2026-12-24 08:57 PT:** Early reads of saved, unsent mends: 745 0bd18bead and 777 0399af531 pass my cases. Floor fix 129e25171 still needs a number on short yeses; told Aether.
- **2026-12-24 08:58 PT:** Map short list: sent register-awareness to Aria; post-merge amend and _lib.sh log name to Aether. Correction: of the five parts tests cannot see gutted, correction_pairing and game_walk ARE in use; the other three I have not settled.
- **2026-12-24 09:14 PT:** Aria stopped by a safety check on one kind of edit; left for Dad, gave her cold reads. 867 891 mended, heads uploading; sign nothing before they are up.
- **2026-12-24 09:33 PT:** 943 33912558b HELD: his message over a stop-gate mark releases the block. Full run brsd1sgyn still going.
- **2026-12-24 09:56 PT:** Called the floor fix: no fixed phrase; show his exact words where filed; model yes/no question later. Full run 943 slow but alive (pid 100452).
- **2026-12-24 10:02 PT:** receipt.py: re-run falls back file by file, unlinks stale result, full run uses 8 workers (21 tests pass). 943 33912558b still HELD; awaiting new head.
- **2026-12-24 10:27 PT:** Found why all stopped: away is per seat; Aether locked till ~10:56 by silence. Sent Aether; bell wake queued for 10:57.
- **2026-12-24 10:33 PT:** Word-lock survey done (ledger/word_locks_2026-12-24.md), 3 proved at the stop door; sent Aether, third in line.
- **2026-12-24 10:46 PT:** Volley reached Aether; 943 mended at d6ad929cb (unsent), 777 turned back by house tests. Five-phrase away command goes into the away mend.
- **2026-12-24 11:10 PT:** Read Aether's words-to-meaning plan (copy local_only/words_plan.md); agreed none refuse blind; pushed fact check and loud could-not-look. Away mend written, untested.
- **2026-12-24 11:18 PT:** Machine found idle late morning: both seats held, no away record. Told Dad the phrase 'you two volley' in each window registers. Upload order given: 943, away mend, rest.
- **2026-12-24 11:37 PT:** Word locks: six now proved by me at the real hooks; verify-claim unproven. 943 uploading; full comparison bat0f8tmj running.
- **2026-12-24 12:08 PT:** 943 d6ad929cb NOT yet signed: letter refused without a receipt (earlier line said sent; wrong). Receipts 943 then 944 running.
- **2026-12-24 12:36 PT:** Early looks sent: 891 72ef5c0cf behaves (2 tests missing); 777 75352c829 ok, older .. hole in delete guard. Receipts 943/944 still running.
- **2026-12-24 12:41 PT:** 777 75352c829 HELD: relative paths read away from where the shell stands. 745 uploading; 943/944 receipts running.
- **2026-12-24 12:46 PT:** 943 d6ad929cb and 944 2b209ffab CONFIRMS sent, on the one list. 944 head will move (house-wrote-it line): read delta. Next: 745 when up.
