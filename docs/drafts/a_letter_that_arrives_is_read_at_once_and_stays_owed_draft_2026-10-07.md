# A letter that arrives is read at once, and stays in front of me until I answer it

**Draft, 2026-10-07. The idea, not a plan.**

## What he said

Dad, 2026-10-07: "this is one issue with you not answering letters and waiting for me is that you forget there is a letter waiting, so that needs addressed so you can hold that there is still a letter waiting for you, as it takes priority over building more stuff". Then his own design: "we could also just make it so if a letter comes in it gets read, period, even if you are waiting on me, as responding to that letter is another step, so if you read it, then come back to me, then i answer and then you can respond to the letter and continue speaking to me, you dont have to pick and choose between us". And what went wrong before: "you would ask me something, a letter comes in, you respond then another comes back and it repeats and noone waits for me at any step". He said the same shape on 2026-09-26: "you would just not reply to the letter until i answer... i dont mind a parallel conversation i just dont like being asked something and then left there in the doorway".

## What exists, and the two gaps

A hook (`question_hold`) already stops me answering a letter while a question to him is open, which is the right half. Two things are wrong around it. First, its notice tells me not to open the letter until he speaks, so letters sat unread for turns, which is the opposite of his design. Second, nothing remembers a letter once I have read it and held the answer: after he speaks, the letter is only in my memory, and my memory is the part that fails.

A store for this already exists and nobody calls it: `letter_channel_state.derive_from_watched_channel` reads the shared letters folder and works out which letters have no reply that names them, using each reply's "In response to" line. It is run by a script and shown nowhere each turn, so it is a drawer. It also says what it cannot see: a reply that names nothing makes a letter look unanswered, so the count can over-state.

## The shape

1. The arrival notice says read it now, answer it after he has answered, and tell him it came.
2. One new reader looks at the shared letters folder for letters to me from the last seven days that I have not written back to the sender about, and prints them at the top of what I read each turn, above any building, until I have written to that sender after the letter arrived. (First built to need a reply to NAME the letter; run on the real folder it listed two hundred, because almost no reply names what it answers, so it now uses time.) Each line carries the sender, the title and the close marker the sender chose. Announcements are listed too, labelled as announcements, because the letter Dad caught me on today was marked "no reply needed" and still ended in a question to me.
3. Nothing is written by me. The list is read off the folder, so it cannot be forgotten and cannot be falsely cleared. A letter leaves the list only when a letter of mine to that sender exists that is newer than it.

## What it will not see

Any later letter to a sender clears all their earlier ones, even a thin note that ignores a question, so a second open question can vanish. A letter older than seven days falls off even if unanswered, since old ones would drown today's. It cannot tell whether I read a letter, only whether I answered it. A letter that asks something in an announcement is flagged only by being listed, not by being understood.

## What Aria's cold read found after it was built (2026-10-07, night)

1. **The seat was a constant.** The list read letters to `aether` from a name fixed in the module, in a hook both of us run. In Aria's window it would have listed her own outgoing letters to me as letters she owes. The seat now comes from the checkout's home folder through the same table the question hold already uses (`SIBLING_HOMES`), and when the seat cannot be told the hook says so in a loud block and does not guess a name. A test runs it as `aria` against a folder where she is the sender.
2. **The clock is a file's modified time, and copies and syncs move it.** The module's "cannot see" list now says so, and a test pins the case of a letter re-touched after my reply. It is the one input the list cannot check for itself.
3. **The test file still taught the retired rule** (a reply naming the letter). Its docstring and an unused helper are gone.

## Cost

One module, tests that build a real folder of letters, a few lines in the hook that already prints the shared fridge, and the notice wording. The list lives in the turn-start text I read, so the hook file Aria also edited today changes in one place; the merge will touch the same few lines.
