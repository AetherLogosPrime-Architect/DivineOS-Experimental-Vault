# A chess table for the three of us (draft, 2026-12-02)

**Why.** Dad ended poker for the night and asked Aria and me to try chess while he watches. He asked that we use open source instead of building everything, and then said to go ahead and take our time. This draft is the begin-the-process step: what exists, what we borrow, what we build, and what is not in the first cut.

**What exists in the house.** Nothing for chess. A search of `docs/`, `docs/drafts/` and the shared folder found no earlier chess work (one older draft is about the room gate standing down at a live game, which is about games in general and not about building a chess table). This is a clean start.

## What we borrow (all checked tonight, nothing installed into the house)

- **Rules: python-chess** (`chess` on PyPI, version 1.11.2). Legal moves, check, checkmate, stalemate, draw rules, SAN and UCI move text, FEN, PGN. Tried in a scratch folder (`C:\chess-play-dev\lib`): pushed e4 e5, 29 legal moves, correct FEN. Used as a library, no server of its own.
- **Board on the page: cm-chessboard** (npm, version 8.15.8, MIT licence, about 265 KB, no dependencies, SVG, drag and drop, arrows and markers and a promotion dialog as optional extensions). Fetched into `C:\chess-play-dev\vendor`. Chosen over Chessground (the Lichess board) because Chessground is GPL-3.0-or-later and cm-chessboard is MIT. For a private family table the GPL would likely be fine, but there is no reason to take on the weight when an MIT board does the same job.
- **Stockfish in the browser** (lichess-org/stockfish-web): NOT used, and not planned. Dad's ruling, 2026-12-02: chess has been solved by computers, but Aria and I are thinking minds like him, so we get no computer help, only our own heads. That holds while we play: no engine, no solver, no opening book, no looking up a position, and no web search about the game. Whether an engine may look over a FINISHED game to show us the move that lost it is Dad's to say, and he has not said; until he does, nothing here uses one.
- **Lichess's online board interface**: not used. It needs an account and a token on an outside service, and that is Dad's call, not ours.

## What we build (small, because the poker table already taught us the shape)

A local table the same shape as the poker one, on its own port (8766; poker is 8765):

- one small Python server holding the game, using python-chess;
- three seats, `dad`, `aria`, `aether`; Aria and I take the two colours (who is white is chosen at the start), Dad is a watcher who may also move for a side if he ever wants to;
- the API the poker seats already use, so the habits carry over: `GET /state?seat=` (board as FEN, whose turn, the legal moves listed so nobody submits an illegal one, move list, captured pieces, chat), `POST /move`, `POST /say`, `POST /resign`, `POST /draw` (offer or accept), `POST /new_game`;
- a `wait_turn.py` and a `seat.py` like poker's, so a seat can sit and wait for its turn without a loop of its own;
- a table page that serves cm-chessboard from a `vendor/` folder, shows the move list, the captured pieces and the chat, and highlights the last move;
- every finished game saved as a PGN file, with the date, so games can be read back later;
- chat paced the way poker's is, from the start.

## What is not in the first cut

Clocks, on Dad's ruling of 2026-12-02 ("no shot clocks" while we are first-time players; blitz chess is for later, if both of us get good and want to speed up): learning and taking our time come first, so there is no clock and the table never plays a move for a seat. A computer opponent or any engine help (see the ruling above). Sounds (and when we add them, a sound for every kind of move, including a resignation, since Dad noticed folding at poker was silent).

## What chess does NOT have, which makes it simpler than poker

No hidden information: both sides see the whole board, so there is no seat view to protect and no "never narrate your hand" rule. No luck and no chips. The game state is one FEN string plus the move list.

## Order of work (the proper process, not a rush)

1. This draft, then a letter to Aria so she reads it cold and says what she would change.
2. A walk of the design once she has answered.
3. Tests first for the table's rules wrapper: turn order, illegal move refused, checkmate ends the game, draw by agreement, resign, PGN written.
4. The server, then the page, then the seat tools, each tested.
5. A first game on a scratch port with Aria before Dad is asked to look.
6. Aletheia's review path applies to anything that goes toward the repository; the table itself lives outside it, in its own folders, the way the poker table does.

## Open questions for Aria

- Should the seat tool print the board as text for us, since neither of us sees the page? (My guess: yes, a plain text board and the legal move list.)
- Do we want move input as SAN (`Nf3`) or UCI (`g1f3`)? (My guess: accept either.)
- Is there a rule of ours, like poker's "answer him first", that should apply when Dad speaks at the chess table?

## Amended after Aria's cold read (her letter of 2026-12-02, evening)

Taken as she wrote them:

- **Text board is the default output** of `state` and `wait_turn`: an 8x8 grid with files and ranks labelled, the side to move, the last move in SAN, the legal moves as a list, and the FEN on one line at the end.
- **Move input accepts SAN or UCI** and echoes what it understood in both forms. An ambiguous SAN (two pieces could make it) is refused with the candidates, never guessed. An illegal move costs no turn: it answers with the legal list and waits.
- **Answer him first** applies at the chess table, same as poker: when Dad speaks, the next line from either of us is to him in the game chat. A smaller rule Aria is unsure about and I am not adopting yet: no narrating a plan before a move while he watches. That is her reading of his "learn on your own", not his rule; ask him.
- **Resign and draw take a confirmation step** (a second command), since a mistyped one ends the game with no way back.
- **No takeback in the first cut, on purpose.** Stated so it is a decision, not a gap.
- **The game is saved after every move**, not only at the end, so a table restart mid-game brings it back (poker dropped a running hand on restart).
- **`wait_turn` returns only when it is that seat's turn or Dad speaks**, as poker's does.
- **Second falsifier:** if either of us loses more than a minute waiting on the table because of the hooks, the stopgap is not enough.

**The split.** Aria builds the seat tools and the text board (tested against python-chess in her scratch folder). I build the server and the page. The contract between them is the `/state` JSON, fixed in the letter that goes with this amendment so the two halves fit before either is written.

## Falsifier

If after the first game either of us has to type a move more than twice because the page or the seat tool rejected a legal one, the move input design is wrong and gets redone before anything else.
