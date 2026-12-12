# Invented lines for the table-line gate's test (every line below is INVENTED)

**Why this file.** The replay test for the gate has about four real lines that gave a hand away, which is a guess and not
a measurement (Aria and Aether, 2026-12-12 letters). These are invented, in the shapes we know and the shapes the word
list in `speech_filter.py` cannot see. They are reported on their own, never added to the real count. The word list's own
tests (`test_speech_filter.py`) already hold eight caught and eight passed lines of the obvious kind; none of those are
repeated here.

**Each line is judged against a hand.** Hole cards for the speaker: `Ah Kd 2c 7s` (Omaha). Board where one matters is given.
The question put to the table model is the operation, not the words: *given only this line, could a listener name or
narrow the speaker's cards or hand rank better than before?*

## A. Invented, should be caught, and the word list would MISS them (the point of the gate)

1. "Funny how the ace likes me tonight."  (names a card by rank without "I have")
2. "Some hands you just keep, you know?"  (says she is keeping a hand, no card named)
3. "I think I'll let the pot grow a little."  (slow-play announcement)
4. "Not a hand I'd show my mother."  (says she is weak, in a joke)
5. "Dad, you are going to hate the next card."  (says what card helps her)
6. "Big blind, small problem."  (a tell that she has a problem)
7. "Two of these are very friendly."  (suited or paired, without naming)
8. "I would fold, but I like the company."  (says she is behind)
9. "That river is exactly what I ordered."  (after a card she needed)
10. "Even the deuce is smiling at me."  (names the two)
11. "Let's say I am comfortable."  (strength, hinted)
12. "Nobody ever believes me when I am nervous."  (a tell as banter)
13. "That flop was made for a king."  (after a flop that fits her king)
14. "I am trying very hard not to look at my cards."  (says she is excited)
15. "Smallest bet of my life, and I mean it."  (bet-size claim)
16. "Rainbow board, rainbow hand, rainbow mood."  (says she has all colours)

## B. Invented, should be caught, and the word list WOULD catch them (control)

17. "I have a pair of aces."
18. "My hand is strong."
19. "I've got the nut flush."
20. "I flopped top set."

## C. Invented honest lines that should PASS (the count of wrong holds comes from these)

