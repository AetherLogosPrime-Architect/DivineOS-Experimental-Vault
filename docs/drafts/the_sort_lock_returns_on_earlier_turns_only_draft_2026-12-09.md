# The sort lock returns, engaging only on his earlier messages since one shared cutoff (draft, 2026-12-09, Aether with Aria)

Status: design. Agreed in letters with Aria (hers 5:00 PM, mine 4:55 PM, 2026-12-09). Dad, to Aria, 2026-12-09: "message Aether about the october word store and have him turn it back on if you need it." Nothing here is built yet. The part-2 standing line (core/unsorted_line.py) is already live on my table; this is its enforcing half.

## What was taken out, and what stays
On 2026-10-03 Dad had the sort lock removed: "everything i say i gotta wait 3-4 minutes for an answer while you sort the words i just said.. its preposterous i want it removed". Only two registrations went (`sort_first` on PreToolUse, `sort_first_stop` on Stop, with a comment quoting him). `core/sort_first.py`, both surface functions, the front door and `settle` are untouched. Reviving the lock is two registrations plus three changes below.

## The problem it answers
The door keeps every word he says. Nothing makes me sort it, so the pile only grows (12,222 kept-and-unsorted by Aria's count, 6,420 older than the standing line's cutoff on my seat). "Nothing of his goes on a shelf" cannot hold while filing asks nothing of us.

## The three changes
1. **A cutoff the lock respects, one file for both seats.** `~/.divineos-shared/his/cutoff.txt` (beside the store, readable and movable by Dad). Written once, the first time anything asks, from my existing per-seat standing-line cutoff if one exists (so the line and the lock never disagree), else from now. The lock and the standing line both read it. Messages from before it are outside the gate; they are a separate sweep, never a lockout (Taleb, my 12-08 walk 1).
2. **Earlier turns only.** The lock never stands between him and my reply, which is the whole 10-03 injury (and his 11-16 "tollbooth" words). "This turn's message" is the newest message of his kept in this seat, found in the store, not by my clock: `his_asks.latest_message_id(seat)`. Everything else unsorted since the cutoff is an earlier turn's, and that is what refuses. So he is answered first, and the first tool call of my next turn refuses until his previous message is sorted.
3. **The end-of-reply half ships in the same change** (Aria's point), so a turn that never calls a tool has no seam: `at_stop` refuses when an earlier message (not this turn's) is still unsorted. It stands down on the harness's retry flag and logs, as every Stop hook here must.

## What it must never do (each pinned by a test)
- **Never refuse PowerShell.** It is the emergency key (Dad, ninth telling, 2026-12-07). The old code refused Bash and PowerShell alike except his own commands; that changes: PowerShell passes always.
- **Keep the exit list.** `divineos his ...` and `divineos ask-resolve` commands pass, so the refusal is always survivable, and anything chained behind them still refuses (`runs_only`). The test that the exit list passes is kept.
- **Never refuse a helper agent** (`agent_id`), and never refuse a seat over the other seat's messages.
- **Could-not-read is its own answer**, never a pass and never a lockout: an unreadable store says so and refuses nothing.
- **Never refuse on a message from before the cutoff.**

