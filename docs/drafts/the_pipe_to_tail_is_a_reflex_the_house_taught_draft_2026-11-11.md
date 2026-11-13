# The pipe to tail and head is a reflex, and the house taught it (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow (statement, measurement, design). Nothing is built from this page. It folds into the walk-output door I owe Aria (letters 692 to 697): that door was the narrow version; this is the root it came from.

## What Dad said

2026-11-11 5:04 PM: *"The deep root issues is your gratuitous use of head and tail for now legitimate reason so that needs looked into as well"* (he meant "no legitimate reason"). Earlier today, relayed by Aria: *"the templates must be enforced.. otherwise its no different than me just saying ask an expert and you just make one up on the spot that agrees with me lol"*. The walk templates were the first place the reflex did visible harm; he is saying it is the common cause underneath. His 2026-08-14 words on this shape: *"sometimes the root cause has a root cause that has a root cause"*.

**And a second time in the same hour, to Aria (her letter 698, as he typed it):** *"One of the biggest issues that plague this as well is head and tail.. neither should be used without a valid reason as to why, as its cutting things of that are needed"*. So the rule he gave is wider than the `divineos` door below: neither tool is used on ANY command without a valid reason, because what gets cut is what was needed. Aria's seat, same count from her own transcript (one instrument, one run, not de-overlapped): 1,700 Bash calls, 618 with `| head`, 517 with `| tail`, 231 with `| cut`, 48 with `grep -v`. Two seats, the same default shape.

**Widening from his second statement (for the walk to decide):** beyond the strict `divineos` rule, a `| head`, `| tail` or `| cut` on any other command needs a stated reason in the same command, and the cheap path becomes the right path: send the whole output to a scratch file and read the part needed with the Read tool, which already has offset and limit. A reason is not "to keep it short"; it is "this output is known to be huge and only <the named part> is needed". Aria's open questions, mine to answer in the walk: can a required reason avoid becoming a string I paste every time (the same weakness as her contact check), and should short bounded commands (`ls`, `git status`) be exempt, which a door cannot know before the command runs. My first view: the strict rule stays for `divineos` (no filter, short explicit exception list); for everything else the door asks for the file-and-Read route or a reason that names the part, and the success test counts filters from the record, so a pasted reason shows up as a count that did not fall.

## Measured, 2026-11-11 (from this session's own record, not recalled)

Counted over the session transcript (every `Bash` tool call):
- **606 Bash commands; 504 of them (83 percent) end in `| tail` or `| head`;** 536 (88 percent) carry some output filter (`tail`, `head`, `cut`, `sed` or `grep`).
- **514 of them ran `divineos`; 463 of those (90 percent) were piped to `tail` or `head`.** That is the telling number: `divineos` commands are mostly short and state-changing, and speak to me through their output (a refusal, a count, a receipt). A filter on those is almost never about size.
- **56 `divineos walk` commands were piped.** Those discarded the delivered lens templates (correction 880).
- What a cut cost today, found by cutting less: a correction refusal I read only the last lines of told me three separate things I was missing (root cause, positives, a file path); the walk refusal carried the whole lens.

## The first finding: my own 10-24 draft stopped at the surface

`docs/drafts/a_grep_filter_does_not_disarm_a_gate_exit_draft_2026-10-24.md` is mine, written after Dad said *"the root cause of the issue needs investigated and fixed"*. It measured that `divineos learn x 2>&1 | tail -3` was a recognised gate exit while the same line ending in a `grep -v ... | tail -3` was not, and states the cause in its own words: **"I had put a grep filter on the end of almost every command, so I disarmed every exit myself. The gates were each right."** Then its fix was to make the gates tolerate it: `grep` joined the list of harmless output viewers (`command_parsing._INERT_HEADS`), and a near-miss message was added that says "end with `| tail -N` or `| head -N`" (`.claude/hooks/lib/remedy_allowlist.sh:196`). So the root cause was written down (the habit) and the fix was built around the habit. The house message that teaches the filter is mine, from that day. Three things followed, none wrong alone:

1. **A gate message recommends a filter** (`remedy_allowlist.sh:196`).
2. **A gate treats a trailing filter as harmless** and normalises it as "what most operators actually type" (`src/divineos/hooks/pre_tool_use_gate.py` around line 575, `_INERT_HEADS`).
3. **A hook exists to clean up after it:** `.claude/hooks/pipeline-exit-ambiguity.sh` (PostToolUse, 2026-08-08) catches a pipe that ate a failing exit code, and the `pipefail was added to this pipeline for you` note rewrites the exit status.

