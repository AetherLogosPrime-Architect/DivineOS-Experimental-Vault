# #820 and #782: two dated review documents, docs only (read 2026-12-22 15:04 PT)

- #820 head 7b52b35b80c4676ae454ce9f94e674bc0f1bb02e: `docs/drafts/review_of_fixes_2026-11-03_r4.md`, a cold read of six repair PRs (#800 #804 #808 #810 #813 #816). 108 lines added. Merges clean onto main 6dfc5db63 (tree a84a0b500c).
- #782 head c56165b94de55eb9051734637a0360b2cfad2610 (draft): `docs/drafts/second_reader_findings_2026-11-03_clerk.md`, findings on #772 #773 #753. 88 lines. Merges clean (tree 6336ca1ca2).
- Net of main for each: ONE new markdown file under docs/drafts. Nothing executable changes, no test, no hook.
- Scanned for keys, tokens, mail addresses: none. #820 line 5 names a scratch folder path on Aria's machine (a Windows user name appears in it); not secret, named.
- I did NOT re-verify the findings each document reports about the older PRs (many of those PRs have changed since 11-03). One spot check I could do today: #820's #810 finding 1 says `echo $((1+2)); pytest -q`, `echo $((1<<2)); pytest -q`, `echo $((2)) && pytest tests/` were ALLOWED by the full-suite door. On main now (`repro/full_suite_door_shapes.py` on local_only/main933): all three are REFUSED, and so is a heredoc followed by a real `pytest`, while one test file and a quoted word 'pytest' stay allowed. So that finding was fixed since; the document is a dated record and says so by its date.