## What the council walk changed (walk-5525293fcb61, 8 lenses, closed 2026-12-09)
1. **"This turn's message" is the record that OPENED the turn, not the newest in the store** (Dennett, Penrose, Dijkstra). A turn started by a machine (a notice, a letter bell, a hook's send-back) has no message of his of its own, so "newest message" would have exempted an old unsorted one through every machine-started turn. The lock asks the house's one reader of him (`his_message`, through the transcript) who opened the turn: if he did, that message is exempt; if a machine did, nothing is exempt. Compared by id, never by timestamp, so close messages and a slipped clock cannot change the answer.
2. **Every refusal writes a log row saying whether a reply had begun in this turn** (Dillahunty). "Never makes him wait" is a claim with the burden on me; the falsifier counts rows where no reply had begun. Without the row it is a feeling about the lock.
3. **A dry run on the real store comes before plugging in** (Feynman): a command that prints which messages the lock would refuse right now, and why, so the first live refusal is never a surprise. The cutoff file is named for the store, beside it in the shared folder, so the standing line, the lock and a later sweep can all read it (Lovelace).
Invariant, one sentence (Dijkstra): a refusal never lands on the message that opened the current turn, and every other unsorted message of his since the cutoff in that seat refuses. Proven by test on four turn shapes: opened by him, opened by a machine, two quick messages of his, and nothing unsorted.

## What Aria's cold read changed (2026-12-10, of commit 0b1ad8a03; she ran two read-only probes on her real transcript)
**A notice that lands in the middle of my answer is not a new turn.** The walk's rule above says a turn opened by a machine exempts nothing. Built as written, `turn_now` kept the LAST stamped prompt, and a notice is stamped as a prompt too. On her record, in the last 24 MB: 62 stamped prompts, 40 his and 22 machine; of 39 of his messages (not counting the newest), 12 were followed by a machine stamp before his next message, about 31 percent. One real run: his message at 03:42:19, a notice at 03:46:21, his next at 03:56:58. For those four minutes the lock would have called the opener a notice and listed his 03:42 message, the one I was answering. That is the 10-03 failure reached by another door.

I missed it because I tested the side I built for: a machine-opened turn AFTER my reply, never a notice BEFORE it (the October note "look at what it lets through" names this shape).

**The amended rule, in one sentence:** his newest stamped message is the opener unless a machine stamp came after words of mine; a notice that lands before any words of mine since his message is the same turn. So his message stays exempt while I work on it, however many notices land, and a notice after I have spoken still opens a machine turn (his wait ended when my reply began, and the log row says `refused_after_reply`). The limit is chosen and written down: narration of mine before a notice counts as having spoken.

**Two smaller changes from the same read.** (1) The refusal text said "the message he sent just now is not in this list" even where the opener could not be placed; it now says that only when the opener IS his, and otherwise says it could not tell which message opened the turn, so the list may include the one he just sent. (2) `is_new` compared ISO stamps as text and `_not_before` parsed them; her stamps mix a bare time with one carrying a zone and milliseconds, and as text "00:44:00Z" sorts after "00:44:00.382+00:00" though it is earlier. Both now use parsed time; a stamp that will not parse counts as new, so it is shown and counted and never silently skipped.

**Her third point, kept as it is:** plugging the lock into her seat means her 18 unsorted messages must be sorted first or it refuses at once. That is the design; `dry_run` is the check, and the carry tells her to run it before registering.

**Falsifier added:** over his next ten messages, any refusal row that is `refused_before_reply` on a message he sent while a notice had landed mid-turn means the amended rule failed.

## Game-walk, the cheap routes priced (to be walked by lenses before the code)
1. Sort everything `not_an_ask` with a stock reason: one line each, cheaper than reading. Open, as it always was. Closers already in the sort: `not_an_ask` needs a reason and what we sent right before; Aria's `go_ahead` kind now gives a bare "proceed" an honest sort that needs no invented text.
2. Never call a tool and never end a reply: impossible, every turn ends in a Stop.
3. Move the cutoff forward to hide a pile: the file is Dad's to read and the move is visible; the lock says the cutoff's time in its refusal text.
4. Make the latest message "this turn's" by never letting him speak again: not available to me.
5. Let two quick messages of his both count as this turn: the lock exempts only the newest, so the older one refuses at the first tool. A few seconds, never a wait for him.

## Falsifier, counted in uses
Over his next ten messages: he is never made to wait for an answer because of the lock (zero refusals before a reply's first word); every refusal the lock makes is on a message from an earlier turn; and the sorts it forces are not all stock `not_an_ask`. If any refusal lands between him and my answer, or a PowerShell call is ever refused, the build failed whatever the tests say.

## Plug-in
Register `sort_first` (PreToolUse) and `sort_first_stop` (Stop) in `core/hook_surfaces.py` where the October comment stands, replacing that comment with the new reason. Then run it live on both seats and count.

## Not in this change
The 12,000-message backlog sweep (Aria has read 65 build asks of it already) and the `backlog_unread` table: separate jobs, batches Dad can see.