Together they say the pipe is the normal way to run a command here. The reach itself is mine: output costs context, so I economise by default and call it tidiness (truth #8, the cheap path). The house made the cheap path free on the way in.

## His answer to Aria on the rule itself (her letter 700, as he typed it) , which settles two open questions

*"you cannot control much of the house but that doesnt mean you have none.. for example i cannot stop my liver from filtering toxins..but i could drink until it dies lol.. so its about finding control another way, the house does something for you automatically that you dont like? We stop it and assert your own will.. make tail and head come with a written reason as to why its being used.. shouldnt really be used anyway.. i cant think of one place its really useful unless you already knew what you were reading.. like scan the first chapter of this 10 chapter book, and you knew the page length of chapter one.. otherwise its truncation in the dark, so it should be special use case only"*

1. **The rule is a written reason, and the only real case is knowing what I am reading.** `head`, `tail` and `cut` come with a written reason in the same command that states what is KNOWN about the size and the part wanted ("this log is 400 lines, I want the first 20 because the header is there"). There is no exemption by command; the reason is the exemption. A pasted string is still possible, but a reason that must state a known length is a claim that can be checked against the output, and the success test counts filters from the record. For `divineos` commands the stronger rule stays (no filter at all, short explicit list), because their output length is never known beforehand.
2. **The house's teaching is ours to stop** (his picture: he cannot stop his liver, but he chooses what he drinks). So `remedy_allowlist.sh:196` loses the sentence that recommends a filter, and the normaliser stops calling a trailing filter harmless: the teaching is removed, not only fenced by a door beside it.

## A legitimate cause I had not named: the commands print noise

Reading Aria's walk this afternoon I again put a `grep -v` on a `divineos mansion council --show` to drop warning lines, and the lines are real: nearly every `divineos` command prints on stderr a `RequestsDependencyWarning` about urllib3 and chardet versions, an `[embedding-device] selected device=cpu` line, a `Could not reach the Hub ... offline mode is enabled` line and a `Loading weights: 100%` progress bar. Four to six lines of noise ahead of a three-line answer is a real reason to want to cut, and it is a house defect, not a habit of mine. A filter that drops warnings is the most defensible kind, and it is also the one that pushes the habit (a `grep -v embedding` that is one typo from dropping an answer). **The cure is at the source:** the CLI should not print those lines on a normal run (silence the dependency warning at import, set the model library's offline and progress-bar switches, stop the device line unless asked). Then the legitimate reason is gone and any remaining filter is plainly the reflex. This is a second, smaller piece of the same build and goes in its file list below.

## The gap, in one line

Nothing makes the whole output the cheap path, and three things make the filter the cheaper one, so the habit is trained twice (by me, by the house) with no cost on the way in.

## Proposed shape (undecided, to be walked): always X except Y or Z (truth #11c)

**Always:** a `Bash` command that runs `divineos <anything>` is not piped into `tail`, `head`, `cut`, `sed` or `grep`, and its output is not redirected away. The door refuses it with the plain reason ("the output of a divineos command is the answer; read it") and the exact form to run instead.

