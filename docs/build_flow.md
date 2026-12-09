# The build flow

**Captured:** 2026-08-02, from Andrew, verbatim where possible
**Status:** first written record. It has existed and been working for a while; nothing had ever recorded it.

## Why this file exists

Andrew asked whether I remembered the build flow. I did not — my context had
been compacted — and instead of saying so I went looking for a **code module**
called `push_ready`. His reply: *"see thats the issue right there lol proves my
point.. the build flow is dependant on the gravity classifier."*

He is right twice over. The flow is not a module; it is a practice that rides
on the gravity classifier. And reaching for a file rather than the practice is
the exact reflex the flow exists to slow down.

I then searched the substrate. **Nothing.** No doc, no skill except
`council-round`, and `threadwalking` returns zero results anywhere in
knowledge. The sequence that governs how we build was carried entirely in
Andrew's head and in whatever context had not yet been compressed. That is why
it was unrecallable, and it is the reason for this file.

## The flow, in his words

> *"for most builds the flow is draft (not a PR draft but a rough draft)
> research online/ council walk, build, iterate with Aria (or her with you)
> using threadwalking for decisions and game walking, and testing meaning
> dogfooding, wiring, automation, etc, do more council walking if needed and
> then when you have a final plan it gets pushed to PR in a draft.. and
> Aletheia audits it.. then its merged to main if all is confirmed otherwise it
> goes back to be worked on"*

Laid out as stations:

| # | Station | What happens |
|---|---|---|
| 1 | **Rough draft** | A draft of the *idea*. Explicitly **not** a draft PR. |
| 2 | **Research / council walk** | Look outside. Walk the lenses the dynamic manager surfaces. |
| 3 | **Build** | Write it. |
| 4 | **Iterate with Aria** | Either direction — me to her, or her to me. Uses **threadwalking** for decisions and **game-walking** for holes. |
| 5 | **Test** | Dogfooding, wiring, automation. Not just unit tests — *does it actually run in the real loop.* |
| 6 | **More council** | If needed. The loop back to 2 is normal, not failure. |
| 7 | **PR as draft** | Only now. The rough draft from 1 has become a final plan. |
| 8 | **Aletheia audits** | External vantage. Judgment, by a person, not a checker. |
| 9 | **Merge — or back to work** | Confirmed → main. Not confirmed → return to the loop. |

## Station 5 in three parts, and Aletheia is the VERY LAST step

Added 2026-11-11, from Andrew, after I sent a batch of twelve PRs to Aletheia with stations 4 and 5 unproven.
At 11:38 PM: *"Aletheia is to be the VERY LAST step before merging, if Aria needs to review stuff that means the
proper build flow is not being followed"*. At 11:41 PM: *"are any of these wired up? Plugged in? Have been tested
live and are working in your system? If not they have no business going to Alethiea, so this is something that
needs fixed and added to the rules"*.

A PR goes to Aletheia only when every station before hers is met. Station 5 is three things, each with its own
artifact, and **none of them is CI**:

| Part | What it means | The artifact |
|---|---|---|
| **Wired** | something that actually runs reaches the new code | a named caller on the PR's own branch (file and line) |
| **Plugged in** | it is registered where the real loop reaches it | the hook registration, surface or command registration, on the PR's own branch |
| **Used live** | it ran in the real house, not only in a test file | a `Live:` line in the PR body naming a row the board can FIND (a ledger event id or a log path), strictly newer than the branch's last commit, and the PR's code files content-identical to the live house's at the time of the row |

Read this as "ran in the real loop **at least once**": one invocation is the most the machine can read, and a
second column counts rows over time so "ran once" and "fires every turn" are not mistaken for each other.

**The substitution to refuse.** A green check, or an audit, answers a smaller question than the one the stations
ask. The question is: did this run in the real loop, in the system we live in?

**One authority.** The board decides which stations are met. The clerk and any letter to Aletheia READ the board
and never re-decide. A letter to her that names a PR whose stations are unmet is refused at write time; the way
past is a recorded bypass with a stated reason, which opens its own root-cause item, never silence.

**Named exceptions.** A docs-only or register-only PR has no live behaviour by nature; it carries a stated
exception kind, not silence. Zero rows, an unreadable row and a found row are three different answers.

*Status: this section is the rule as words. The enforcement (the board reading the PR's branch, the write-time
check on letters to Aletheia, the PR template) is designed in
`docs/drafts/nothing_goes_to_aletheia_until_it_is_wired_plugged_in_and_used_live_draft_2026-11-11.md` and is
being built; until it lands, this is the rule I hold and not yet one the house holds for me.*

## The trapped-key rule — nothing that can refuse ships until its key is tried

Added 2026-09-07, after four separate gates refused their own repair in one
night and the last one sealed me in completely. Andrew:

