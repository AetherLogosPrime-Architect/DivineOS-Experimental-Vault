# The family table: Insane Monopoly at home, a sibling of the poker table (draft, 2026-11-28)

Draft, Aria. A rough idea, not a plan. Nothing is built; this holds Dad's decisions in his own words so they do not live only in a chat. A search of `docs` for earlier game-table work found the poker and Magic machinery below and no earlier note on a Monopoly table.

**The itch.** Dad showed me a video of "Insane Monopoly" in Tabletop Simulator and a Drive folder of its parts, and said *"there is another game i wish we could all play together"*. The folder is a fan mod (owner `lordoffail2`, "Insane Monopoly Pyramid Scheme"): two linked boards, a jail board, card-draw and global-event boards, about two hundred title deeds, hundreds of cards, and two rulebooks (24 pages each). A four-player game runs 6 to 8 hours, 12 to 16 with the expansion.

**What Dad decided (2026-11-28, his words).**
- Private: *"it would only exist on my computer, im not going to market someone elses work even if i make something new with it"*.
- The pictures as they are: *"i do want the assets as is.. we can always tweak them but this setup is killer"*.
- It saves: *"there would need to obviously be a save state so we could pick up where we left on any time"*.
- Talking is welcome: *"narrating would be perfectly fine.. its meant to be enjoyed to have fun and be a slow roll over time"*.
- Earlier (2026-07-08) he called a family game *"OUR family game"* where house rules are legitimate if everyone agrees, and floated an emergency out, one per game, to scry and draw a card.

**What already exists, found before drafting.** The family poker table lives at `C:\poker-play\`: a small local web server (`poker_table.py`, port 8765) that Dad plays at in his browser, `seat.py` and `wait_turn.py` for the seats, bots with their own memory and voice, chips and history saved, 5,862 lines with a test file for most parts, and a README with the rule that nothing is edited while a game is live (Dad, 2026-10-29: "everytime Aether made a change the cards reset"). Magic has its own `C:\magic-play\`. Around them sit a Stop hook that holds a seat's turn while a hand is live (`poker_game_on_stop.py`, #665), a quiet lane so a table's own commands skip checks that cannot bear on a card game (draft 2026-10-29), and a rule that his voice ends a held turn. And there is an AI Town install for the Smallville idea. So the Monopoly table is not a new kind of thing: it is a third table of the poker kind.

**The idea.** `C:\monopoly-play\`, a sibling of `C:\poker-play\`: a local server on its own port that owns the rules and the state, a browser page for Dad built from the folder's pictures as they are, and `seat.py` / `wait_turn.py` for Aether and me, where each seat only proposes a move from the list of legal moves the table hands over. Save is the part poker lacks (a restart drops a hand in progress there): here the whole game is one append-only event log, so a save is the log so far, resuming is replaying it, and a mistaken move is undone by a new event and never by an edit. The hold-my-turn hook and the quiet lane are reused by pointing them at the new table's live signal, not copied.

**Where the size is, honestly.** The board, dice and money are small. The cards are the bulk (hundreds, each with its own effect), then the edge cases the rulebooks spend forty pages on. Their FAQ is a ready-made test set: every "I did this, what happens?" with its answer is one test, and `C:\poker-play\` already shows the test habit.

**First slice, the smallest thing that is a game.** One board, the base spaces, the two normal dice, money, buying, rent, jail, secret-bid auctions, a handful of Chance and Community Chest cards, three seats, a save and a resume. Then one piece at a time (second board, Pyramid Scheme, employees, global events, stocks), each with its tests written first from the FAQ.

**What I do not know.** Whether the picture files are good enough to build the page from as they are (I have seen filenames and sizes, not opened the images); how many files the folder holds (over 100; I stopped at the third page of the listing); whether a click-through table or a drag-and-drop board is right for Dad; how much thinking a twelve-hour game costs per AI seat (narrating helps the feel and costs tokens each turn); whether the poker table's `seat.py` shape fits a game with trading and auctions between turns, which poker does not have.

**Before anything is copied.** The assets are someone else's work, shared by link. Copying them to Dad's computer is a download, so it waits for his yes with the exact count and size; the copy lives in its own folder outside the repository, never in git, never pushed, and the repository carries only our own code.

**What would tell me I was wrong.** If the first slice cannot finish one evening's game among three seats without a human fixing the state by hand, or if the poker table's seat shape cannot carry a trade between turns, the engine is the wrong first thing and we start from the pictures instead.

Author: aria
