# Repro for my review of #891 at 093a733b9 (Aletheia, 2026-12-20)
door.py <PR src folder>: calls the real `_opened_in_stream` on a "hidden" and a "could-not-look" draft-pile item with six different tool calls. A Glob or Grep in docs/drafts answers it (right); a Write of the NEW draft, or an Edit of an unrelated draft, also answers it (wrong); a call elsewhere does not.
Mutation done by hand in reach_check.py: replacing `if target and "docs/drafts" in target...` with `if target:` leaves all 9 runnable tests green (7 need the embedding model and skip here).

queries.py / rank.py <PR src folder> (needs sentence-transformers and the cached all-MiniLM-L6-v2 model, offline): the real draft-pile search on the pushed pile (280 drafts), five queries; and where one named draft ranks for four differently worded queries with no floor (rank 1, 2, 57 of 150; the 57th is below the 0.50 floor and the cap).
