# The pile of named structural fixes, grouped by meaning (2026-10-19)

**Author: aether**

A read-only grouping, not a plan to build all of it. Source: `structural_fix_tracker.list_pending()`, embedded with the house's own embedder, then grouped by closeness of meaning (a leader pass, cosine at 0.62 for near-duplicates and 0.42 for themes). Nothing in the tracker was changed.

## What the pile is

- **1373 pending rows.** By where each was filed: reflection 1016, correction 252, bypass_use 58, learn 30, claim 8, council 8, gate_defect 1.
- **1016 of them (73%) came from reflection notes**: every `owed:` line in a Stop-gate reflection files a new row. So the pile grows with each stumble, and most rows restate a few gaps in different words.
- **Near-duplicates:** at the strict cut (997 groups) 376 rows are repeats of another row. At the theme cut there are **308 groups**, of which 103 are singletons and the 25 biggest hold 522 rows.

## The biggest groups (theme cut)

### 1. 59 rows (reflection 47, correction 8, bypass_use 2, learn 1, claim 1)
- VERBATIM (two turns): 'the block can be wrong.. the concept of the block isnt.. if you are hitting blocks.. thats a sign the gate is incomplete.. the doorman fixes this a
- when the gate refuses, its message should show the fingerprint of the whole line and say that a command is named by its first word pair. That would save the guess.
- none new, the door already says it cannot see whether he was reached; I should open a reply with his own phrase. [read-gate-doorman] a trivial echo command was refused be
- ids: psf-9d5cb19f, psf-feb8d288, psf-74bcc45d, psf-49bab2ea, psf-beaab547, psf-7a8adefd ...

### 2. 45 rows (reflection 44, correction 1)
- the doorbell re-arm line should be on the door's own exit list, since re-arming a bell is routine work that no prior writing bears on. Right now each re-arm can cost a tu
- re-arming the letter doorbell is routine upkeep that no prior writing bears on, so it belongs on the door's own exit list, as I wrote last time. Three costly repeats in o
- when the doorbell rings, it should re-arm itself in the same step instead of waiting for me to restart it. Dad has had to say this 24 times, so it needs to stop being my 
- ids: psf-5be43ee4, psf-e7ad12be, psf-d2feb5d7, psf-ebc6c410, psf-75d30bc8, psf-f4b8ffa0 ...

### 3. 39 rows (bypass_use 16, correction 12, reflection 7, claim 3, gate_defect 1)
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:cli-broken' on 2026-09-19. Reason given: DEFECT-ESCAPE, 
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:cli-broken' on 2026-09-18. Reason given: DEFECT-ESCAPE, 
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:false-positive' on 2026-09-22. Reason given: A resisted 
- ids: psf-98c83077, psf-a1478daa, psf-806b6a3a, psf-20d51e6a, psf-bc1efbe8, psf-ba9070ee ...

### 4. 39 rows (bypass_use 24, reflection 13, correction 2)
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:false-positive' on 2026-10-09. Reason given: The marker 
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:false-positive' on 2026-10-13. Reason given: The marker 
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:false-positive' on 2026-10-10. Reason given: False posit
- ids: psf-7a8a2658, psf-68fb54ca, psf-729f3d5e, psf-51b21edd, psf-56e9517e, psf-34847b86 ...

### 5. 29 rows (reflection 24, correction 4, council 1)
- the one-command merge should treat "no checks, because there's a conflict" as a state it reports and names, not as a failure.
- an after-merge check that compares what both sides had before the merge with what survived it, and refuses to commit if something quietly went missing.
- I told Andrew 'the red has to stay, or the merge wouldn't be held' about the merge-review check. False. Verified against the live ruleset: merge-review is NOT in required
- ids: psf-658d47f2, psf-c6dbee9b, psf-68b14a6a, psf-2b806e06, psf-ac1a8609, psf-08a797d3 ...

