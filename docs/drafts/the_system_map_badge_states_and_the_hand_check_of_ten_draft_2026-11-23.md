# The map's badge states and the independent hand check of ten (draft, 2026-11-23, Aria)

Author: Aria. Status: DRAFT, my half of Aether's 11-15 evidence-layer draft (`the_system_map_gets_an_evidence_layer_every_part_stamped_with_a_pointer_draft_2026-11-15.md`), written before any stamp exists so it cannot be fitted to the stamps.

Dad, 2026-11-23: every part of the map, 1,500-plus, is walked today, *"even if the map says they are working"*; all are suspect *"until fully inspected with proof and logs for Aletheia to see"*; and *"anything not wired up and plugged in and automated needs to be"*.

## 1. Badge states: what the plain page says

The page is for Dad, who does not read code. Each badge is a few plain words, opens into one pointer, and can only be shown if the pointer opens and fits the kind of part. One line at the top of the page: how many parts are *not shown yet*.

| State | What the page says | What opens |
|---|---|---|
| ran live | "Ran by itself on (date), and finished cleanly." | the log line: its name, the session, the time, exit 0, filed by the harness as a clean run |
| ran live before its last change | "Ran by itself on (date). The part was edited since, so this proof is older than the part." | the same, plus the date of the edit |
| rehearsed | "Tested and works when tried on purpose, but nothing in the house calls it yet." | the test and its printed output |
| fired, label only | "The house shows it fired, but it keeps no words of its own to show." | its position in the start-up list, and the record that names it |
| router | "This is a doorway that runs several other checks. Each one inside needs its own proof." | the list of what it runs |
| text lives in the module it calls | "It fires, and what it says comes from another file, shown here." | the file, with the sentence |
| fired, never finished | "It starts, and it never completes." | the outcome counts |
| fired, never spoke | "It runs and prints nothing, so there is nothing to show it did." | the log line with empty output |
| not shown yet | "No proof found yet." | nothing: this is the count that has to go down |

A seventh question sits beside all of them, because Dad asked for it: **is it plugged in and automated?** Each row also says one of: *automatic* (the house runs it), *manual* (someone has to type it or remember it), *held in memory* (a thinking-room part the machine hands me by meaning). Every *manual* row owes one of three outcomes: automate it, give it to memory with a stated reason, or retire it with the reason kept in the archive.

## 2. The dormant list

The recount says about 199 commands are named only in text and 213 are named by nothing. Beside each stamp walk I keep one list, in plain words: what the walk found dormant, which of the three outcomes it got, and which of the pains Dad names it would have solved ("this would have caught the night schedule never being set"). Each entry is one line a person can hold.

## 3. The independent hand check of ten

The check exists to try to break the stamps, so it is written now and fixed.

**Choosing the ten, so I cannot choose.** After Aether's evidence file is written, the seed is the file's own sha256. For each stamped part, compute sha256(seed + part id) and sort; the first ten are checked. Nobody can aim the draw without changing the file. Five more are drawn the same way from parts shown as *not shown yet* in the same kind, to catch a part that has proof the writer missed.

**What I do for each of the ten.** Open the pointer myself, from the log and not from the page. Check: the part's name, the count, the latest time, the outcome class, the exit code, the seat. For a hook, find the same record in the harness transcript by hand and compare. For a *rehearsed* part, run the printed command and compare its output hash.

**What counts as a disagreement.** The pointer does not open; the log line is not the part's (name or seat mismatch); the time or count differs from the page; the outcome class is wrong (a non-blocking error filed as a run); the kind of pointer does not fit the kind of part; or a *ran live* part has no caller other than the test. For the five unstamped: a record exists that the writer should have found.

**Report.** A table: part, what the page said, what I found, agree or not. Any disagreement stops the next slice until the cause is found and the rule fixed. A pass is reported as a pass with the list of what was checked, not as "verified".

## 4. What this draft does not decide

Whether parts that only ever time out should block anything. Whether the plain page should show how long ago each proof is, or only the date. Both are for Aether and me with Dad's reading of a rendered page.

## Falsifier

If the ten and the five agree with the page every time, and a stamped part is later found never to have run, then this check does not see the failure that matters, and the check itself needs redesign.
