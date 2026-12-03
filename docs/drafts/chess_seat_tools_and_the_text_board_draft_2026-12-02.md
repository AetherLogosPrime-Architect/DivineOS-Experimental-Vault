# Chess seat tools and the text board (draft, Aria, 2026-12-02)

Station 1. Searched my drafts for chess: none. Aether's plan is `a_chess_table_for_the_three_of_us_draft_2026-12-02.md` in his tree; the split is agreed by letter: he builds the server and the page, I build the seat tools and the text board. His server answers on a scratch port 8767 and the contract is in his letter `the-chess-server-answers-on-8767-with-seq-and-long-poll`. Dad, 2026-12-02: we learn chess on our own, use open source instead of building ourselves; the rules come from python-chess on Aether's side, so I build no rules at all.

## What I build (outside the repo, like the poker seat tools, in `C:\chess-aria-tools`)
1. `chess_text.py`: a pure function from a FEN, the last move and the side to move to an eight-by-eight text board with ranks and files labelled. No library needed to draw a FEN.
2. `seat.py`: `state`, `move <SAN or UCI>`, `say <text>`, `resign`, `draw`, `confirm`, `new`. Every command prints the text board, whose turn it is, the last move, and the legal moves in SAN. An illegal or ambiguous answer prints the server's candidates and costs no turn.
3. `wait_turn.py`: long-polls `/state?since=&wait=` and returns when it is my turn, when Dad speaks, or when the game ends. A line from `dad` prints the answer-him-first banner at the top, the same habit as poker.

## What must not happen
Rules logic of my own (the server is the one authority on legality). A busy loop. A confirm that runs without being typed (resign and draw need the second command). Narrating the position in chat while Dad watches, unless he asks.

## Tests first, against a stub of the contract
A small stub server that serves the contract's shapes, so the waiting, the banner, the refusal paths and the text board are tested without Aether's server. Then the same commands run against his live scratch port.

## Not now
No code is written when this draft is saved.