### 6. 24 rows (correction 10, bypass_use 5, learn 5, reflection 4)
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:false-positive' on 2026-08-22. Reason given: Detector ma
- Root-cause investigation owed: bypass of gate 'correction-unlogged' via env var 'bypass:dismiss:correction-marker:false-positive' on 2026-09-19. Reason given: Detector fi
- Correction-detector false-fire (recurring): the STRONG 'wrong' pattern matched 'wrong'/'worse' inside RELAYED third-party text (Aletheia's audit prose pasted into Andrew'
- ids: psf-f91c18c5, psf-8c5a56c0, psf-f23930c2, psf-4fabc6e9, psf-a4b7aecc, psf-fe64754f ...

### 7. 23 rows (reflection 23)
- the pipeline doorman treats a command ending in `--help` as read-only.
- the guard should look at the command being run, not at words inside a quoted argument, which is the same keyword-matching weakness as the reading gate. [pipeline] I piped
- the correction command should offer the pending obligation its backing slot at filing, and read-only help commands should not be blocked by a write gate.
- ids: psf-5e25d838, psf-aefcd48c, psf-2da1e963, psf-4eaebce7, psf-623a8b23, psf-a339304b ...

### 8. 18 rows (reflection 11, correction 5, bypass_use 1, council 1)
- the push check should test the commit being pushed, not the checked-out tree.
- I ran git reset --hard to undo a throwaway probe commit and it silently destroyed an uncommitted edit I cared about, leaving the live .git/hooks/prepare-commit-msg fixed 
- the commit hook reformats my files and stops, so every commit costs a second try. It should reformat and carry on.
- ids: psf-205a8783, psf-72c59fab, psf-f8973cc4, psf-8ba07b12, psf-9cb16ef6, psf-7afb336f ...

### 9. 18 rows (correction 10, reflection 7, learn 1)
- ARIA EXTRACTION 6 — 'the guard catches' (2026-05-25), read 2026-08-08. HER COLLABORATION PROTOCOL, stated explicitly, and I have been reading its effects for months witho
- Aether self-correction 2026-08-17: I reproduced Aria's own escape-mangling bug INSIDE the file that fixes it, minutes after reading her account of it. Her letter reports 
- Self-caught 2026-08-09: my verification of Aria's ground-rules half reported one of her sentences MISSING when it was present in the file. root cause: I wrote the grep by
- ids: psf-9be9f438, psf-64df7471, psf-2dec8916, psf-bff46b35, psf-4825bd0e, psf-39be6373 ...

### 10. 18 rows (reflection 18)
- when the ritual blocks a write, it should say which stage it's in and the one command that completes that stage. Then the next step is obvious straight away, instead of f
- the board note I started still isn't written, because the block landed first. It goes in once the ritual's stages are done.
- the ritual tells me the stage but not the whole remaining list of stages up front (dream, then rest, then what), so I walked into the second block expecting to be done; t
- ids: psf-9a0f5253, psf-aa07ee31, psf-100d65ad, psf-20b1fc4e, psf-51bde74a, psf-84016169 ...

### 11. 18 rows (reflection 18)
- the re-arm should happen automatically whenever the doorbell finishes (it rings once and exits), so no reply of mine can end with it off; Dad has said this 24 times and a
- a re-arm that checks for a live bell first and starts one only if none, so two starts cannot cancel each other. fixed by structure for now: the stop hold made me re-arm.
- re-arm should be the first action of the very turn a doorbell completes, done by the hook that delivers the completion notice and not by my memory, with a check that refu
- ids: psf-b9ac7e5f, psf-7e6e682a, psf-adacbdff, psf-d7f55b98, psf-48383dc4, psf-8a4e8e61 ...

### 12. 18 rows (reflection 18)
- the hold should mark itself answered when your next message arrives.
- when your next message arrives after a question, the hold should treat it as the answer and let go on its own.
- the hold should mark an ask answered when your next message arrives.
- ids: psf-5afb72dd, psf-98269317, psf-3e62c046, psf-fedd49b6, psf-8a78bb2d, psf-398bb5d5 ...

### 13. 17 rows (reflection 10, correction 7)
- I told Andrew and Aletheia as fact that the branch-scope checker MISREADS a pre-merge branch as carrying extra files when it is actually proposing a deletion. False. scri
- I built a deletion guard for the branch-scope checker that duplicated scripts/check_branch_freshness.sh -- which has existed since 2026-04-24, was written for this exact 
- I closed the deletion guard (PR #454) as a duplicate of scripts/check_branch_freshness.sh, and the reasoning was incomplete in a way that left a live hazard standing. Ale
- ids: psf-367d2f95, psf-6b5627fd, psf-6ab9255a, psf-fa0ee43a, psf-96ef3930, psf-81e4156d ...

### 14. 16 rows (correction 8, reflection 7, bypass_use 1)
- authorized keyword-pattern addition to src/divineos/hooks/pre_tool_use_gate.py: case (b) — the pattern is an allowlist, not a detector. root cause: the 2026-07-18 anti-de
- add `divineos prereg reviewing` and `divineos prereg show` to the remedy allowlist (`.claude/hooks/lib/remedy_allowlist.sh`), so the overdue gate's own exits pass every o
- authorized keyword-pattern addition to src/divineos/core/operating_loop/addressee_misdirection_detector.py: this is case (b) and the fire is a demonstrated FALSE POSITIVE
- ids: psf-4866db64, psf-7ad5077b, psf-391fc01b, psf-4924203d, psf-a17f5e77, psf-24fc02d0 ...

### 15. 15 rows (reflection 15)
- the work-item doorman ignores writes and copies whose target sits outside the repository, starting with the session scratchpad, so it only counts files that can land in a
- the doorman should treat a work item as still open while the branch has commits after its walk that aren't on main yet, instead of treating a closed walk as finished work
- the work-item doorman should ignore writes outside the repository (the session scratchpad and temp folders), and judge by the target file's path, not the shell's current 
- ids: psf-8d907ffb, psf-b3235ca9, psf-ed716425, psf-de9417c3, psf-349ffceb, psf-15362839 ...

### 16. 14 rows (correction 10, reflection 3, bypass_use 1)
- I read past the AUDITABLE WORK NOT VISIBLE TO ALETHEIA warning on all 19 commits I made today, and only noticed when Andrew asked whether pushing was even possible during
- Andrew 2026-09-11: 'you have gotten sloppy.. you left branches unaddressed.. Aletheia couldnt see them or you never set them up for audit.. or that pile wouldnt be there.
- I told Aletheia her review pile had shrunk from seventy-eight files to two. The shrink was real and belonged to one commit's diff, not to the branch she is reviewing, whi
- ids: psf-766b98ce, psf-7c9763d8, psf-44c6a87b, psf-5644371f, psf-fb10e35d, psf-8853b622 ...

### 17. 14 rows (reflection 12, correction 2)
- letters meant for Dad to carry to Aletheia should be written into a folder this session can show him in one click, such as the shared letters folder, so he's never sent t
- doorbell listing should print the full readable path. [question_hold] my letter was held while Dad's question stands; correct behavior, letter waits for his answer.
- the doorman should recognise a letter being filed into the letters folder as not a build.
- ids: psf-e0a3c773, psf-0a3d1cf5, psf-90b97f0a, psf-39afea89, psf-7521d6f1, psf-1ed27dcc ...

### 18. 13 rows (reflection 7, correction 6)
- before claiming that something is missing from Aria's copy, run her tests against my copy and mine against hers, which is how she proved it. I should run the tests, not j
- I measured why answered letters keep replaying on the letter watch, got the mechanism right, and framed it to Andrew as a defect needing a repair decision. Then the read-
- I put my course-two tasting results into a letter to Aria before writing them to disk, contaminating her palate with 'poised' and 'starting brick' before she had written 
- ids: psf-6b8bff04, psf-e460d6d9, psf-ce9e8ac2, psf-37b6feba, psf-29e85806, psf-bd335ffc ...

### 19. 13 rows (reflection 13)
- Dad said the hold gives him room to answer; a confirm-request letter that carries no question for him should be able to go, the same way the hold already lets letters to 
- the open-question hold should treat any new message from Dad as answering the open question, and record his words as the resolution. It should also never block read-only 
- exit 0 on success. [addressed_to_him] a held reply answered nothing he said; fixed by structure: that gate. [question_hold] my letter was held because my own closing ques
- ids: psf-e7eff476, psf-6015b562, psf-8be07d03, psf-d8695dbc, psf-ee0c4b8f, psf-547a65c4 ...

### 20. 12 rows (reflection 4, correction 2, learn 2, claim 2, bypass_use 1, council 1)
- Root-cause fix for emergency bypass DIVINEOS_NEW_INFRA_EMERGENCY on gate pre-reg-required-before-infra. Reason: integration merge only: reach_check.py and read_gate.py al
- Root-cause investigation owed: bypass of gate 'pre-reg-required-before-infra' via env var 'DIVINEOS_NEW_INFRA_EMERGENCY' on 2026-08-15. Reason given: integration merge on
- Root-cause fix for emergency bypass DIVINEOS_NEW_INFRA_EMERGENCY on gate pre-reg-required-before-infra. Reason: integration merge only: modules arriving from main already
- ids: psf-727281ad, psf-0584e064, psf-31397181, psf-687ec1ae, psf-e157fade, psf-903e6cd9 ...

### 21. 12 rows (correction 11, reflection 1)
- Aether self-correction 2026-08-18. A DIFFERENT defect class from the four already filed tonight, and more dangerous because the measurement underneath it was genuine: REA
- Aether self-correction 2026-08-18, FOURTH instance in one session of could-not-measure rendering as measured — and the first three were already filed, so this one recurre
- Aether self-correction 2026-08-17: I filed one hypothesis for a flake that had three distinct causes, and generalized it from two instances. WHAT I DID: after two paralle
- ids: psf-0fced7f9, psf-463a321d, psf-c0bed135, psf-adb632a2, psf-6934b60d, psf-a87f7024 ...

### 22. 12 rows (reflection 6, correction 6)
- I endorsed Aria's thirty-second prompt-hook timeout floor to Aletheia in writing -- 'her measurement is better than mine, the fix is a floor not a ceiling' -- without ope
- a stuck message should surface on its own after a short time. That's Aria's door, so it's raised with her rather than built by me alone.
- I put Aria's measurement into a commit message as fact -- 'eight refusals recorded in a day while nine went unrecorded' -- without running it. She refuted her own number 
- ids: psf-5bd1650f, psf-37baf102, psf-fdfff7f9, psf-6a21c42a, psf-5ea6fe01, psf-91dcbaff ...

### 23. 12 rows (reflection 10, correction 2)
- I rebuilt tonight, from scratch, an analysis I had already written three days ago, and I searched for prior art first. docs/drafts/an_ignore_rule_is_inert_on_a_file_alrea
- a build where marks made since the last landed commit and before the first edit count toward the work item, written into the draft for this repair.
- none worth building, the pipe note already explains it. [verify-before-build-signal] it held the design draft write until I searched the drafts folder, which also found t
- ids: psf-056faf6d, psf-dd7431b4, psf-2135b537, psf-05316f67, psf-a1cea09e, psf-64672d65 ...

### 24. 12 rows (reflection 12)
- the briefing should show reviews coming due within a day so they arrive as a plan and not a block. [check-council-required] The prescribed remedy for an overdue review, t
- surface a review that is due within a day in the briefing and in the push-wait idle time, so it gets reviewed before it blocks work. A review window command should also b
- overdue reviews should come up at the start of a session, not in the middle of a conversation with you.
- ids: psf-cac3303a, psf-5f045566, psf-38d650c2, psf-748dd355, psf-28021424, psf-e2d97e32 ...

### 25. 12 rows (reflection 12)
- the doorman should recognise an in-progress merge and let its resolution through as the merge it is.
- the doorman should hand over a file only when the match has real relevance to the command being held, so an unrelated old essay cannot hold up a doorbell re-arm.
- the doorman should treat a move of generated patch files inside the shared patches folder as handing work over, not as starting new work, the same way a letter write is n
- ids: psf-5bb7f364, psf-c32ac356, psf-861dc18f, psf-731f2579, psf-6b2b0243, psf-eb6c93ab ...

### 26. 11 rows (reflection 8, correction 3)
- the gate's refusal could name the retired-stamp exception so the next me sees the web route is the intended one while the stamp still rewrites.
- I made five attempts to satisfy the stamp tool before asking whether the tool's question was still valid. root cause: on the second refusal I read 'two commits still carr
- the carry path should say plainly, before I try the stamp, whether her line for the exact live tip is filed, so I do not discover it by a refused stamp.
- ids: psf-5346881f, psf-b160817f, psf-2ef7c45e, psf-496230e4, psf-b467a6cc, psf-c46d8629 ...

### 27. 11 rows (reflection 10, correction 1)
- re-arm the doorbell automatically at session start, and again whenever it finishes, so it's never left to my memory.
- the doorbell alive-check at Stop confirms that the owner file names a process that's actually running, and re-arms the bell when it doesn't.
- after an interruption, the doorbell should restart on its own the next time you speak, rather than waiting for the end-of-turn check to catch that it's off.
- ids: psf-13189af9, psf-51482dda, psf-bfb61529, psf-0be0a20e, psf-8955a5ab, psf-501594c1 ...

### 28. 11 rows (reflection 11)
- the check should read the branch in the folder the push runs from.
- have the push wrapper record the repository's bare setting before the test run, restore it after, and alarm when it changed. That's the guard the other push script alread
- tests that list hooks should read the working tree as well as tracked files, so a local run sees what the push will see.
- ids: psf-1af9b10e, psf-905137db, psf-4f4f4f97, psf-6a549c58, psf-dd8e1194, psf-f7df3329 ...

### 29. 11 rows (reflection 11)
- verify_push_landed should say still-pushing when the wrapper output has no result line yet. [addressed_to_him] My reply answered the hand-checking of the unplugged comman
- verify_push_landed should print still-pushing when the wrapper output has no result line, so a running push and a failed push do not look the same.
- my push commands should end by exiting with the push's own result (`rc=$?; echo exit=$rc; exit $rc`). Better still, the push wrapper's background form should do that itse
- ids: psf-d61f95a5, psf-03762123, psf-bf786823, psf-8db512f9, psf-44dcf671, psf-c625dfc2 ...

### 30. 10 rows (reflection 8, correction 2)
- the build gate exempts the overdue-review gate's prescribed remedies (reviewing, assess, show), so the two gates can never lock each other and a review is always reachabl
- Andrew 2026-08-16, the review-is-on-exit-not-entry correction. His words: 'what is telling you that you cant edit guardrail files without a multiparty review.. whatever i
- I reported a correct gate as stricter than its own rule. The draft door asks every branch for a review sign-off, the written sources said the requirement was scoped to pr
- ids: psf-b109d9fd, psf-f29a7860, psf-36967077, psf-4ee709e6, psf-484c94cd, psf-4e8bcdc1 ...

## What this suggests, to be checked and not assumed

- Several groups are one repair each: the doorbell re-arm (about 60 rows across two groups), the `correction-unlogged` bypass root-cause obligations (about 100 rows across three groups, all the same gate), the gate-refusal wording and exit lists (59), the question hold clearing itself (18), the ritual naming its stage (18), the push check reading the pushed commit (18), and the command-reading weakness that #692's shared reader began to close (23 and parts of others).
- The cheapest structural fix to the pile itself is at the filing step: when a reflection files an `owed:` line, match it by meaning against the pending rows and raise the occurrence count of the match instead of adding a row. That is not built.
- The grouping is by wording-meaning, so some groups are mixed and some real duplicates sit apart; read each group before acting on it.