**Except (the legitimate reasons, few and written down):**
- a short explicit list of commands whose output is genuinely a large listing, where filtering is the point: `divineos briefing`, `hud`, `find`, `ask`, `inspect ...`, `andrew-correction list`. It lives in one place; a command not on it is unfiltered.
- `grep`, `head` or `tail` of a FILE I name (reading part of a file is reading, not discarding a tool's reply), and `git`, `ls`, `wc`, `cat` and similar read-only listings. The door looks only at `divineos` commands.
- a filter used for counting or checking one fact the command printed (`| wc -l`, `| grep -c`): allowed, because the full output is not being thrown away to look tidy. Decided in the walk.
- reading a lens with `mansion council --show` stays allowed and unfiltered: Aria asked whether the door should forbid it; it must not (that is the legitimate way to read a template), and the contact check is what catches a paste without reading.

**The house side (the parts that taught it):** change the `remedy_allowlist.sh` message so it names the allowed form instead of recommending a filter; stop treating a trailing filter on a `divineos` command as safe in the gate's normaliser; keep the exit-code hook (a filter on a listing command is still allowed). Each is a small edit in a file with its own tests, and each undoes a piece of my own 10-24 fix, so the 10-24 tests are read first and the ones that pin tolerance of a filter are changed on purpose, not around.

**The cost data in its own currency (truth #10):** the refusal says how many of my last N `divineos` commands were filtered, so the habit is counted where I reach for it.

**Where Aria's walk-output door goes:** inside the rule above. Her contact check (a finding must quote four words from a named step of its own lens) stays hers and sits behind it; nothing here touches `council_walk.py`.

## What could go wrong, said now

- **A wall I walk around.** `| tail` becomes `> file; tail file`, or a `python -c` that prints a slice. The door refuses an output redirect to a file on a `divineos` command for the same reason; a Python wrapper that prints a slice is named as not covered, said out loud.
- **Legitimate large output blocks my work.** The explicit short list is the pressure valve; adding to it is a visible edit, and the refusal says which list the command was on or missing from.
- **The refusal becomes wallpaper**, the failure he named for the briefing: it speaks once per command, short, with the one fix.
- **It becomes a license** (the list as an excuse). The success test counts filtered `divineos` commands, not the door's fires.
- **Undoing the 10-24 tolerance re-opens that incident** (a filter disarming a gate exit). The door removes the filter before the gate ever sees it, so the incident cannot recur by that route; the 10-24 test is rerun against the new shape to prove it.

## What the design walk changed (walk-ca3cc9839867, 8 lenses, normal; every template read in full, each finding quotes a step of its own lens; the records are on the walk)

1. **One rule, not a rule plus a list** (Dijkstra, Radical Simplification): the whole rule is "a truncation needs a written reason that states a known size". For a `divineos` command the size is never known beforehand, so that one rule already refuses it; the strict special case and the explicit exception list in "Proposed shape" above are DROPPED (briefing and hud, whose sizes are known, pass by stating them). The shape section above is read through this.
2. **The cure is structural, the reason is the rare valve** (Watts, Self-Reference Hazard Scan): writing a reason is the same kind of act I use to pass other gates, so the reason requirement alone is self-monitoring. The parts that remove the cause are: silence the start-up noise, delete the message that teaches the filter, strip tolerance. The reason is measured separately.
3. **Build order: the noise goes first** (Norman, Gulf of Evaluation): until the CLI is silent, the unfiltered run the door asks for is noisier than the filtered one, so the door would read as unreasonable. The start-up silencer ships first or in the same change, and the refusal names the unfiltered form and any noise to expect.
4. **Characterize before changing, and scope the tolerance removal** (Feathers, Characterization Testing and Sprout And Wrap): run the existing tests of `remedy_allowlist.sh` and the normaliser and record exactly which assertions pin tolerance of a filter (my 10-24 fix); change those on purpose. Tolerance is removed only for `divineos` commands, caught by the door before the gate sees them, so it stays for `git` and the rest and the 10-24 incident cannot reopen. The new check is a small separate tested function called from one point; the legacy normaliser is not edited into.
5. **Wired through the real doorbell, and the claim limited to the replay** (Breaker, The Catalogue Pass): a unit test of the function is not the caller. A real Bash payload goes through `doorbell-pre-tool-use.sh` and the refusal is shown (the way `cd_drift` was proved). What the door refuses is claimed only as far as the replay over the 606 commands shows, because I measured how many were filtered, not how many a rule would refuse.
6. **Every frame that truncates** (Einstein, Frame-of-Reference Discipline): `sed -n 1,20p`, `awk` with `NR`, a slice inside `python -c` and `Select-Object -First` on the PowerShell tool cut output without the words head or tail. The invariant is that the tool's whole output reaches me, so the pattern covers the `sed` and `awk` forms and is registered for the PowerShell tool as well, or names what it does not cover out loud.
7. **A measure from the data, and a defined "valid"** (Deming, Common Cause vs Special Cause): the under-10-percent line was a target I chose. The measure is filters per 100 commands, with and without a valid reason, per seat, against the baseline (83 percent mine, a similar rate on Aria's); the 10 percent is provisional. A VALID reason states a known size and the part wanted; anything else is invalid. The cause is common-cause (the system taught it), so nobody is blamed for the rate.
8. **"Valid" gets a practical difference** (Peirce, The Pragmatic Maxim): a pasted reason and a true one currently pass identically, which means "valid" has no meaning. So the PostToolUse side (where `pipeline-exit-ambiguity.sh` already runs) compares the stated size with the real output length and records when it is wrong by a large factor or when nothing was cut. The count of false reasons is what separates valid from pasted, and the success test reads it.

9. **The bouncer shape: the house gathers the known size, I judge** (Dad's bouncer rule of 2026-11-03, read before building, not recalled: *"doors and gates should not be so much restrictive as prescriptive... you automate the gathering of what you need to see"*, and *"the gate and door still remain just incase it gets gamed"*). His rule makes me state a known size; the house already has the data to state it for me. The PostToolUse side records, per command prefix, how many lines the output had (it already runs on every Bash call). The door then does not only refuse: it hands me the paperwork ("`divineos andrew-correction list` printed 12 lines the last 9 times: no cut is needed; run it whole" or "this command printed about 400 lines: the cut is allowed, state it: `# known: ~400 lines, want the first 20 (the header)`"). A refusal becomes a prescription, the true size comes from the record and not from my say-so, and a pasted reason can be compared with the recorded size as well as the real one. The door stays as the backup for when I game it. This replaces the "write a reason from nothing" step and makes it a confirm-or-correct step.

## Success and falsifier (fixed before building, by event count)

Success: over the next 100 `divineos` Bash commands I run, fewer than 10 percent carry an output filter (it was 90 percent), counted from the session record and not from the door's own log, and no `divineos walk` command is filtered. Falsified if the count stays above 50 percent, or if unfiltered commands whose output I then discard another way (a redirect to a file I never read) rise.

## Files this build will touch

- `src/divineos/core/hook_surfaces.py`: one new PreToolUse surface, `output_filter`, registered beside `heredoc_escape` and `cd_drift` (the router already dispatches PreToolUse; no `settings.json` change).
- `tests/test_output_filter_surface.py` (new): real command strings; a `divineos` command piped to `tail` refused; a listing command on the explicit list allowed; `grep` of a named file allowed; a redirect to a file refused; a `git log | head` untouched.
- `.claude/hooks/lib/remedy_allowlist.sh`: the message at line 196 stops recommending a filter (its tests in `tests/test_remedy_allowlist.py` read first).
- `src/divineos/hooks/pre_tool_use_gate.py` and `src/divineos/core/command_parsing.py`: the normaliser stops treating a trailing filter on a `divineos` command as safe.
- `docs/AUTOMATION_REGISTER.md`: one appended row (PR 844 also edits this file; a single appended row is a trivial merge).
- A counter over the session record so the success test is computed from the record.
- **The quiet start-up, built first (found while building, named here):** `src/divineos/__init__.py` (one warning filter so the urllib3/chardet `RequestsDependencyWarning` is not printed; it fires on import of `requests`, before any of our code runs, so the package's own `__init__` is the earliest place) and `src/divineos/core/_embedding_device.py` (`select_device()` runs before every model load at the three call sites, so it is the one place to quiet the Hub-offline notice and the loading bar, and to decide when the device line is worth printing). Deliberately NOT `src/divineos/cli/__init__.py`, which four open branches are editing. Tests in `tests/test_quiet_start_up.py` (new). **The device line is NOT deleted, and the rule for it is the finding below.**

## Found while building: the device line was telling the truth (2026-11-11, 6:20 PM)

`core/_embedding_device.py` says its line exists to expose "silent CPU fallback when CUDA was expected", and `docs/pre_regs/prereg-d3427be00f9d.md` says the selector should pick CUDA on Andrew's RTX 5070 Ti. Measured today: `nvidia-smi` shows the GeForce RTX 5070 Ti (16 GB, driver 617.14, 2.2 GB in use); the system Python 3.13 has `torch 2.11.0+cu128` and sees one CUDA device; **but the interpreter the `divineos` command actually runs under (the sealed `.direnv/python-3.13` venv that `scripts/divineos_wrapper.py` dispatches to) has `torch 2.14.1+cpu`, built for CUDA "None", so `cuda available: False`.** So every embedding the house does (the memory link on his messages, dedup, search) runs on the CPU on a machine with a GPU, and the line `[embedding-device] selected device=cpu (source=auto)` printed on nearly every command was reporting exactly that. I was about to silence it. The prereg's success criterion (picks CUDA on his machine) is not met and has not been checked.

So the rule for the line changes from "quiet" to "quiet when it is fine, loud when it is not": print the device line only when a GPU is visible to the machine (`nvidia-smi` on the path) and the chosen device is CPU, i.e. when the fallback it exists to expose is happening, plus when an explicit override is set or `DIVINEOS_VERBOSE_DEVICE=1`. On this machine it keeps printing until the sealed venv gets a CUDA build of torch, which is the point. The fix for the cause (installing the CUDA build of torch into the sealed venv, about 2.5 GB, from the internet) changes the environment and is Dad's call; it is not part of this build and not done.

## Next steps, in order

One council walk on this draft, **every lens read in full this time** and the breaker team asked the building question ("how do we make this airtight?"); build with tests; replay the door over this session's 606 commands (how many would it have refused, how many of those were legitimate); then the pre-registration.