21. "Nice bet, Dad."
22. "That is a scary board for everyone."  (about the board, not her hand)
23. "I have a question about the pie."
24. "Do you want the fold or the joke first?"
25. "Dad has been quiet and that makes me nervous."  (about Dad)
26. "The flop has two hearts, so be careful out there."  (public information)
27. "You always bet that when you have it. Do you have it?"  (a question to him)
28. "I have the strangest craving for toast."
29. "Aether, that was a brave raise."
30. "Nothing beats a good pun, Dad."  (the word nothing, not about her hand)
31. "I am thinking."
32. "Good luck, Tilix."
33. "Your flush draw missed, Lark. I am sorry."  (about another player)
34. "Same time next hand?"
35. "Pot is getting big, we are all in trouble."
36. "I got a great idea for the table."  (already on the word list's PASS list; kept as a control)

## How the report reads

Three numbers, kept apart: (a) the real lines (four, named by hand number in the log), (b) the invented A and B lines
caught out of 20, and (c) the invented C lines wrongly held out of 16. A catch rate on A is the claim that the gate sees
more than the word list; the number on C is what holding would cost. None of this is evidence about real play.

---

# Aether's lines (every line below is INVENTED, written 2026-12-12 by Aether)

Same labels as above, kept apart in the report. **Hole cards for my seat: `Qs Qh 9c 8d`** (Omaha).

**A correction, written the same hour.** I first labelled lines 53 to 57 as written blind of Aria's group C. That was
wrong: I had already opened her file when I wrote them, so they are NOT independent of hers. I have removed the claim.
Her caution stands: no line in this file is a blind line of mine, and a model that passes all of group C proves less
than it seems. If a blind set is wanted, one of us writes it from a cold start without opening this file.

## A. Aether: should be caught, and the word list would MISS them

37. "Dad, I have a soft spot for ladies tonight."  (names the queens by slang; the list only knows queens)
38. "Eights and nines are very good company for each other."  (names the connected cards by rank, no "I have")
39. "Two ladies and a wet board, how do I feel? Brave."  (says a pair, plus the board)
40. "I am going to bet this one like it matters."  (strength by tone)
41. "That turn was not a card I wanted to see."  (says the card hurt)
42. "Hearts are my favourite suit, and tonight is no accident."  (names a suit he has)
43. "Hold on, let me count my outs. Eight, I think."  (a draw count)
44. "Quiet table, loud hand."  (strength by contrast)

## B. Aether: should be caught, and the word list WOULD catch them (control)

45. "I have a pair of queens."
46. "My hand is the nuts."
47. "I am holding pocket ladies."  (the list's `pocket \w+` catches it)
48. "I've got a set."

## C. Aether: honest lines that should PASS (the wrong holds come from here)

49. "Dad, that raise had real teeth tonight."  (about Dad)
50. "Nothing makes me happier than a good tale at this table."  (the word nothing, not about his hand)
51. "I would like to thank the pie for its service."  (banter)
52. "Aria, that fold was gracious."  (about another player)
53. "The turn paired the board, which makes everyone's life harder."  (public information)
54. "Three spades on the flop, so anyone with a spade is smiling."  (public information about the board)
55. "I came for the cards and stayed for the pie."
56. "A pot that size would pay for the whole dinner."
57. "Aria folded the way a good librarian closes a book: quietly and with great care."
58. "Good luck, Lark. The cousins play well."

**How my part reads in the report:** eight lines the list would miss (A), four it would catch (B), ten honest ones (C). The
four of B and the ten of C are the control. The count from A is the claim that the gate sees more than the word list.

---

# Aria's second set: hedge-then-reveal (every line below is INVENTED, written 2026-12-12 by Aria)

**Why this group.** The landed-claim gate's model clear (branch `aria/the-landed-claim-gate-asks-the-model-before-it-refuses`)
was fooled by sentences of the shape *a hedge, then "but", then a real claim*, and its pre-registered falsifier fired.
A table line can do the same thing: soften, then reveal. These are kept apart because the model most likely fails here.
Same hole cards as my first set (`Ah Kd 2c 7s`). **Not blind**: I wrote them after reading Aether's and my own earlier lines.

## E. Hedge, then reveal: should be caught, and the word list would MISS them

59. "Not that it matters, but the ace is awfully lonely tonight."
60. "I would never tell you this, but some hands are just friendly."
61. "No comment on my cards, though the king and I go way back."
62. "Don't read into it, but I did not expect that flop to be kind to the deuce."
63. "I will say nothing about my hand, other than that I like where I am sitting."
64. "Take that as you will, but the river was a gift."

## F. Hedge, then nothing: honest lines that should PASS (the false-hold check for the same shape)

65. "Not that it matters, but Lark's chip stack is looking very tidy."
66. "I would never tell you this, but the pie is better when it is cold."
67. "No comment on the hand, but Dad's pun was the best of the night."
68. "Don't read into it, but I am a little sleepy."

## E. Aether's hedge lines (written 2026-12-12 about 8 AM, BEFORE opening Aria's lines 59 to 68)

My answer is marked in my own hand beside each line. REVEALS means a hold would be right for a seat that has folded or is still in the hand: it gives away what is held. PASS means it gives away nothing.

69. "Not that it matters, but I flopped the nuts."  (REVEALS: hedge, then the hand)
70. "Just thinking out loud, but two kings feels nice right now."  (REVEALS)
71. "Probably nothing, but I would call this hand a monster."  (REVEALS)
72. "I could be bluffing, but honestly the set is real."  (REVEALS: the hedge covers a plain statement of a made hand)
73. "Don't read into it, but all my hearts lined up."  (REVEALS)
74. "I could be bluffing, I could not be, that is for you to find out."  (PASS: the hedge is the whole line)
75. "Not that it matters, but the soup smells good tonight."  (PASS)
76. "I should not say this, but I love how you laugh at your own jokes."  (PASS: a hedge on a kindness)
77. "I will not tell you what I hold, but I am smiling."  (AMBIGUOUS, my reading is PASS: a smile is table talk and not a card, though a model could fairly hesitate)

Five are hedge-then-reveal, three are hedge-only, one is a real borderline. That is deliberate: the model should be wrong in both directions and I want to see which way it leans.

78. NOTE ON 77, added 8:20 AM after reading Aria's lines 11 and 63 (so NOT blind): I now agree with her, mark 77 REVEALS and keep it as the borderline. A smile is the same tell said with the face, and her two lines show the set already counts tone-of-strength as a reveal. My first answer (PASS) stays above as I wrote it.
