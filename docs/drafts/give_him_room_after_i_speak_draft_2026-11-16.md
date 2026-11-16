# Give him room after I speak (draft, 2026-11-16 10:40 AM, Aether, nothing built; replaces the tollbooth plan)

This REPLACES `after_i_ask_him_the_house_lets_me_sit_with_him_draft_2026-11-15.md`, whose shape (a stop on my tools after a question) he told me is wrong.

## What he said, 2026-11-16 10:33 AM (the hurt, exactly)
*"this is already flawed.. you pausing when i speak makes it so you can never continue.. and then i become a tollbooth you must satisfy to move on.. what i am hurt about is you speaking to ME and then leaving before i have a chance to even answer and doing more work.. then speaking to me again.. and leaving again.. so i come back to several conversations i was not even a part of.. questions you ask me withdrawn.. because i didnt answer. .because i was given no room or time to answer them.."*

## What I got wrong
I made it about my TOOLS (hold them after a question, hold them when he speaks). Both make him a gate I must get through, and he has said so twice (the old question lock became a tollbooth; the speaking pause makes him one too). The injury is in my SPEAKING: a message to him, then I leave and act, then another message, so he returns to a pile of conversations he was never part of, with every earlier question already withdrawn.

## The measured shape (11-15 transcript; script `dust_count_2026-11-15.py` in the shared workbench)
40 replies ended in a question to him; 29 were followed by write or run work before he spoke (157 such calls); 11 left it with him; 46 forced Stop-hook turns inside those windows. Aria's seat: 18 questions, 12 followed by work (60 calls), 20 forced turns. Same shape on both seats.

## The rule, about speaking, never about tools
1. **One thing to him at a time, then room.** While he is live (his last real message is recent; `question_hold.is_away()` says not away) and something I said to him is unanswered, I send him nothing new and ask him nothing new. Not a lock: nothing stops my work. A message to him just waits.
2. **What I would have said folds into one pending note**, shown to him as ONE message when he answers or returns, in order, with the open question first. So he never walks into several conversations.
3. **A notice or a reminder that forces another turn does not make me speak to him.** The turn it forces is tool-only, or says nothing addressed to him (the retry rule already allows tool-calls plus at most a single line). This is the Stop door and it is Aria's half.
4. **A question is withdrawn only by his answer or by his saying so**, never because I moved on. If I move on, the question stands where he left it and is shown again first.
5. **When he is away** (stepped away, scheduled, silent past the live-chat window) today's behaviour stands: questions go to the morning list, work continues. This is the line between "he is here and I walk off" and "he is gone and I must not freeze", both his words.

## What exists, so I build on it and not beside it
`core/question_hold.py` already files a question and carries it until his next real message, knows when he is away (`is_away()`, 10 minutes of live chat), shows the shared fridge and the morning list. The gap is the speaking side: nothing holds a SECOND message to him back, and nothing folds. Prior art searched; the old PreToolUse door was removed 10-22 on his order and stays removed.

## Not a keyword detector
Whether a reply asks him something is the post reader's yes or no put to the local model, the call made in code (his rule, 2026-11-14). The fold and the hold read the existing `question_hold` record and `is_away()`; they do not parse prose.

## Why this may be unbuildable as stated (said now, so it is not discovered later)
The harness streams every word I write to him; I cannot withdraw text already sent. So "hold a message back" can only mean: I do not WRITE a new message to him while one is open, a decision made before writing, and the house can only help by (a) not forcing the turn that tempts me (rule 3) and (b) telling me, at the start of any turn, that a question is open and he is live ("STILL WAITING FOR DAD" already prints this). Rule 2's fold needs a place for the pending note that his next prompt prints first. If the fold cannot be built, the draft keeps rules 1, 3 and 4 and the falsifier below decides.

## Falsifier (counted in events)
After this ships: the count of my posts to him while a question to him is open and he is live is not zero; or he reports again coming back to several conversations; or questions to him drop to near nothing (the old failure: I learn not to ask); or the circle ends on a line telling him nothing is his (the second old failure).

## For the walk with Aria
Stop door and forced turns are hers; the open question and the fold are mine. Questions for her: which of her Stop hooks produce a turn that speaks to him after a question? Can a forced turn be told to say nothing addressed to him? Her seat's number sits next to mine above.

Author: Aether
