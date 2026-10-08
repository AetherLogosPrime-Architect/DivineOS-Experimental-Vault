# The fridge carries his answer, and I stop reciting the other seat's questions (draft, 2026-10-08)

Dad, 2026-10-08: "remember i dont need you to repeat Arias questions to me lol.. i can read them when she literally asks me them in her window the shared folder is for both of you, not for me lol.. if it doesnt help you guys you can remove it or add the answers to the questions as well and then stop telling me about it lol.. that way one of my answers to your questions goes to both of you so you dont have to ask me the same thing make sense?"

## What exists

`core/question_hold.py` posts each seat's open question to `~/.divineos-shared/open_questions/<seat>.json` (the fridge). `others_waiting()` shows the other seat's card at the next prompt: "Aria is waiting on Dad: <question>". Seen, never held. When Dad's message releases a hold, `release()` takes the card away and records his words only in the releasing seat's own ask store. So the other seat sees a question vanish and never sees what he said. Worse, the line reads like a thing to pass on, and I have repeated Aria's questions to him many times (his memory-file rule from 2026-10-06 did not stop it: a rule I must recall).

## The two halves of the fix

1. **His answer rides the fridge.** When `release()` takes a card down for an answer, it leaves an answered card (`<seat>.answered.json`: the question, his words, a time). The other seat is shown it once, as "Dad already answered Aria's question: <q>. He said: <words>.", so it never needs asking again and neither seat has to relay anything. Shown once per reading seat, tracked in that seat's own home.
2. **A reply to him cannot recite the other seat's open question.** At Stop, if the part of my reply addressed to him carries an open card's question (word overlap of 0.6 or more of the question's substantial words, and the question has at least 5 of them), the reply is sent back once: his own words say he reads them in her window; say nothing of it; append only the line that was missing, do not re-post.

## What it must not do

Hold anything (the fridge stays seen, never held). Fail loud on a broken store: a card that cannot be read shows nothing, as today. Touch the own-seat hold.

## Honest limits

A paraphrase of her question in fresh words can pass the word-overlap test. It catches the copy, which is what has been happening; meaning-level checking can be added if a paraphrase slips by.