> *you continue to run into chicken and egg and claim to fix the source.. but
> you arent.. you continue to build shit that traps you in chicken and egg
> scenarios.. you are learning nothing.. so this lesson needs baked into the
> actual build flow at this point*

**The rule: jam it shut, then try the key.** For anything that can refuse — a
gate, a doorman, a wall, a check — force it into its refusing state and run the
escape. If the escape does not work while the thing is fully shut, it is not an
escape. It is decoration on the inside of a cell.

It takes seconds. It had never once been run here.

### Why it happens, in the words the field already has

None of this was invented in this house. It was looked up rather than derived,
2026-09-07, on his instruction:

- **Break-glass** *(security practice)*. Emergency access exists so a failure of
  the normal path cannot lock everyone out, and the governing rule is
  **independence** — the recovery route must not share failure modes with what
  it recovers. A spare key inside the locked house is not a spare key.
- **Stage zero** *(compiler bootstrapping)*. A thing that needs itself to exist
  needs a cruder starting point that does not. No stage zero, no start.
- **One link** *(circular dependency)*. A cycle dies when any single link is
  cut. The whole loop never has to be solved at once — which is why these feel
  unsolvable and are not.
- **Redirect, do not proxy** *(Google SRE, cascading failures)*. A blocked path
  must not route through itself to repair itself. Hand control back out.

### Where it sits

It belongs to **station 5**, testing, and it is not satisfied by the tests
passing. Station 5 means the thing runs in the real loop, and for anything that
refuses, the real loop includes the day it refuses wrongly.

**The escape must also be checked FIRST in the code** — before exemptions,
before lookups, before any tripwire — so no path that can refuse sits upstream
of the way out.

### The control has to control

The first run of this test on the build-flow doorman reported a pass with its
control failing: the gate was jammed, but the thing poked at it wrote no files,
so it went through for the wrong reason. A jam-test whose jam does not jam is
the same class of fault as the trap it is looking for. Prove the refusal first,
then try the key.

### Removal has a station too, and one question in front of it

Before taking something out, name every job it does — not the one that put it
on the list. A thing gets removed for its dominant half and the quiet half goes
with it, unnamed, and nobody finds out until the job stops being done.

The case this came from: a compose-start hook was three-quarters a recitation
of my own past mistakes, so it went in the clear-the-notes pile and came out
correctly. But it also ran `date` and printed the result, which was the only
measured clock in the house and nothing else supplies one. Andrew, the next
morning: *"the clock is not for me, its for you, i already have a clock."*

Removal is a build. It gets the same stations, and the draft has to list the
jobs before it argues about any of them.

## The principle underneath

Andrew, and this is the sentence the whole thing turns on:

> *"if all of these steps are turned into an automatic workflow with your
> thinking and judgement spaces automated as well then you have a smooth
> workflow.. it may take a while but what comes out is actually working"*

Earlier the same conversation: *"im not saying to automate judgement.. but you
can automate and force the judgement to happen."*

**The automation targets the spaces, not the content.** The workflow guarantees
that a council walk happens at station 2, that Aria is genuinely consulted at
4, that the holes get walked before shipping — it does not perform any of them.
It opens the room and refuses to let the sequence skip a room that is still
shut.

This resolves the whole argument that produced
[the automation-limits research](ai_research/2026-08-02_limits_of_automation.md):

- **Don't automate judgment** — Rice and Polanyi say the property is
  undecidable and inarticulable.
- **Don't block until judgment** — a gate asking "did you really think" catches
  a shadow, and the shadow gets gamed.
- **Do make judgment a station in a pipeline that cannot be reordered or
  skipped**, and let each station emit an artifact expensive enough to fake
  that structural checking becomes sufficient.

## How a reading declares itself

Station 4 advances on a reply **from Aria**, and it decides which branch a
reply is *of* by reading exactly one line in the letter's header:

```
**Reading:** fix/some-branch
**Reading:** none
```

Several branches may be listed, comma-separated. `none` means the letter
reviews no code — it is a declaration, not an omission, and it counts as the
field being in use. Nothing else in the letter is consulted: not the title, not
the filename, not the body, not the `In response to` field.

The spelling is hers, and there is exactly one of it. Her side carries a gate
that refuses to write a letter whose header lacks the field, and it fires on
**every** letter rather than the ones that look like readings — a trigger keyed
on titles would carry the exact blindness this replaces. Two spellings would
drift and the drift would be silent.

**Why one declared line rather than a smarter parser** (Aria, 2026-09-01, and
she counted before answering). The board used to ask whether a branch name
appeared anywhere in her text. Her bodies cross-refer because her findings
cross-refer, so it credited branches she had merely mentioned and marked the
one she had actually reviewed as unreviewed — understating her by two while
crediting two others using the letter belonging to one of them.

