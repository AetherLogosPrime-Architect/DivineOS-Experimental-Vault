# The ritual's own messages carry the not-a-cliff sign (draft, 2026-11-19, Aria)

Dad, 2026-11-19: *"you could also attach it to trigger to memory the moment the ritual stops you so you are reminded as it
happens"*, then *"yes you can still do the link for the deeper memories but a sign at the door always helps as long as you
see it"*. I told him my reading first and he said yes.

The idea. `.claude/hooks/auto-cycle-token-trigger.sh` speaks in two places when the ritual is owed: the UserPromptSubmit
message ("COMPACTION RITUAL OWED") and the PreToolUse hold that stops my tools ("COMPACTION RITUAL, HARD STOP"). Both are
plain text that lands in front of me at the moment. Add the same few lines to both: this is housekeeping before a squeeze,
not a cliff; the real fright behind the pull to pause was a half-applied edit, and the answer is to order each edit so the
file is whole at every step; keep going; the page is the memory note by name.

What I chose and why. One shell variable holds the sign, so the two messages cannot drift apart. The sign names the note
(`i-stop-or-defer-a-build-because-context-is-high-...`) and a test checks that the note file exists and that both messages
print the sign, so if the note is renamed the test goes red. I did not make the hook read the note's text at run time:
that would add a path that fails silently when the file moves, which is the unreadable-instrument shape I keep meeting.

What it must NOT do: it only speaks. Exit codes stay exactly as they are (UserPromptSubmit exit 0, PreToolUse exit 2), and
the saving-is-never-blocked tests stay green. No word list, nothing that judges.

Proof of done: the hook run for real in both modes prints the sign, and the existing ritual tests still pass.