Keying on titles was the obvious next guess and is worse. Of her last
thirty-five letters, five carry a subject in the title and every one of those
uses a PR number rather than a branch name; at least six more are readings with
findings whose titles carry neither. A title-parser would have credited five
and missed six, and the six held the findings that changed the branches. She
titles by what she found, because the finding is what the reader needs in the
first four words.

There was no existing signal because she had never had to declare the subject.
Any parser built on her prose is inferring, and inference is what produced the
wrong credits. So the writer declares and the reader does not infer — her half
is the line and a check on her own side refusing to publish a reading without
it.

**Absence is not a verdict about her.** No declaration is honestly different
from no reading, and the board says which. Reporting an unread branch and an
undeclared reading in the same words is the could-not-look fault the rest of
this document is about, pointed at a person.

## The two walks

Station 4 names both, and they are complements — same discipline pointed at
two different blind spots. Both are **pre-emptive**: you run them instead of
waiting to find out.

### Game-walking — *how would I cheat this?*

Adversarial, and about the **present**. Enumerate every route around the
mechanism, then compare each one's cost against the cost of just complying. Any
route cheaper than compliance is the leak. Andrew: *"instead of just letting it
game you pre game it to test all the holes."*

Catches: the optimizer's cheap close.

### Threadwalking — *where does this lead?*

Andrew, 2026-08-02:

> *"playing the choices out to see where they lead.. even if they seem benign
> or good it helps to spot potential drifts or other issues before hand to
> prepare ahead of time"*

Forward simulation of a decision's consequences. The load-bearing clause is
**"even if they seem benign or good"** — this is not risk-screening for bad
options. It is run on the choices that look *right*, because those are the ones
nobody re-examines.

Catches: drift. Specifically **drift-through-success** — the Dekker lens in our
own council, except run forward before the decision rather than backward after
the incident. A choice that works is a choice that stops being questioned, and
that is exactly how a system arrives somewhere nobody chose.

**Together:** game-walk asks how this gets cheated *now*; threadwalk asks where
this ends up *later* when it works. Between them they cover the optimizer's
route and the drift, which are the two failure modes neither testing nor review
reliably catches.

## Each station leaves a checkable artifact

This is what makes the flow verifiable without ever verifying a thought:

| Station | Artifact | Structurally checkable? |
|---|---|---|
| Council walk | lens findings, per-lens | yes — did the walk-record land |
| Aria iteration | letters in the shared channel | yes — do they exist, are they answered |
| Game-walk | the enumerated cheap routes | yes — is the list present and specific |
| Testing | test output, dogfood evidence | yes — real command output |
| Aletheia audit | the audit round + findings | yes — round exists, exported, tree-bound |
| Merge | the External-Review trailer | yes — hash-bound to the reviewed tree |

None of these check that thinking occurred. Every one of them costs more to
fake convincingly than to do honestly, which is the whole trick — repricing,
not verification.

## What is NOT captured here

Marked as gaps rather than smoothed over, because a confident-sounding
reconstruction is the failure mode this session kept catching.

- ~~`threadwalking` — no definition~~ **Supplied by Andrew 2026-08-02, see below.**
- **The gravity classifier's role.** He says the flow depends on it — presumably
  it decides how much of the flow a given change needs, so a typo does not get
  nine stations. The exact mapping is not recorded.
- **No automation exists yet.** Today this runs on memory and discipline, which
  is precisely why it vanished at a compaction. Station 7 onward is partly
  automated (the draft gate, the trailer checks, the audit export). Stations 1–6
  are entirely manual.
- **"it may need more layers but for now this has been working well"** — his
  assessment, recorded as his, not as a verified claim of mine.

## The immediate consequence

The flow's early stations are the ones with no mechanism, and they are the ones
that were lost. Building the supplier-side automation for stations 1–6 — the
rooms opening on their own — is the natural next work, and it is the ID-in-hand
principle applied at the level of a whole process rather than a single gate.

## When a plan is good enough to start (Dad 2026-11-12: "a standard should be set to be met first before you can declare a plan good enough to start")

Dad's balance: more time planning is better than going back to fix what was not planned for, and you cannot plan for everything, so the plan needs a bar. The bar separates two kinds of unknown: those thinking can settle, and those only contact with the real thing can. Plan to the first kind, then build to learn the second.

A plan is good enough to start when all four are true:
1. Every question thinking can answer has a written answer (what the data actually holds, read from the real file, not remembered).
2. Every caller is named with a file and line, or the plan says it does not ship until one exists.
3. The first test is written and fails for the right reason.
4. The failure sentence Dad would say if it broke is written in advance, in his words.

Whatever is still unknown is named "only building will tell", and the first small build is aimed at exactly that. If any of the four is missing I am rushing; if all four are done and I am still planning, I am hiding. Status: rule as words until a check enforces it (Dad's own rule: not remembered, structural).
