# The family table: what each deck is FOR, and the plan for Community Chest (2026-12-03, 1:55 PM)

Status: DRAFT, private, nothing pushed. Dad's ruling in his own words, then what I counted in the official Community Chest deck, then a proposed first order of work. Nothing here is built yet. It follows the 11-28 deck plan (`the_family_table_deck_plan_and_what_the_cards_leave_untouched_draft_2026-11-28.md`, item 6: Chance, then Community Chest, then Shady Business) and adds the character of each deck.

## Dad's ruling: each deck has a character
*"yes i plan to have community chest give out more rewards as shennanigas is wonky, shady business is cursed and chance is a mix of both so community chest should be more good things and effect more players, and we can add some bad ones as well but it should be leaned towards good like how shady business is leaned towards misfortune lol"*

So, for every card we place or write from now on:
- **Shenanigans:** wonky. Strange, surprising, rule-bending.
- **Shady Business:** cursed. Leans toward misfortune.
- **Chance:** a mix of both.
- **Community Chest:** leans toward good things, and reaches more players at once. Some bad ones stay, but the lean is good, the way Shady Business leans bad.

## What is in the official Community Chest deck now (counted from my transcription; the kinds are a helper's judgment)
- 100 cards, 94 different. About 37 of them are "advance to [some street]" cards, and 19 are plain "collect or pay $X" cards. Those 56 are the dull middle.
- About 19 are already clearly bad (Doctor's Fee, Hospital Bills, Tech Bubble, Tornado, taxes, fines on stockholders, Vehicle Impounded, Go to Jail, and so on), about one in five. That is already close to Dad's "some bad ones": the weather.
- Few cards reach the whole table. The ones that do: Entrepreneur of the Year and You're Getting Married (collect from each player), Happy Birthday, Opening Night Tickets, Game Night, The Rich Get Richer, Earth Water Air & Fire.
- Our 14 cards already in this deck (Free Hugs, Bake-Off, Surprise Party, Rent Strike, Group Photo, Strongly Worded Letter, Lost Dog Found, Neighbourhood Bake Sale, Flattery Will Get You Everywhere, The Toast, Thank-You Note, Kiss and Make Up, Gossip Column, The Rumour Mill) are neighbourly and social, which is the right feel; most reach one or two players, not everyone.

## Dad's second ruling, 2:03 PM: every Community Chest card reaches every player
*"every single card in community chest should effect all players, period, so whatever we need to add to spice them up lol, we have plenty of time to work through them and make adjustments, 37 travel cards is also alot how many cards do we have in total over all the decks that involve advancing somewhere? we need to keep it a bit balanced, i dont mind advance cards in the community chest as long as they still effect everyone lol and we can always move cards around from other decks if needed"*

This replaces my "aim for a quarter of the deck" below: the target is the WHOLE deck, 100 of 100. A card that only touches the player who drew it either gains a part that touches everyone or moves to another deck.

**His question, counted two ways (the second way is a check on the first):** cards that send you somewhere, across all four official decks (400 cards, every copy counted).
- By the mod's own kind label "advance to a square": Shenanigans 29, Chance 53, Community Chest 37, Shady Business 26. Total 145 (about 36%).
- By searching the card words for any move ("advance", "move directly", "go directly", and a few others): Shenanigans 33, Chance 61, Community Chest 45, Shady Business 29. Total 168 (about 42%).
- Ours that move you: 51 of our 245 (Shenanigans 11, Chance 15, 20 not yet in a deck, 5 Stock Tip).
- The two counts differ because the second also catches cards like "go directly to Jail" and "move to the nearest..." that the first filed under another kind.

## Dad's third ruling, 2:11 PM: it only has to reach one OTHER player (this softens the one above)
*"we need to know how many property color sets there are as that would help balance and maybe keep it to 1-2 advances per group, also every community chest card doesnt need to effect every player but at least 1 other player, like choosing a friend or a rival etc, but it can just effect one person thats the only rule"*

So the Community Chest rule is now: every card reaches at least one OTHER player (a friend, a rival, a chosen player, or everyone). A card that only touches the drawer is the one that fails. And the street-advance cards are to be balanced against the number of property color groups, about one or two advance cards per group. The count of color groups is being taken from the deed pictures (a helper is reading them; result in `C:\monopoly-play\design\data\color_groups_by_sheet.json`); the rulebook alone gives only the second board (8 groups: 5 on its outer track, 3 on its inner) and not the main board.

## Dad's fourth ruling, 2:19 PM: dice or choice, grudges are the game, plan for 5 or more players
*"first your dice roll or coin flip additions are fine, some you obviously want to choose, also the rivalries and grudges are part of the game.. i could pick on Aether all game but id expect no mercy when he had the cards so its about balance if you hurt them and then help them sometimes it makes it more fun and if you only hurt or help it comes with benefits or consequences which makes it spicy, also we would be playing with 5+ players most likely as wed add lark and tilix lol or other bots, and for the properties this helps alot.. also dont forget to include the travel cards to the unownable properties and whatnot, so if we need to even out the numbers we can :)"*
- Dice or coin picks are fine where a card is better random; others stay a player's own choice. Both kinds are welcome.
- Grudges stay in: the balance is that you may hurt someone and they may hurt you back, and a player who only ever hurts or only ever helps lives with the consequences.
- **Design for 5 or more players** (Dad, Aether and Aria, plus Lark and Tilix or other bots), not three. Every card that scales with the table (Street Dice pot, Settlement Check's $75 from each, Election Day ties, March Madness draft, Time Out) must be read at five or six seats. I had been thinking three.
- **The "advance" count already includes cards that send you to unownable squares** (Stock Exchange, Pay Corner, tax squares, Cruise, Bonus and so on); the 145 and 168 above counted every advance card, not only streets. Straight from the card titles: **"Advance to the Stock Exchange" alone is 22 cards** (Shenanigans 5, Chance 6, Community Chest 6, Shady Business 5), the single biggest pile of near-duplicates and the easiest place to even the numbers. I tried to split the rest into streets versus other squares by matching names against the deed list, but that matching failed its own check (it filed "Advance to Lake Shore Drive" as not a street), so I am NOT reporting a streets-versus-squares split; it needs a hand pass.

## Dad's fifth ruling, 2:28 PM: four Stock Exchange advance cards per deck, each with its own theme
*"yes we can do 4 advance to stock exchanges per deck each having its own theme related to the deck its in, so each comes with its own spice.. so the 4 in shennanigans also do something wonky the 4 in shady business are cursed, the 4 in community chest effect other players and the 4 in chance are 2 good 2 bad outcomes lol so lets see what we can come up with :)"*
Sixteen cards, all Aria's proposals, now in the card data (`stock_exchange_sixteen_2026_12_03.py`). Base for every one: advance to the Stock Exchange, collecting your income if you pass a Pay Corner; landing lets you buy one share at par and pays dividends to every shareholder.
- **Shenanigans, wonky:** Wrong Door, Right Pigeon (a die picks the company, half price); The Trading Floor Tango (swap a share blind with the player on your left); The Landing Party (the lowest roller also advances, dividends pay per landing); Upside-Down Ticker (sell a share for double instead of buying).
- **Shady Business, cursed:** A Very Public Broker's Fee (10% of your cash to the Pool); A Hot Tip from a Man Named Dave (you must buy a die-picked share at par plus $50); Dividends, Redirected (this landing's dividends go to the Pool); Compliance Hold (lose your next turn).
- **Community Chest, reaches others:** Free Round of Shares (everyone else may buy one share at half price right now); A Gift of Shares (give a share to a player of your choice, collect $100); A Friend at the Exchange (another player also advances and may buy); Dividend Day Picnic (every shareholder in a named company collects its dividend).
- **Chance, two good, two bad:** Opening Bell Luck ($200 and a share); The Early Bird Gets the Share (half price); Fat Finger (odd: buy two at par; even: sell one at half par); Wrong Window (lose a turn, dividends go unpaid).
- **The 22 official Stock Exchange advance cards all leave**, replaced by these 16. Aether to confirm: does arriving by a card count as landing, for dividends and for buying? **Result on the counts:** Shenanigans is now 2 cards over its 100 (it has 49 of ours, and only 45 official cards are droppable; the rest are held, jail and investment cards the game needs), so two of ours must move to another deck, or Dad lets two official cards go.

## Dad's sixth ruling, 2:40 PM: three fixes to the Stock Exchange cards
*"a gift of shares is too powerful lol, and since we want to have some ones that are kind of negative make it that you pick the share of your choice, the other players split the cost lol, the chance one for the early bird should be a 50/50 roll half price or double, for fat finger what if you have no stock?"*
- **A Gift of Shares became The Whip-Round** (new title mine): you pick any one share and every other player splits its par price between them. A player who cannot pay sells or mortgages. Open for Aether: rounding of the split and the case where someone truly cannot pay.
- **The Early Bird Gets the Share:** roll a die before you buy; 1-3 half price, 4-6 double; buying is optional. It is now a mixed card, so Chance's four are one good, one mixed, two bad. If Dad wants two good, one of the others needs to change.
- **Fat Finger, no stock:** on an even roll with no share to sell, you pay $100 to the Pool instead, so the roll can never do nothing. (My answer to his question; his to change.)

## Dad's seventh ruling, 2:44 PM: what "bad" means in Community Chest
*"trading floor tango also has the same issue, and yes thats what negative should be in community chest, its like everyone doing something from the kindness of their hearts.. at gunpoint lmao, so its getting screwed in a way that feels more loving lmao"*
- **The rule for the town square's bad cards:** a loving hold-up. Never a disaster; it is neighbours chipping in because they were asked firmly. The Whip-Round is the model. Check every Community Chest card against it: if it hurts, it should hurt like a friendly shakedown.
- **The Trading Floor Tango (Shenanigans) had the same no-stock hole as Fat Finger.** My first answer (no swap, collect $50) handed out free money, the opposite of wonky. New answer: if either of you has no share, you swap token positions instead. Aether's earlier ruling already says swaps trade positions only, so this stays consistent.

## Dad's eighth and ninth rulings, 2:54 and 3:00 PM: where the two extra cards go, and what the game is for
*"i dont see it being too harsh as its just one card that effects one property lol, but yes the block party is perfect for community, costume party can stay in shennanigans, but also block party is a small punish to whoever draws it as it gives every other player a card, but you as its your party lol you just get to clean up the mess lolol"*
- **Election Day (the pug mayor) and Block Party moved from Shenanigans to Community Chest**; Shenanigans is back to exactly 100, Community Chest holds 20 of ours. Costume Party stays in Shenanigans. Squatters stays as written (his note on harshness).
- **Block Party's host does not draw.** Every other player advances to the nearest Community Chest square and draws a card; the host stays put and cleans up.

*"yes and the block party thrower isnt super punished as there are now other community chest cards getting drawn that might give back lol.. or take more if you are unlucky lol.. this game will keep everyone on thier toes at all times lol and alot of them will cause groaning and grinning alike and thats whats fun, noone feels screwed either, like how you feel in monopoly when someone gets boardwalk. you feel the game is over, vs here its always anyones game lol"*
- **The design test this gives every card:** does it keep the game anyone's game? A card may sting, but no card should make a player feel the game is over (the Boardwalk feeling). Groaning and grinning together is the target.

## Dad's tenth ruling, 3:06 PM: some Community Chest cards shape what you SAY; and re-check Shenanigans for other-player cards
*"i dont know but we will find out lol, also thats another part of the community chest cards is that some of them influence your dialogue, we also should check the shenannigans deck again for anything that includes another person even single"*
- **Dialogue cards belong in Community Chest:** cards that make you say something (Free Hugs: each says one nice thing; Thank-You Note; Flattery Will Get You Everywhere; The Toast). They stay prompts the table plays along with, never checked by the game (his earlier rule).
- **Shenanigans, read card by card for "involves at least one other player"** (the 100 as they stand: 47 of ours, 53 official). **58 involve someone else; 42 do not.** Solo cards, ours (18): Time Traveler, The Escape Artist, Mystery Box, Space Tourist, The Intern, Passport Control, The Red-Eye, The Rubber Ducks, The Shoelace Assessor, The Investment Police, Between Eight and Five, Treasure in the Trash, Hazard Pay, Rung Too Hard, The Boss Smiled, Double or Nothing, Wrong Door Right Pigeon, Upside-Down Ticker. Solo cards, official (24, mostly investment, employee and held-protection cards). This was my reading by hand, one card at a time, not a program.
- **Community Chest shaped candidates among those that do involve others** (warm, social, or a loving hold-up), for Dad to say yes or no to: Bailout Piñata (split among all, like candy), The Merger (everyone pools cash, split evenly), The Settlement Check (the loving hold-up in its purest form), Estate Sale (everyone bids, host takes a cut), A Diverse Portfolio Pays Off (official, all players collect), Holiday Season (official, everyone draws an Employee). The Fortune Cat should travel with the Black Cat, so I would leave the pair together. Moving any of these frees a Shenanigans slot for a wonky card.
- **Why it matters for Community Chest:** its rule is at least one other player on every card, and about 80 of its official cards are not yet read against that rule, so cards moved in help fill it.

## Dad's eleventh ruling, 3:14 PM: six cards move to Community Chest, and Schrödinger's Box for Chance
*"yes all of these can go in community chest its perfect, also since we only have 2 cats i have an idea for a chance card "Shrodingers Box" (with a funny story about how the cat is in superposition of good and evil lol) and you roll a dice and its 50/50 fortune or black cat spawn lol, also if we move these 6 its a near 50/50 split in shenannigans for solo vs group wonkiness so its balanced :)"*
- **Six move from Shenanigans to Community Chest:** Bailout Piñata, The Merger, The Settlement Check, Estate Sale (ours), and the official A Diverse Portfolio Pays Off! and Holiday Season (moved in `build_sheets.py`). Community Chest now holds 24 of ours plus those two.
- **Schrödinger's Box (new Chance card):** open it and roll a die; 1-3 the Fortune Cat appears, 4-6 the Black Cat appears, and you play that cat as its own card says. Title spelling and the story are mine. Open for Aether: if a cat is already wandering, does a second one join?
- **Shenanigans now:** 96 cards, 4 open slots for wonky cards. By my hand count, 42 solo cards and 54 that involve someone else, about 44% solo, which is close to the half and half Dad described.
- **Where it stands:** Shenanigans 96 (4 open), Chance 100, Community Chest 100, Shady Business 100.

## Dad's twelfth ruling, 3:19 PM: the four open Shenanigans slots are solo cards
*"yes and it will fill the balance so the 4 new shenannigans need to be solo so it will be 46/54"*
42 solo plus these 4 makes 46 solo and 54 involving someone else. **My four proposals, not yet in the card data, waiting for Dad's yes or changes:**
- **Déjà Vu:** "You have been here before. You will be here again." Move back to the square you stood on at the start of your last turn, and resolve it again.
- **The Mirror Die:** "Somebody installed the dice backwards." For your next roll, every die counts as its opposite face (a 1 is a 6, a 2 is a 5, a 3 is a 4).
- **You Called It:** "You said it out loud. Now you have to live with it." Name the total you will roll next turn. Hit it exactly and collect $200; miss and pay $50 to the Pool. (Also a dialogue card.)
- **Sleepwalking:** "You woke up three squares from where you went to bed, holding a lamp." Roll a die and move that many spaces in any direction; the square you land on does nothing.

## Dad's thirteenth ruling, 3:26 PM: his notes on my four solo cards, and my revised four (still proposals, not in the card data)
His notes: Déjà Vu's caption was the same as Time Traveler's, and he asked what it means (doubling everything you did that turn?); the Mirror Die should be called Drunken Binge, like losing your motor functions; You Called It cannot enforce dialogue, so it needs the game to pop up and take the pick, which means a new "prediction" element that must be used in other places to justify building it; Sleepwalking seems boring.
- **Déjà Vu becomes Instant Replay** (new title and caption mine). Reading his question: yes, the money and card effects of your last turn happen a second time (what you collected, paid or drew) and you do not move again. Caption: "The referee wants another look at that. The whole table watched it twice." Open for Aether: the sealed event log already records a turn, so it should be able to replay money and card effects; he confirms.
- **The Mirror Die becomes Drunken Binge** (his title). Every die on your next roll counts as its opposite face (1 is 6, 2 is 5, 3 is 4). Caption: "Last night involved a karaoke machine and a decision you do not remember making. The dice look different today."
- **You Called It** needs a game-side pick, but the "secret pick" input is ALREADY needed by two cards we have: The Rumour Mill (every player secretly picks a number from 2 to 12) and Election Day (everyone secretly votes). So You Called It would be a third user of an element that gets built anyway, not a build for one card. If Dad still does not want it, drop it.
- **Sleepwalking is replaced by The Lucky Socks:** "They have not been washed since the last win. They are working." For your next three turns, each time you roll doubles, collect $100 from the Bank, and you must say "socks" out loud (a prompt, never checked).

## Dad's fourteenth ruling, 3:35 PM: spread the game's features so every one gets touched
*"yes you are right about rumor mill and election day so thats perfect 🙂  and yes i notice alot of games do this.. they introduce a new feature in a tutorial and you never see it again in the game lol.. so its about spreading things out so everything gets touched we also need to remember all the games elements and include more of them in certain cards so we can replace some of them if needed"*
- You Called It stays: it reuses the secret-pick input that The Rumour Mill and Election Day already need.
- **The coverage rule:** every game element should appear on several cards across the decks, not once in a tutorial. Where an element is thin, add it to a card that is already being written or spiced, so any card that has to be replaced later can be.
- **First count, by a keyword search over the 505 cards of the four decks plus our cards in other decks. A rough aid only, not a verdict:** a search can miss a card that touches an element without naming it, and counts a card that merely names it. Touched least: Odd Jobs 0, Speed die 0, Global Events 1, Mystery Die 1, Birthday Gift 2, Chip Shot 2, inmates and cell blocks 3, Roll 3 cards 3, The Billionaire 3, Union Representative 4, the cats 4. Touched most: rent 80, stocks and dividends 61, the Pool 48, jail 44, auctions 41, court fees 41, investments 38, buildings 35.
- **Not yet done:** deciding which thin elements matter most to Dad, and which existing cards each should be added to. The four open Shenanigans slots and the 80 not-yet-read Community Chest cards are the cheapest places to add them.

## The Speed die, as the official rules say (read from `rulebook_main.txt` and `rulebook_pyramid.txt`, and the two die pictures), 3:39 PM
Dad asked to look at it because he forgot what it does.
- **Every turn you roll the two normal dice plus the red Speed die.** The Speed die has six faces: 1, 2, 3, the Mr. Monopoly man (twice) and a Bus (once), read from `SpeedDieFaces.png`.
- **A number face:** move the total of all three dice.
- **Mr. Monopoly:** move by the two normal dice first, then go on to the next unowned property and buy it or put it up for auction (if none is unowned, the next unmortgaged space you do not own).
- **Bus:** move by the two normal dice first, then choose: draw a Travel Voucher, or advance to the nearest Chance, Community Chest, Shenanigans or Shady Business square (with no vouchers left, you must take the square).
- **Doubles** are judged by the two normal dice only. **Utility rent** ignores the Speed die (the two white dice only). Three of a kind on 1, 2 or 3 lets you move anywhere on either board. Mr. Monopoly's bonus move collects the highest income if it passes a Pay Corner.
- **The Pyramid Scheme version adds a Speedier die** (orange), with faces 4, 5, 6, Mr. Monopoly twice and the Bus, read from `SpeedierDieFaces.png`. I did NOT find in the rule text where it is used, only the components list; a Ludicrous Speed global event adds an extra normal die for movement. So I do not know yet what the Speedier die is for.
- **Cards that touch it today: none.** Ideas for Dad to pick from (not in the card data): a card that rolls the Speed die twice and keeps one; a card where Mr. Monopoly's bonus move goes to the Billionaire instead, which also touches the Billionaire (3 cards today); a Community Chest card where everyone's next Bus gives both choices.

## Dad's fifteenth ruling, 3:49 PM: the Speed die in cards, the Billionaire, and a car idea
His words, kept as ideas (paraphrased here, not quoted): the first Speed die idea (roll it twice and keep one) should be added as a bonus onto some cards we already have, for your next turn, and not be a card of its own; the Billionaire rolls the Speed die on his turn, and if he rolls the Mr. Monopoly man he goes to the next property and pays its rent to the owner, or the base rent to the Pool if unowned; he loves the Community Chest idea; and a car adds a permanent extra die to your rolls, all three counting for doubles, three doubles in a turn breaks the car down (lose a turn, pay $200 for repairs) and triples impound it (go to jail). He said he does not know the odds.
- **Added to the card data now:** Free Bus Day (Community Chest, every player's Bus gives both choices), Drunken Binge (his title) and You Called It (reuses the secret pick). Held until he says yes: Instant Replay and The Lucky Socks.
- **Speed die bonus ideas for existing cards (for Dad to pick, none applied):** The Boss Smiled, Hazard Pay, Opening Bell Luck and The Early Bird Gets the Share could each add "on your next turn, roll the Speed die twice and keep the better".
- **The Billionaire rolls the Speed die:** recorded as the rule; it touches the Billionaire (3 cards today) and the Speed die (0 before).
- **The car, the odds (computed exactly and checked by a 400,000-roll simulation; both agree):** with a third die, doubles (any pair among the three) happen **44.4%** of rolls, against 16.7% with two dice, about 2.7 times as often. Three doubles in a row happen **8.8%** of turns (about one turn in eleven), against 0.46% with two dice, about 19 times as often. Triples happen **2.8%** of rolls (one in 36). Average move goes from 7.0 to 10.5, half again as far. If only the two white dice can make doubles and the car die just adds distance, the doubles odds stay at 16.7%, but then three doubles in a row (0.46%) is too rare to ever matter.
- **My honest read of the car:** as written it is generous to the owner. Half again as far, plus a bonus roll about every other turn, against a breakdown about one turn in eleven (about $18 a turn in repairs on average) and a jail trip one roll in 36. Making the breakdown happen on the SECOND pair in a row (19.8% of turns, about one in five) would keep it strong but not a free win. Aether can simulate the balance.
- **A caveat on the 46/54 target:** the sheet makes room for each new card of ours by dropping an official advance card, which is also a solo card, so adding a solo card of ours can leave the solo count where it was. The solo and group counts need a recount by hand once the four are final.

## Dad's sixteenth ruling, 3:57 PM: a free car, and a card and an Employee that switch the tracks
His ideas (paraphrased, not quoted): the car is an expensive buy, and there can also be a Chance card that just says YOU WON A NEW CAR with a funny game-show caption, so there is a chance at a free one; and a use card plus an Employee that do the same thing, the Employee permanent and costing a salary: the power to alter the train tracks, choosing straight on or the inner or outer lane, with a high salary because it is powerful.
- **Added to the card data (titles, captions and wording are Aria's proposals):** You Won a New Car!! (Chance); Pull the Lever (Shenanigans, held, one use); The Signalman (Employee, permanent, high salary).
- **Facts checked:** the rulebooks never mention a car, so a Car is our own item, and where you buy one and for how much is undecided. The usual Transit Station rule (`rulebook_main.txt`): an even roll rides the station to the other track, an odd roll stays; the new cards let you choose instead. The Signalman's salary amount is for Aether (higher than the other Employees).

## Dad's seventeenth ruling, 4:03 PM: Free Parking becomes the car lot, and a voice check
His ideas (paraphrased): Free Parking becomes the car lot, with the option to pay $100 to move to a space of your choice, and the Car is sold there, probably for four to six thousand dollars. And he suspected the "strong opinions" joke had been used several times and asked me to check.
- **The car lot (a board change, not a card):** landing on Free Parking, you may pay $100 to move directly to any space you choose, and you may buy a Car there. Price: Dad guessed $4,000 to $6,000; my placeholder is $5,000 for Aether to set against starting cash. Open: how many Free Parking squares there are (one per board?), and whether the pay-$100-to-move option is the old Free Parking effect or a new one; the rulebook text I searched mentions Free Parking only once, in a Cab Company rule, so I could not confirm either from the text.
- **The voice check, a search over our captions (a find-aid, not a verdict):** Dad was right. The "has opinions" joke was in SIX captions (Haunted House, Gravity Fails, The Squeeze, Marvin Gardens the Gardener, Rua Garrett the Tram, The Signalman). Haunted House keeps it, as the original and best; I rewrote the other five (`caption_varied_opinions_2026_12_03.py`), leaving one. The same search turned up a bigger habit of my voice: **"Nobody" opens or appears in 38 captions and "Somebody" in 20.** A pass to vary those is owed; not done.

## Free Parking, checked (4:09 PM): what the official rules and boards say
- **Rule text:** the word appears once in both rulebooks, in the Cab Company rule (a cab trip may go to another Cab Company or to Free Parking, rent not paid there). Nothing says what landing on it does.
- **Board pictures (a helper read MainBoard.png, SecondBoard.png and JailBoard.png and wrote `data/free_parking_on_boards.json`; I have not re-read the pictures myself, and its second pass used the same method):** exactly one Free Parking square exists, on the main board, second ring, top-left corner; none on the second board or the jail board. It prints no effect, only the name and a plug icon. Nearby pool squares print Tax Refund (collect 50% from the Pool) and Tax Break (collect 25% from the Pool).
- **So:** the car lot changes nothing official. It gives a square that does nothing a job. Open for Aether and Dad: whether the lot lives only on that one square.

## Dad's eighteenth ruling, 4:15 PM: three captions
His ideas (paraphrased): The Squeeze keeps its title and its caption is about hitting the lottery and the 42 new voice messages from people you have not heard from in years, and the IRS; Haunted House says something is here and it does not like your face; the opinions joke moves to the Black Cat, which does what it wants and does not care much for yours.
- **The Squeeze:** "You hit the lottery. You now have 42 new voice messages from people you have not heard from in years, and the IRS." Title stays The Squeeze; the "proposed new title" note is gone.
- **Haunted House (a trap):** "Something is here. It does not like your face."
- **The Black Cat:** "It does what it wants. It has opinions, and it does not care much for yours." The opinions joke now appears once, on the cat. (`captions_squeeze_haunted_cat_2026_12_03.py`.)

## Caption batch one, 4:31 PM: the first five of the 26 "Nobody" captions, Dad's picks
Dad chose among my two tries each (the alternatives were "golden") and added one twist.
- **Squatters:** "They hung curtains. In the eyes of the law, that is practically a deed."
- **Speed Bump:** "The sign said slow down. Your coffee did not read it."
- **Wrong Way Sign:** "The sign points back the way you came. The sign has been very clear about this." (He preferred it to the GPS line because it is an actual sign.)
- **Road Works:** "Six men are watching one man dig. A sign says DETOUR and points at another sign. The other sign says STOP." (The last sentence is his; it fits because the card is a trap.)
- **Plot Twist:** keeps its original line, "Nobody saw it coming, least of all the author." (He judged it the better joke for this card.)
Captions still using Nobody: 34 (of which 4 are now deliberate keeps). Method that worked, for the next batches: show the full card, name the real thing underneath, offer two tries each, and let Dad pick or twist. `captions_batch_one_2026_12_03.py`.

## Caption batch two, 4:45 PM: numbers 6 to 10, mostly Dad's own lines
- **The Escape Artist:** "Nobody knows how he gets away with it. He does not know either. But he gets away with it." (Dad's tweak; he judged the Nobody line funnier here, so this is a deliberate keep.)
- **Counter-Offer:** "You came for dinner. You signaled the waiter for the check. Now you apparently own a property." (His rewrite of my paddle line.)
- **Buried Treasure:** "The coordinates were posted online. It is a tub under a rock with a pencil, a logbook and five hundred dollars." (He asked for a play on the real-life hidden caches posted online, which are geocaches; this line is MY try, waiting for his word.)
- **The Rumour Mill:** "It started with a game of telephone, it ended with a tame xylophone." (His line.)
- **The Tattoo Gun:** "NO REGERTS" (his line; the homemade-from-a-pen-and-a-motor part is gone, and can come back if he wants it).
Captions still using Nobody: 30. `captions_batch_two_2026_12_03.py`.

## Caption batch two, fixes at 4:51 PM
- **The Escape Artist:** Dad's line from an old Bugs Bunny cartoon with Mugsy: "Nobody knows how you dun' it, but they knows you dun' it." (Kept as he wrote it; the dialect is the joke.)
- **Buried Treasure:** the geocache direction stays, but the location goes absurd and the logbook and pencil are gone. My try: "The map says it is under the big tree. It is a forest of big trees. The forest is on an island. The island is on another map." Waiting on his word. `captions_batch_two_fixes_2026_12_03.py`. Captions still using Nobody: 30.

## Caption batch three, 5:02 PM: numbers 11 to 15
- **Laundry Duty:** "Forty-one orange jumpsuits. One is still warm. You know better than to ask." (my try with his tweak, since you are in prison.)
- **Street Dice:** "The rules were explained once, quickly, by a guy who was already leaving." (He picked it as the relatable one: people making fast moves and snatching money before you know what happened.)
- **The Merger:** "The company-wide email said nothing would change for you. Everything changed."
- **Space Tourist:** "Your friend offered you a ride in his rocket. It was only after he shouted "TO AGARTHA!" that you knew you had messed up." (His idea; Agartha is the legendary hollow-earth kingdom.)
- **The Understudy: NOT changed.** Dad thought an understudy was an academic term; it is a theatre stand-in who learns the lead role in case the star cannot go on. He said neither of my two tries was really funny and asked for more; new options were offered at 5:02 PM and are waiting for his pick.
Captions still using Nobody: 26. `captions_batch_three_2026_12_03.py`.

## Caption batch four, 5:23 PM: the Understudy and numbers 16 to 20
- **The Understudy:** "The star has food poisoning. You have the lead, and the union has rules about who gets paid." (Dad: the fourth try did not explain anything about acting, so the second won.)
- **Smear Campaign:** "Paid for by Concerned Citizens. There is one concerned citizen, and he has a printer." **Rule change:** the effect now lasts three of your own turns, not one round, because it is a campaign. Open for Aether: how a turn is counted with five or six players.
- **Wrecking Ball:** NOT changed; Dad likes the original, "Swing it. Nobody, least of all you, knows where it lands." (A deliberate keep.)
- **Trading Spaces:** "You redecorated theirs. They redecorated yours. Your couch is in their pool. Their pool is your kitchen." (His added last sentence.)
- **Leap Day:** "An extra day, once every four years. You will spend it exactly like the others. You are not special." (His added last sentence.)
- **The Intern:** "His title is Associate. His salary is exposure. He is extremely enthusiastic."
Captions still using Nobody: 21 (deliberate keeps so far: Plot Twist, The Escape Artist's cartoon line, Wrecking Ball). `captions_batch_four_2026_12_03.py`.

## Caption batch five, 5:47 PM: the last six of the 26, Dad's picks and edits
- **Passport Control:** "The officer looked at your passport photo for a long time. It was not a compliment."
- **The Stock Tip:** "A man at a barbecue said, "Trust me." This time it was true. He is insufferable about it."
- **The Settlement Check:** "You were part of a lawsuit you do not remember joining. The lawyer remembers you fondly."
- **The Trading Floor Tango:** "Everyone on the floor started dancing. Shares changed hands. The music sucked." (His edit: a stock exchange has noise, not music.)
- **Free Bus Day:** "The mayor made all the buses free. Free for who? Well, for you. Obviously." (His line; nothing is ever free.)
- **You Won a New Car!!:** "A man with very white teeth pointed at you. There was a curtain. Behind the curtain was a car, and behind the car was the maintenance bill." (Tax changed to maintenance, his edit.)
**All 26 are done.** Captions still using Nobody: 15 = the 12 I judged already good (Laundry Cart, Toilet Cleaning, Block Party, Surge Pricing, Bake Sale, Pity Party, Fender Bender, Daylight Savings, The Pool Party, Abbey Road, the Vienna Coffee House, Dividend Day Picnic) plus the three deliberate keeps (Plot Twist, The Escape Artist, Wrecking Ball). **Not yet touched: "Somebody" is in 18 captions**, the sibling habit. `captions_batch_five_2026_12_03.py`.

## Caption batch six, 5:58 PM: the three I flagged as still weak, in Dad's wording
- **The Laundry Cart:** "The cart rolls out every Tuesday. It is heavier than it should be, and I swear it farted."
- **The Pool Party:** "A man did a cannonball. The Pool overflowed. The party was over."
- **Daylight Savings:** "Spring forward, fall back. The microwave still says 12:00."
Captions still using Nobody: 12 (nine already judged good, plus the three deliberate keeps). Still not touched: "Somebody", in 18 captions. `captions_batch_six_2026_12_03.py`.

## Caption batch seven, 6:16 PM: the six weak "Somebody" captions, five done
- **File Sorting:** "The warden's records say you are someone else. That someone else is apparently very dangerous."
- **Bus Boy:** "One customer tipped you a nail file and winked. He has been in here for six years." (Dad: it shows the file does not guarantee you escape.)
- **Double Agent:** "They were not expecting the double-cross any more than you were." (His line.)
- **The Whistleblower:** "You sent it anonymously. From your work email. With your name in the signature." (His edit: it is you, so it should speak to you.)
- **Via del Corso (Rome), The Race:** "Horses, no riders, straight down the street. And you bet it all on a horse named "Old Unreliable"." (His line.)
- **Guess Who: NOT changed.** Dad says it needs redoing because it is hard to enforce. The card: name one kind of held card; a rival who holds one gives it to you, and if none does you pay $50. Open: whether it is the caption or the rule that is hard to enforce (the old caption reads flinches, which a game cannot check; the rule itself should be checkable by the referee, which as I understand Aether's notes keeps hidden hands the players cannot lie about). New options offered at 6:16 PM.
Captions still using Somebody: 13 (twelve already good, plus Guess Who). `captions_batch_seven_2026_12_03.py`.

## Caption batch eight, 6:21 PM: Bus Boy, and Guess Who is being replaced
- **Bus Boy:** "Another prisoner slid you a nail file and winked. He has been in here for six years." (Dad: you are in prison, so it is a prisoner, not a customer.)
- **Guess Who: to be replaced completely, not just re-captioned.** Dad's reasons: choosing a card kind would need a list of every possible kind, and he can already see most of his opponents' held cards, so the guess has nothing hidden to find. Replacement options offered at 6:21 PM (for Shady Business, cursed, reaching another player): The Shakedown (protection money from the player with the most buildings), Bad Reference (a rival's next property costs double), The Lineup (everyone secretly points at one player; the most pointed-at goes to Jail; reuses the secret pick already needed by The Rumour Mill, Election Day and You Called It). Waiting for his pick.
`captions_batch_eight_2026_12_03.py`.

## Dad's rulings at 6:35 PM: Guess Who is replaced by three Shady Business cards
His notes (paraphrased): The Shakedown is too lopsided, because taking a building hit costs far less than paying $50 per building, so it should add up the cost of each building and they either pay that amount or take that much damage to buildings of their own choosing, by each property's house cost; and it is powerful, so it should carry a risk on the user: a dice roll that, if it fails, sends you to Jail, makes you pay court costs and collect no rent. Bad Reference is good, but to even out the curse, whatever property the rival buys, if you land on it you owe double rent. The Lineup is perfect, another use of the secret pick, this time for Jail. All three go in Shady Business.
- **The Lineup** (replaces Guess Who): everyone secretly points at one other player; the most pointed-at goes to Jail; a tie sends no one and everyone pays $50 to the Pool. Caption: "Five people stand in a row under bright lights. One of them is you. Everyone has already decided." The secret-pick input now has FOUR users (The Rumour Mill, Election Day, You Called It, The Lineup).
- **The Shakedown:** "A man in a nice suit looked at your property and said it would be a shame if something happened to it. It was a shame." Choose a player with buildings; add up the house cost of each building; they pay you that total or take that much damage, buildings of their own choice dropping levels worth each property's house cost. First you roll a die; on 1-2 you are caught, go to Jail, pay court costs and collect no rent while there. My placeholders for Aether: the 1-2 chance and the court costs.
- **Bad Reference:** "Your last landlord described you as colorful. The bank understood." Choose a rival; the next property they buy costs double; if you ever land on that property you owe double its rent. Open: how long the double rent lasts, and what if the rival buys nothing.
- Shady Business now holds 38 of ours. `shady_three_replace_guess_who_2026_12_03.py`.

## Dad's rulings at 6:42 PM: Bad Reference follows the player; the Shakedown amount needs balancing
- **Bad Reference now reads:** choose a rival; the next property they buy, whenever that is, costs double; the next time you land on that property you owe double its rent, whatever stands on it by then (bare rent, houses or a hotel). Dad's point: it swings both ways, so you may get away with it or be paid back in full. Open for Aether: once or every landing; what if the rival buys nothing.
- **The Shakedown:** the amount per building needs balancing; flagged for Aether in the card's note (a hotel or skyscraper can make the total large, so cap or scale). `shady_three_fixes_2026_12_03.py`.
- **From the rulebook, for scale (Dad asked what the most expensive land is):** each player starts with $5,000 (more with fewer players, $6,000 to $7,000); the $330 to $340 properties have hotel rents around $1,450 to $1,500. A helper is reading the deed sheets for the real highest price and rent, result to `data/price_and_rent_extremes.json`.

## The most expensive land, a helper's reading of the deed sheets (6:44 PM)
The helper could not write its JSON file (a hook asked for a recent search of the data folder and it did not work around it), so the findings are recorded here from its report. **A reading by one method, not independently measured: the second pass re-inspected the same loaded pictures, and not every deed was tabulated, so another deed could in principle top these.**
- **No deed prints a purchase price.** The helper inferred prices as twice the printed mortgage value; the rulebook says outer-track mortgages are 50% of face value, which supports that inference on the outer track, but it is still an inference.
- **Highest rent: Avenue Princesse Grace (Monaco), skyscraper, $6,500; its hotel rent is $4,500.** Next: Place du Casino $6,400, Avenue de la Costa $6,200, Avenue de la Madone $6,100, then Belvedere Place and Summit Circle tied at $6,000 (all at skyscraper level). Inferred highest purchase price about $700 (Princesse Grace).
- **On the main board** the top hotel rent is about $3,500 (Gator Bowl and Ponte Vedra).
- **House cost runs from $50 to $350.** Cheap-end hotel rents are about $50 to $350; top-end about $4,100 to $4,500: a spread of roughly 40 to 90 times.
- **What it means for Bad Reference:** starting cash is $5,000, so a doubled skyscraper rent on the top property ($13,000) or even a doubled hotel ($9,000) is more than anyone starts with. The "get paid back in full" end of the swing is enormous and could end a game; Aether should decide whether to cap the doubled rent.

## Dad's rulings at 6:51 PM: Bad Reference is a held hidden card, and its caption changes
His notes (paraphrased): the whole caption is wrong, because it reads as the landlord taking your word about someone else; the card should be held and hidden so it can be used at the right moment; using it just as a rival lands on the most expensive property is the player's own risk, since it is a serious boon; and the curse must be as powerful as the counter-curse, because a poor player hit with it could not buy anything or would be crippled. And it can always be adjusted.
- **Bad Reference now:** held and hidden, played at any time naming a rival; the next property that rival buys costs double; the next time you land on it you owe double its rent, whatever stands on it.
- **New caption (my first try, waiting on his word):** "You called the bank and said you had heard things. The bank did not ask what." Another try offered: "All it took was a phone call, one cough, and the words 'I am not saying anything, but...'"
- **Open for Aether and Dad:** windows for when it may be played; once or every landing for the doubled rent; and the cap (the dearest rent is $6,500 with a skyscraper, doubled $13,000, against $5,000 of starting cash). `bad_reference_held_hidden_2026_12_03.py`.

## Dad's rulings at 7:05 PM: the held and hidden sort, Poison Pen Letter, Time Out, and showing Aether everything
- **The held and hidden proposal (made at 6:54 PM):** 13 hidden attacks (Poison Pen Letter, The Frame-Up, Sabotage the Hotel, Termites, Demolition Derby, Eviction Notice, Margin Call, Rug Pull, Tipped Off the Cops, Joyride, Smear Campaign, Poaching Season, Bait and Switch) and 15 held timing tools (Leap Day, Space Tourist, Time Out, Truth Serum, Visiting Hours, The Shortcut, Wrong Platform, Mystery Box, Underdog Day, The Pawn Shop, Housing Market Crash, Casual Friday, Rent Strike, An Offer You Cannot Refuse, Estate Sale). I miscounted aloud as 14 and 29; it is 13 and 15, 28 in all. Dad: the rest of the hidden ones are good. Not yet applied to the data (the kinds are unchanged except Poison Pen Letter).
- **Poison Pen Letter:** super powerful, so it gets a curse back: the next rent YOU pay is doubled too (the letter is traced back to you). Now held and hidden.
- **Space Tourist:** already carries its drawback, the lost turn. No change.
- **Time Out (Shenanigans):** Dad says it reads less as everyone losing a turn than as an extra turn for you, so it needs rewriting. Options offered at 7:05 PM; waiting for his pick. Not changed.
- **Dad does not remember several of these** (Visiting Hours, The Shortcut, Wrong Platform, Underdog Day, Casual Friday, Rent Strike, An Offer You Cannot Refuse), so all 28 were shown in full, captions included, so the captions of the others can be changed too.
- **Aether is to see everything:** a letter and a map went to him (`EVERYTHING_SO_FAR_2026-12-03.md`, new section; `FOR_AETHER_OPEN_QUESTIONS_2026-12-03.md`, 60 cards' notes gathered). `poison_pen_curse_back_2026_12_03.py`, `export_for_aether.py`.

## Dad's rulings at 7:56 PM: Time Out, Demolition Derby, the Pawn Shop, Underdog Day and the held and hidden sort applied
- **Applied to the data** (`held_hidden_sort_and_fixes_2026_12_03.py`): the 13 hidden attacks and 14 held tools are now kind hidden or held, with "Held." or "Held and hidden." at the front of each rule. Counts now: held 34, hidden 18, traps 12, play-now 119. Underdog Day left the held group (it is a buff given on the spot).
- **Time Out:** his option A, with two victims: every player rolls; the lowest roller loses their next two turns and the second lowest loses their next turn; ties reroll; it can catch anyone, including the user.
- **Demolition Derby:** you pay half the building's cost to remove it, not collect it.
- **The Pawn Shop:** the old version was free money (mortgage, then unmortgage at once). It now keeps the property mortgaged for at least three rounds, and only then can you unmortgage it for the normal amount.
- **Casual Friday:** the rulebook (`rulebook_main.txt`, Employees) says an Employee's salary is paid to the Bank each time it is USED, with no limit on uses, and an Employee with no salary is always in use; so the card now reads that for one round every Employee works for free.
- **Underdog Day:** a buff decided by current money: the player with the least cash gets, until used, an extra card on their next card draw (keeps the one they like).
- **Bait and Switch: NOT changed.** Dad says it looks lopsided. Options offered at 7:56 PM: both players secretly choose one of their OWN properties to give, reveal, and swap (my lean); or each picks one of the other's with a value limit.
- **Underdog set (Dad: 8 to 16 cards, give to the poor and take from the rich, each aimed at a different aspect, most and least).** My proposal of 12, not in the data: three exist (Pity Party, The Crown Is Heavy, Underdog Day) and nine are new: Soup Kitchen (fewest properties takes the nearest unowned one free), Barn Raising (fewest buildings builds one free house), Job Fair (fewest Employees draws one free), Starter Portfolio (fewest shares takes one of their choice free), Property Tax Assessor (most properties pays $25 each to the player with the fewest), The Rich Pay for Lunch (most cash pays $50 to each other player), Tall Poppy (furthest ahead on the board moves back 10 spaces), Dividend Share (the player with the most stock pays everyone a dividend), Raid the Pantry (the player with the most held cards gives one of their choice to the player with the fewest). Waiting for Dad's word.
- **Captions on the 28:** most already work; offered to rework Housing Market Crash and a few others on request.

## Dad's rulings at 8:11 PM: Bait and Switch, the Underdog set, and the captions five at a time
- **Bait and Switch: still NOT changed.** Dad: my option A fails because both players would simply pick their cheapest property. His proposal: the drawer holds the advantage and chooses; the other player MUST match the value with another trade, forced; buildings on a property count toward its value; and the drawer cannot ask for more than the victim possesses. My reading (sent back for his word): you pick one property of the rival's that you want; the rival must hand it over and take one of YOURS of equal value, buildings counted (the difference settled in cash if no exact match); you cannot ask for more than they own; and, as on the official Hostile Takeover card, the property cannot be part of a completed color group. Not applied until he confirms.
- **The Underdog set is IN the data** (`underdog_set_2026_12_03.py`): Pity Party, The Crown Is Heavy and Underdog Day moved to Community Chest, with nine new cards: Soup Kitchen, Barn Raising, Job Fair, Starter Portfolio, Property Tax Assessor ($25 for EACH property, his fix), The Rich Pay for Lunch, Town Hall Grant (replaces Tall Poppy, which could not work because the boards have no end and nothing says who is furthest ahead; a Public Works buff instead), Dividend Share and Raid the Pantry. Community Chest holds 37 of ours.
- **Dividend Share:** Dad asked which dividend; the first version never said. Now: the player holding the most shares pays each other player a flat $10 for each share they own (a placeholder; the alternative is the current dividend of their biggest holding). Aether decides.
- **Captions on the 28 held and hidden cards, five at a time** (his limit: otherwise his head explodes). First five offered at 8:11 PM: Poison Pen Letter, The Frame-Up, Sabotage the Hotel, Termites, Demolition Derby.

## Dad's rulings at 8:24 PM: Bait and Switch as he meant it, and the first five captions
- **Bait and Switch (my reading at 8:11 PM was wrong):** you put up one of YOUR OWN properties as the bait. The switch is that the rival is FORCED to take it even if they do not want it, and must give back properties matching its value; if all they own are monopolies with hotels, the buildings go back to the Bank, the rival is paid for them, and the properties still change hands. It can take several properties for one, even a whole cheap block, depending on the bait. The drawer cannot ask for more than the rival owns. Applied to the data as held and hidden, in `bait_and_switch_and_captions_2026_12_03.py`. My honest read for Dad: it makes sense and is strong, not broken, because the bait costs you something real and the value must match; the open guards are mine, not his: count value as price plus building cost, settle a near-match with cash, and consider a limit of three of the rival's properties per card.
- **Captions, batch one of the 28 (applied):** Poison Pen Letter: 'It reads: "Dear friend, I hope this finds you well." It did not find you well.' The Frame-Up: "You planted the evidence, walked back, and spent your whole next turn washing your hands." Sabotage the Hotel: "You swung at midnight. The hammer hit the right wall and, regrettably, the wrong one." Termites: "They have been at it for years. They turned out to be YOUR termites." (his grammar fix, turn to turned). Demolition Derby: the original, "The permit said demolition. The permit also said derby."
- Next five offered at 8:24 PM: Eviction Notice, Margin Call, Rug Pull, Tipped Off the Cops, Joyride.

## Dad's rulings at 8:39 PM: captions for cards 6 to 10, a fix, and how buildings work
- **Sabotage the Hotel:** he meant the lobby line, not the wrong-wall line I had applied: "You loosened one bolt at midnight. By morning it was a lobby."
- **Eviction Notice:** 'It was taped to the door in a very unprofessional font. It said "You have three days." It did not say three days from when.' (the two tries combined, his idea)
- **Rug Pull:** 'The website now says 404 Error. The founder moved to an island with no extradition treaty, on a yacht called "Liquidity".' (his combined line)
- **Tipped Off the Cops:** "The tip was anonymous. Your smartphone's location was not." (his; nobody uses payphones)
- **Joyride:** "You only borrowed it. For five minutes. Aggressively." (his: minutes in the caption, though the rule still says five rounds)
- **Margin Call: NOT changed.** Dad does not know what a margin call is, so the joke does not land, and the name is jargon his family will not know either. A margin call is when you borrowed money to invest, the investment drops, and the broker phones to make you pay in or sell. Options offered: rename the card (for example The Broker Calls) and a new caption.
- **Bait and Switch:** Dad: no cap of three is needed, since the rival still gains a property; my guard is removed from the card's note. Buildings in the value count come later.
- **How buildings work, from the rulebooks:** with a majority of a color group (more than half) you may build up to hotels; with the whole group (a monopoly) up to skyscrapers; you must build and sell EVENLY across the group (a hotel on one property needs at least four houses on the others); buildings are sold only on your own turn; a Public Works building stays on a property that is traded or stolen and the new owner may sell it for half its cost. I found no per-turn limit on building in the text I read, and a hotel on a single lone property is not possible by those rules.
- Next five offered at 8:39 PM: Poaching Season, Bait and Switch, Time Out, Truth Serum, Visiting Hours.

## Dad's rulings at 9:03 PM: Margin Call as a real card, captions 11 to 15, and buildings
- **Margin Call keeps its name; the action changes.** Dad: it sounds like a legit card, just with the wrong actions; a margin call could make every player deposit $20 into your investment. (His question whether the original actions were positive: the original made a RIVAL withdraw half their investment at a 10% loss and paid the drawer the 10%, so it was bad for the rival and good for the drawer.) Now: held and hidden; every other player must deposit $20 into your investment, up to its maximum; a player who cannot pay deposits what they have; with no investment of your own the deposits start one (my fizzle). Caption: "Your broker is calling. He has never once called with good news. Until today." (his "until today"). No curse back on the drawer yet.
- **Poaching Season:** "The recruiter said "no pressure." There was a great deal of pressure and a fruit basket." (he loves that a fruit basket is hardly an offering, so it reads ominous)
- **Bait and Switch:** "It looked so much better in the picture. The picture was taken in 1987."
- **Time Out:** Mom yells: "EVERYBODY TO YOUR ROOMS NOW!! NO DESSERT!! DON'T MAKE ME COUNT TO THREE!" You made her count to three. (his)
- **Truth Serum:** the original stays.
- **Visiting Hours:** "Your cousin Vinny brought a cake. There was a file in the cake. It was also a very good cake." (his Vinny)
- **Buildings, his question: can you put a house on a single lone property?** By the rulebook text, no. You may build once you hold a MAJORITY of a color group (more than half) and up to skyscrapers with the whole group; color groups run three to five properties, so one property alone is never a majority. Also found: a finite supply (100 houses, 22 skyscrapers, hotels in a bag) and a rule that when the supply runs out a player must sell down to rebuild. I found no per-turn building limit in the text; if none exists in the PDFs either, we set our own.
- Next five offered at 9:03 PM: The Shortcut, Wrong Platform, Mystery Box, The Pawn Shop, Housing Market Crash.

## Dad's rulings at 9:27 PM: Fire Sale, the maximum investment, his building rules, and captions 16 to 20
- **Maximum investment (his question):** the rulebook says you may invest up to $300 when you pass or land on the Investment space, and cards may allow more; $300 is the standard maximum. Passing pays double the investment and landing pays triple, so $300 can pay $900. Margin Call's deposits are capped at $300 for now; a card effect could go above it (stronger). Dad and Aether decide.
- **Fire Sale (new, Shady Business, hidden):** the OLD Margin Call action, wanted under a different name: a rival with more than $300 invested withdraws half at a 10% loss and you collect the 10%. The name is my lean; he can rename it. Caption: "Everything must go. The sign was very large and very red. So was your face."
- **Dad's building rules (a proposal, to be balanced in test runs):** no limit on the number of buildings, because there will be cards that destroy and punish building owners so having more will come back to bite you; up to 2 houses on a single lone property; 3 houses to a hotel if you own the majority of the group; a skyscraper only if you own them all. To stop anyone building like crazy at the start: either only one property may be built on per turn, or you must LAND on a property you own to build on it, or something like that. My notes for him: landing-to-build ties building to movement and makes the movement cards (Space Tourist, Pull the Lever, The Signalman) matter; no supply limit removes the official house-shortage tactic, which his punishing cards replace; this changes the rulebook, so Aether needs it written down.
- **Captions applied:** The Shortcut: "A guy told you he knew a shortcut that would save 20 minutes. He did not say whose." (his, in the second person). Wrong Platform: "...The platform was in another station." Mystery Box: "The label says "assorted." Assorted what is a matter between you and the box." Housing Market Crash: the realtor's emergency line.
- **The Pawn Shop is now The Pawn Broker**, with his combined caption: "A man with a magnifying glass looked at your house and sighed. "It's a lovely house," he said, in the tone people use when it is not." (It still keeps your mortgaged property at least three rounds; its rule text still says "the shop keeps it", to be reworded.)
- **Proposed, not added:** a Community Chest mystery box (everyone opens one), and a new Pawn Shop, a mystery box where you PAY for the item you roll, even if you must mortgage to do it. Drafts offered at 9:27 PM.

## Dad's rulings at 9:43 PM: the investment ceiling, the Raffle Box, the Pawn Shop, and the shop items
- **How high can an investment go (his real question)?** I found no ceiling in the rulebook text. $300 is only the standard maximum you may PUT IN when you pass or land on the Investment space, and cards may allow more; growth cards raise it with no stated limit (the rulebook's own example grows $300 by 20% to $360, and the Economic Boom card in our Shenanigans list adds 250%). Passing pays double the investment and landing pays triple, so a big investment pays big. Aether's engine keeps its own version (a $20 start, smaller dice faces); the engine's ceiling, if any, is his to say.
- **The Raffle Box (new, Community Chest, in the data):** every player rolls a die and opens a box of their own: 1 a Travel Voucher; 2 an Employee card (his); 3 $100 from the Bank; 4 a lottery ticket (his; a Roll Three card); 5 a Public Works card; 6 a Get Out of Jail Free card. Caption: "The neighborhood raffle's prize was a box. The box has been passed around since March."
- **The Pawn Shop (new, Chance, held, in the data):** a mystery box where you pay for what you roll, even if you must mortgage; if you still cannot pay, the shopkeeper kicks you out and charges $100 for wasting his time (his idea for the Car, applied to every item). The shelf on two dice, my first draft: 2 a Car; 3 Loaded Dice; 4 the Gun; 5 the Barrier; 6 a trap of your choice; 7 a Travel Voucher; 8 an Employee; 9 a lottery ticket; 10 a Pickpocket; 11 a Public Works card; 12 a share of your choice. Caption: "Everything on the shelf is "as is." The man behind the counter will not say what "is."" Prices are Aether's.
- **The shop items, from Dad's 11-28 shop idea, defined for the first time here (NOT in the data):** the **Gun**: shoot a player in your lane; they lose a turn, and since there is no hospital the ambulance drops them in a back alley and they teleport to a random square on the board WITHOUT triggering it (his fix, today). The **Pickpocket**: steal 20% of the money of a player in your lane. **Loaded Dice**: choose your roll, once. The **Barrier** already exists as a trap.
- **Lottery tickets:** he had forgotten them. A lottery ticket is a Roll Three card (the rulebook: Roll Three cards can be bought, sold and traded; landing on the Roll Three space and rolling the right three numbers pays, for example $1,500 for 1-3-6). Only three cards of ours touch them today; some should be added to existing cards.
- **Cars:** Dad: rolling a Car could cripple you, hence the kick-out rule; and cars could be more affordable and common if there are more events that wreck them or make them risky to use. Ideas (not applied): Pothole, Engine Light, Parking Ticket, Impound.

## Dad's idea at 9:52 PM: four pawn shops, one per deck, each true to its deck (proposal only, not in the data)
- **A correction to my own 9:43 PM note:** I wrote that the Gun, Pickpocket and Loaded Dice were "defined for the first time". The Gun and the Pickpocket (and the Car at $3,000, the Sports Car at $8,000, the Taxi, the Hammer and the Teleporter) were ALREADY in `ours.json` as unassigned "other" items from an earlier pass; I had not looked. Loaded Dice is the one that is new. Dad guessed a Car at about $4,000 to $6,000; the data says $3,000.
- **The four shops (names mine):** Shenanigans: The Curiosity Shop (the wonkiest items); Shady Business: The Back Room (evil items and traps); Chance: The Pawn Shop (normal items, good and bad); Community Chest: The Thrift Store (good items, perhaps at half price to match the deck's lean). Each is a held card: roll two dice for the shelf item, pay its price, mortgage if you must, and if you still cannot pay the shopkeeper kicks you out and charges $100 for wasting his time.
- **Shelves, first draft, rarer and dearer at the ends of the two-dice curve, every item already in the data except where marked:** Curiosity Shop: 2 Teleporter, 3 Haunted House, 4 Fun House Mirror, 5 Revolving Door, 6 Quicksand, 7 Copycat, 8 Wrong Side of the Road, 9 Treasure Map, 10 Rigged Market, 11 Uno Reverse, 12 Do-Over. Back Room: 2 Gun, 3 Pickpocket, 4 Squatters, 5 Lost Luggage, 6 Spotlight, 7 Wrong Way Sign, 8 Toll Booth, 9 Road Works, 10 The Barrier, 11 Speed Bump, 12 Counter-Offer. Pawn Shop (Chance): 2 Sports Car, 3 Car, 4 Gun, 5 Hammer, 6 Taxi, 7 Travel Voucher, 8 Employee, 9 lottery ticket, 10 Pickpocket, 11 Toll Booth, 12 Do-Over. Thrift Store: 2 Car, 3 Employee, 4 Public Works, 5 Get Out of Jail Free, 6 Taxi, 7 Travel Voucher, 8 lottery ticket, 9 Do-Over, 10 Last Call, 11 Treasure Map, 12 Counter-Offer. The Thrift Store has no traps, because Dad wants it to hold good items.
- **What the items do, from the data:** Gun (shoot a player in your lane; they lose a turn; the ambulance leaves them in a back alley and they teleport to a random square without triggering it); Pickpocket (steal 20% of the money of a player in your lane); Hammer (breaks a barrier); Teleporter (swap places with another player); Taxi (a one-time ride to any square); Car (a permanent extra die; repossessed if you go to Jail); Sports Car (two permanent extra dice); Do-Over (reroll your last roll); Copycat (use another player's last roll as your own); Uno Reverse (a Just Say NO that bounces the cancelled effect back at whoever caused it); Wrong Side of the Road (name odd or even for lane crossing only); Rigged Market (choose up or down for the next Opening Bell roll of any one player); Last Call (after the last bid in an auction, raise once more by $10); Treasure Map (only works while a Buried Treasure is hidden: move straight to it); Counter-Offer (step into someone else's trade with a better offer).

## Dad's rulings at 10:01 PM: Last Call, and adjustments to the four shops
- **Last Call (applied):** held; after the last bid in an auction, play it to steal the auction from the highest bidder: you win it and pay their full price plus $10. Caption unchanged: "Going once. Going twice. Wait." Open for Aether: if you cannot afford it, the steal fizzles and the high bidder keeps the property.
- **My adjustments to the four shops (proposals, none applied):** (1) Two dice give 11 outcomes (2 to 12), not 12; and 7 comes up one roll in six while 2 and 12 come up one in thirty-six, so the cheap safe items belong at 7 and the dear ones at the ends; if 12 items per shop are wanted, either use a 12-sided die (flat odds, no rare ends) or keep two dice and give double sixes a shopkeeper's special. (2) Let each shop also BUY: instead of rolling, sell one held item back at half price, so it is a real pawn shop. (3) Each shop could stock held cards made for its own deck: the Back Room the hidden attacks (Poison Pen Letter, The Frame-Up, Eviction Notice, Fire Sale), the Curiosity Shop Lucky Penny, Truth Serum and even a Mystery Box inside the shop, the Pawn Shop Escape Artist and Hazard Pay, the Thrift Store Housing Market Crash and Rent Strike. (4) Spend a Travel Voucher to roll the shelf again. (5) Items that exist once (the Car, say) and are already owned: roll again.

## Dad's rulings at 10:18 PM: the four shops built, and the cars (all applied to the data, `four_shops_and_cars_2026_12_03.py`)
- **Last Call** is a held and hidden item: if you cannot afford it, you simply cannot use it (no fizzle).
- **The shops are private.** Held and hidden; nobody sees the rolls or the items, only that an item was bought, never what it cost, so there are no clues.
- **Browsing gives all 12 slots:** roll one die and look at the item with that number; take it and you are done, or browse: roll a second die and look at the item numbered the TOTAL of both dice; take it, or decline and pay the browsing fee. The fee should be less than the cheapest item, or none (Aether decides). Slots 1 to 6 come up on the first roll; 7 to 12 only through browsing, so the dear items sit high on the shelf and need a browse to find.
- **Selling back at 75%** of the item's value (his raise from my half).
- **Haggling:** a Travel Voucher buys four offers instead of two; how the extra two are rolled is for Aether (my suggestion: die, two dice, die, two dice).
- **The four shops now in the data, all held and hidden:** The Pawn Shop (Chance), The Curiosity Shop (Shenanigans, with a Mystery Box inside it, his joke), The Back Room (Shady Business), The Thrift Store (Community Chest). Shelves are in each card's rule. Dad: keep it items themed; some of the held cards we made fit the shops, others stay as ordinary deck cards. His point that the item and trap cards belong to no real deck: they live in the shops. He would also like one or two squares on the board for the shops; where is for him and Aether.
- **Duplicates (his open question, my proposal):** Cars and Sports Cars: anyone may own one, unlimited (his ruling: cars are for everyone, they carry their own risk). One-use items (Gun, Pickpocket, Hammer, Teleporter, Taxi, Do-Over, Copycat, Uno Reverse, Treasure Map, Last Call, Rigged Market, Counter-Offer): duplicates are fine because each is used up, but a player may hold only one of each kind at a time, so nobody hoards. Traps: each trap kind exists once on the board at a time, and a player may have at most two out at once. Cards that belong to a real pile (Employee, Public Works, Travel Voucher, Get Out of Jail Free, lottery ticket) follow that pile's own rules.
- **The Car (his rules, now written on the card):** $3,000; a permanent extra die; all three dice count for movement and for doubles; three doubles in a turn breaks it down (you lose your turn and pay $200); triples and it is impounded (you go to Jail and lose the car). **The Sports Car (his upgrade):** $8,000; still three dice (the old text said two extra dice); a breakdown after three doubles costs no turn; on triples you roll a die for a getaway from the police, and the triples roll ends your turn after you move. He said 60/40; a six-sided die cannot do exactly that, so 1 to 4 (about 67%) is my reading, and a ten-sided die would give exactly 6 in 10.

## Dad's rulings at 10:32 PM: duplicates, traps, how the shop hands out items, the getaway odds
- **Duplicates, his two options (waiting on his pick, perhaps item by item):** (a) one of each item at a time; a roll that lands on an item you already hold presents a random item you do NOT have from that roll bracket (you still pay for it); or (b) a cap of three per item, "depending on the items" (to be sorted). My lean: cap three for one-use items (cheap and consumed, no redirect logic needed), one each for the few permanent or hard-to-balance ones, and if a roll lands on an item at its cap the referee offers the next slot up; his redirect to a random unowned item also works, but "roll bracket" needs defining first (the first-die slots 1 to 6, the browse slots 7 to 12). A player owns one Car at a time; the Sports Car replaces it (my reading).
- **Traps (his ruling, replacing my "two at a time"):** unlimited traps, but only one TYPE of trap per board per player, so in theory about 50 with five players, which would never happen because traps are not easy to get and vanish when triggered. We have 12 trap types, so the theoretical ceiling is 60 per board with five players.
- **How the shop hands out items: by number or by drawing?** He asked whether to draw the top card of a stack (more random) or have the referee hand out the card for the rolled number. My answer: by NUMBER. The shelf is designed (cheap items on the first-die slots, dear and rare items high up, reached only by browsing, with the two-dice curve making slot 12 one in thirty-six); a random draw would throw that away and make browsing meaningless. Since the referee deals the cards anyway, handing out by number costs nothing extra, it keeps the private rolls private, and it lets the referee track the caps. Drawing would only be easier on a physical table.
- **The Sports Car getaway:** he confirms about 67%: roll 1 to 4 on a six-sided die and you get away (he had the math wrong, he says; the die cannot give 60/40).

## Dad's rulings at 10:50 PM and 10:57 PM: the one-per-turn rule, the Just Say NO cards in the shops, the Barrier
- **The one-use rule that raises the caps (his):** an item may be used on a given player only once per turn per item, so you can pickpocket and shoot someone but not pickpocket them twice. Because of it the caps can be higher; my suggestion is 3 for every one-use item and 2 for Loaded Dice. (Applied as a note on the Gun and the Thrift Store; Dad still to confirm the numbers.)
- **Not today Satan and How about?.. no (his Just Say NO titles) belong on the shelves:** placed in the Thrift Store at slots 4 and 5, replacing Counter-Offer and the Treasure Map there (both are still sold in other shops). My placement.
- **The Barrier's caption (his: combine both tries):** "A single orange cone, placed with total confidence. It says ROAD CLOSED. It does not say why. It does not need to." The Barrier was already on the Back Room shelf at slot 11.
- **The Gun** now reads the ambulance and back-alley teleport (it still said hospital square).
- **The compaction ritual ran and finished** (all five steps) between 10:43 and 10:57 PM; the saving, sleep and a dream (119) are done. One honest bypass was taken on the build door: the doorman held a work item and saw LOADOUT.md change, which the sleep step had rewritten (checked: modified at 10:56:49, minutes after the ritual's mechanical stage began), so the bypass reason says so.
- Seven items still have no captions: Gun, Pickpocket, Hammer, Teleporter, Taxi, Car, Sports Car. To do, five at a time.

## Item captions, batch one, 11:24 PM: the first five of the seven items (Dad's picks and his Teleporter line)
- **The Gun:** "You brought a gun to a board game. It was, in fairness, a very serious board game. The ambulance dropped him in a back alley. He is fine. He is also a little lost." (both tries combined)
- **The Pickpocket:** "You apologized three times for bumping into him. It was part of the technique."
- **The Hammer:** "For people who have heard no and would like a second opinion."
- **The Teleporter:** "You asked Scotty to beam you up, but you reached McCoy, who is a doctor, not a magician." (his idea)
- **The Taxi:** The meter is running. It was running before you got in. "Where to?" "Anywhere." "That will be a hundred dollars." (both tries combined)
- **The Car (11:28 PM; both tries combined, the Tuesdays part removed because it made no sense):** It has a name, a smell, and a noise. The dealer called it "pre-loved." It has been loved a great deal.
- **The Sports Car (both tries combined):** It goes from zero to regret in four seconds. The salesman said "toys for big boys." The loan said something else.
- All seven shop items are now captioned. `item_captions_one_2026_12_03.py`, `item_captions_two_2026_12_03.py`.
- **Aether's build order (his letter, 11:15 PM, taken from my question):** the secret pick first (four cards lean on it), the Car second (it changes the dice), the shops third with a second card board, buildings last (they pull in bankruptcy, the biggest hole in the engine). **The Black Cat is settled by Dad:** a player with nothing to mortgage is handed the cheapest unowned property already mortgaged, at double to unmortgage; if no unowned property is left, the $100 to the Pool stands.

## The count of property color groups (a helper read the deed pictures; I checked it against the rulebook)
**47 color groups**: main board 22 (rings of 8, 8, 4 and 2), second board 25 (rings of 10, 7 and 8). The helper counted each sheet twice, but the second count re-tallied the same grids, so it is not an independent method. **Independent check on the second board:** the Pyramid Scheme rulebook lists 10 groups on its outermost ring and 7 on its third ring (matches the helper's 10 and 7), and the base rulebook gives the original second board 5 + 3 = 8 groups (matches the helper's 8 on the last two rings). So the second board's 25 is confirmed by two sources. **The main board's 22 is from the pictures only**; the rulebook gives no total for it. City names are not printed on any deed, so the helper inferred them from street names. Group sizes run 3 to 5 deeds (212 deeds in all), plus 45 non-color properties (11 railroads, 14 utilities, 4 each of airports, harbors, cabs, monorails and cell blocks). File: `C:\monopoly-play\design\data\color_groups_by_sheet.json`.
**What it means for Dad's "1-2 advances per group":** 47 to 94 street-advance cards across all four decks. Today there are 145 pure advance cards, so about 51 to 98 too many, which is where moving, merging and re-using come in. A quarter of that for Community Chest is about 12 to 24.

## Proposed order of work (Dad to change)
1. The 37 street-advance cards: keep the move, give each a funny title and a small good side effect that touches other players (for example, everyone who has already passed that square collects a little), so "go to Lake Shore Drive" stops being only "go to Lake Shore Drive".
2. The 19 plain money cards: turn the "collect" ones into good news that includes the whole table (a town party everyone shares in), and keep a few "pay" ones as honest bad luck.
3. Reach: aim for a quarter or more of the deck to affect everyone, up from about 7 now.
4. Check the lean last: roughly four good for every one bad.

---

## Friday 2026-12-04, 11:48 PM to 12:00 AM: the first five gold Shenanigans (slots 49 to 53), Dad's rulings

Dad: "we probably need a few more no cards as well to balance it out, but i feel the captions could be better". On the Bulls: "i feel the bulls one is missing the mark what does it have to do with bulls getting into espresso? i know it means bull market but it should be funny and make sense to its title". On the Bears: "the bear one makes more sense maybe add a bit more to it lol". On the horse: "i have a way to make the horse one funnier.. "You put it all on a horse named "And you". And you won"". On the cap: "yes the market can blow past the cap.. although we may want to cap investments at some limit or it would get crazy and the game may never end just due to cash flow so it will all need balanced".

Then, after my options: "the bulls one needs work as its not as funny the second bear one is hilarious", and on the horse "And you, was the horses name And you won.. is like you played a game and you won it, so the And you is the horses name, and you won the money because And you won the race.. if that makes more sense? its like a word play lol", and "the nice try Gary is great but should say Gary has tried this before, he will try this again", and "also no 1000 is too small should be closer to 10-25k as rent in this game can be no joke, also you could lose all of it in a single card lol and you need to land specifically to withdraw it,". Finally, at midnight: "for the bulls yes A is perfect also just keep my original horse joke as it was lol".

Applied (nothing pushed):
- The Bulls Got Into the Espresso: "The bulls had a quad shot and ran straight through the china shop. Your investments are up 50%. The china is a learning experience."
- The Bears Got Into the Pie: "Someone left a pie on the windowsill. The bears have been in. Your investments are now half a pie, and the bear is asleep on the other half." (Dad: "the second bear one is hilarious")
- The Gamble Paid, Somehow: his own line, "You put it all on a horse named "And you". And you won."
- NEW held card, Nice Try, Gary: "Gary has tried this before. He will try this again." Same effect as every Just Say NO. It fills one of the open Shenanigans slots (the deck is now 99 of 100). Open for Aether: how many NO cards in total, and who gets the last word when two NOs meet (my suggestion: the player the card was aimed at).
- "How about?.. no" and "Not today Satan" keep their captions (Dad's titles).

For Aether to balance (Dad's rulings, not mine): market cards may blow past the $300 investment cap, but total investment needs a ceiling of about $10,000 to $25,000 (my first number to test: $15,000, three starting bankrolls). Dad's reasons: dearest rent is $6,500, a single card can wipe the whole investment out, and you have to land on the investment square to withdraw it.

---

## Friday 2026-12-04, 8:12 AM to 9:03 AM: the gold Shenanigans, slots 56 to 71, picks and a rule about variety

Dad's picks (all applied to the cards, phone page version 45, nothing pushed): Probably Did Not Win ("You bet it all on a horse named "Probably". They had a clear lead until the butterfly. The horse "Probably" has no regrets. You have several."); Objection! (the "it was me?" line, and the rule now says you can only point at a free player, who may answer with a NO card); Gone Fishin' keeps its original; A Light-Fingered Banker (magician's hands, hat, then the original); The Bank Teller Sneezed ("Gary said 'bless me' and pressed Enter..."); Slow, Steady and Smug (his "every single day, three times a day, since Tuesday"); Champagne Fountain B; It Was a Pyramid C (the tomb); Grandma's Savings Bond B plus his "you spent it all in one place"; A Rising Tide B; Coin Flip A; A Bad Week A; Pitch Night B; The Great Whoopsie A plus his Gary tag; the Day Trader A with his "He is legally blind."

Dad on how he writes, 9:00 AM: "I just run it through my head, its called wit, playing off others words and scenarios and thinking what would be hilarious here to say". And, on variety, in his words: "Its not that detail is wrong its more of just having variety, different jokes, different types of humor and setup, sometimes the details are funny othertimes its best to leave it up to the imagination, its the same thing with your "nobody" stuff.. the vast majority of them were funny, sharp, snarky lol its just it was too much of one thing so its about mixing it up lol". The rule for the rest of the cards: mix the registers (a detail that is funny, a line that leaves the rest to the imagination, a wordplay, a callback, a snark), so the deck does not run in one voice.

Still open for Aether: the total-investment ceiling (Dad: about $10,000 to $25,000, first number to test $15,000), whether the $50 on the banker is too small, how many NO cards, who has the last word when two NOs meet, and the odds on Pitch Night (they lean against the player). Still open for Dad: the coin-flip rule says "flip a coin", and I suggested a die, odd or even.

---

## Friday 2026-12-04, 11:03 AM to 11:20 AM: the first of the not-yet-reviewed official cards (Planning Permission, Dividends, Streetlights, Rent Dodge, Retrial)

Correction found 10:50 AM: the label "Dad: all good as is" had been a default I put on every untouched official Shenanigans card (the line `REVIEWED_DECKS = {"Shenanigans"}` in build_sheets.py), not his ruling; Dad: "you said you skipped 65 and 69 but we never went over them". Now `REVIEWED_DECKS = set()`, and those cards show "not yet reviewed" until he reads them.

Dad's picks and rulings, in his words: Planning Permission: "the triplicate joke we need to use this here, as its an infinite loop joke "You filled out the form in triplicate they sent you a confirmation letter in triplicate and requested a confirmation letter of each confirmation letter.. in triplicate"" (applied, with the title "Planning Permission, in Triplicate"), and "Also we may need more of these cards as well" (more Public Works cards). Investment Pays Dividends: "I love A", "its a dividend so the investment stays untouched and you collect 50% of its value from the bank and yes its powerful which is why its rare so either leave it as is as a rare card or we can add more of these types of cards and lower the dividend payout to like 10% or something more realistic" (applied as The Check Came in the Mail; the rare-or-more-at-10% choice goes to Aether). Streetlights: "I like B but its not that funny maybe add "every stockholder now has a yacht"", and "we also need more of these type cards so that all the stocks are covered" (applied as A Very Bright Idea; more stock cards are owed). Rent Dodge: "we should probably do all 3 as different cards all of these are good captions and a rent dodge shouldnt be that rare" (the official card became Sorry, I'm Between Checks; The Dog Ate My Rent and I Was Just Passing Through are new held cards). Retrial: "same with retrial probably need all 3", his own version of A ("It was a very small loophole. Your lawyer was also a small houseplant. It charged you $100 for the oxygen") applied; B and C wait for new alternatives. "Also to solve this make them held cards."

Count: the Shenanigans deck is now 101 against 100 (over by one) because two new Rent Dodges went in and the official cards left in the drop order are used up; two more Retrials would make it 103. The cut comes out of the not-yet-reviewed official cards as Dad goes through them (he picks which), and nothing has been cut yet.

Owed to Aether: the dividend card (rare at 50%, or common at about 10%); more stock cards so every stock is covered; more Public Works cards; the count of Rent Dodge and Retrial cards against how often rent and court fees come up.

---

## Friday 2026-12-04, 11:40 AM: Rent Dodge and Retrial go to Chance; four Retrials in all

Dad: "them being in the shenannigans deck doesnt make them shennanigans they may belong in chance". His three Retrial captions: "You asked for a retrial. The judge looked at the clock, then at you, then at his lunch, then at the clock again, then back at you", "You built up an elaborate defense for all of your crimes, and the judge only brought up an old parking ticket", and "You began citing Thompson v. Smith, 154 S.E. 579 (1930), by the end of your trial they were basically paying you to leave", with "for that one it can be special and give you +$100".

Applied (nothing pushed): the official RENT DODGE! and Retrial! and the two new Rent Dodges moved to Chance; Retrials in Chance are now Your Lawyer Found a Loophole (his houseplant, pay $100, clear Court Fees), The Judge Is Thinking About Lunch, The Parking Ticket Defense (both pay $100, clear Court Fees), and Thompson v. Smith (1930) (the special one: clears Court Fees and the Bank pays YOU $100). Held, all.

Cost, to tell Dad: Chance had no room, so seven official Chance cards left it by the rule that drops the plainest first: Advance to Avenue Princesse Grace, Advance to Kalku Street, Advance to Lago Sul, Advance to Rua Garrett, Purchase Opportunity!, Ride on the Central, and Tunnel Vision. He can swap any back. Shenanigans is now 97 of 100 (three open slots, for more NO cards, more stock cards and more Public Works cards).

---

## Friday 2026-12-04, 12:01 PM to 12:15 PM: travel cards, the Stock Exchange cards, a cell phone item, and the rule for arriving by card

Dad: "just mark all the travel type cards we made as travel and we can go over the travel vouchers as it has 48 cards but we can always add more". Marked travel: Cake Day, Wild Card Wednesday, Passport Control, The Rubber Ducks, The Investment Police, Between Eight and Five, Treasure in the Trash, The Squeeze, Rung Too Hard (nine). Then: "we dont want to leave anything stock, we can keep the stock exchange advance cards but they should all get funny captions and could do other things as well", so all 21 Stock Exchange advance cards (five Stock Tip, sixteen themed) are marked travel too: 30 travel cards in all. The seven official "Advance to" cards that left Chance, and the question of mixing travel cards into the 48 Travel Vouchers or giving them a deck, are still open.

Dad's new ideas: a CELL PHONE item ("the cell phone would allow you to use the stock exchange when drawing the card without traveling there"), and maybe a stock broker Employee (none exists today). And the rule to settle, in his words: "we need rules to be clear whether when you advance to that property you pay the rent or just the action of the card occurs or if there is some stipulation or dice roll chance to avoid the rent to make it a bit more fair". Aria's recommendation for Dad to rule on: arriving by a card is a normal landing (buy it if it is free, rent is due if it is owned, never doubled) with one die roll first: on a 5 or 6 the owner is out and no rent is due; Aether tunes the number. Not applied, no rule changed yet.

---

## Friday 2026-12-04, 12:22 PM: the Cell Phone item, and the rule for arriving by a card is approved

Dad: "for the cellphone i love A as it also explains what it does and the flashlight joke is good :)" (the Cell Phone item is added, price a placeholder at $200 for Aether). On the arrival rule: "as far as your advance rules? i love it and for the higher value properties the dice can be weighted accordingly but every place should tell a story about it related to the place about your roll.. and also i wanted alot of the places to be places that have a famous landmark or something they are known for and add random effects related to it.. like what you did with the Eixo Monumental or the other loop one i forget".

The rule as ruled: arriving by a card is a normal landing (buy it if it is free; rent is due if it is owned, never doubled), with one die roll first on which the owner may be out and no rent due; the number is weighted by how dear the property is (Aether tunes it); and each place's roll comes with a short story about that place. The ~48 place cards already written ("Advance as normal; ...") carry this shape, so they are the model; the places that have no place card yet need one with a landmark or a thing the place is known for. Not yet built: the inventory of which properties have a place card and which do not.

---

## Friday 2026-12-04, 12:31 PM to 12:45 PM: Cell Phone is permanent at $1000; Pickpocket takes an item; the place-card inventory

Dad: "the cellphone can be a permanent item like the car so you get a choice to travel or not, and it would be $1000 like a real smart phone and we would need to add cards to steal.. actually we can add this to pickpocket take 20% of cash or an item from a player, also we could have cards that make you lose an item or multiple items as well as finding them but yes add that and then we can work on the list and some of these places ive never heard of so if you need the internet then you can use it". Applied: Cell Phone is a permanent $1000 item (travel or use the phone on each Stock Exchange draw); Pickpocket now takes 20% of cash OR an item. Owed, not built: cards that make you lose an item or several, and cards that let you find one.

Place-card inventory (a name match between the 212 streets on both boards in data/color_groups_by_sheet.json and the 48 place cards; a first pass, the matches are by street name): 44 of the 212 have a place card, 168 do not. At five a time that is about 34 rounds, so the order matters: famous landmarks first, and Dad may decide that plain names (Baltic Avenue and the like) need no card. Each new place card follows the pattern of the old ones: advance as normal, roll before rent with a story about the place, and the dearest places are saved only by a 6.

---

## Friday 2026-12-04, 6:16 PM to 11:50 PM: decks, unique vouchers, Stock Exchange, holidays (Dad's rulings, saved)

- Community Chest leans toward good things, and every card must affect more than just the player who drew it (Dad: "it must effect more than just yourself"). He wants nothing removed yet: "keep them there even if its over 100 as we can trim afterwards". `build_sheets.py` no longer drops plain official cards (`DROP_PLAIN_OFFICIAL_CARDS = False`) and now prints any card printed in more than one copy.
- Every official "advance to a square" card leaves the four decks for the travel side ("any and all advance cards from any deck aside from the travel deck can be moved to the travel deck"): 145 cards, 125 different. Place cards: one famous place per color group; Dad remembered 33 groups and my notes say 47 (22 main board, 25 second board), and he accepted 47.
- Travel vouchers: every forced cab and bus is now its own card (53 vouchers, so 47 slots are left for places). Seven new cards: The Duck Crossing, The Premium Car, The Express, The Chicken Had a Ticket, The Wheels Go Round, We'll See, Not In Service. Correction #471 logged; the sheet builder flags repeats.
- Stock Exchange: five per deck, 20 in all. New: The Mascot Got Out (Shenanigans), The Ordering Fee (Shady Business), The Group Chat, The Staff Party, The Photo at the Bell (Community Chest), The Quiet Floor (Chance). The Trading Floor Tango moved to Community Chest as an optional swap; The Landing Party became FREE PIZZA!!. Dividend Day Picnic and A Friend at the Exchange have Dad's captions.
- Five plain Stock Exchange cards (deck "Stock Tip") got captions Dad picked or wrote (the uncle card reads "your wedding"). Open: they only move you and land you at the Exchange; ask Dad whether each gets a small effect.
- Holidays, saved as proposals in Community Chest: The Gift Exchange (Christmas), Cupid Has a Seating Chart, Top of the Morning, One Brave Soul, Trick or Treat, The Egg Hunt, The Feast, Red Envelopes, The Festival of Lights, Mask On, Fresh Start, Welcome Home (Day of the Dead: everyone collects $500 for each player freed, free players $200 extra), and The Inheritance as its own card. All dollar amounts are for Aether to balance.
- How a joke works, in Dad's account (a mismatch sets an expectation, a twist changes its meaning, harmless) and his two engines (flip versus recognition plus audacity) are in my card-notes memory.
- Still owed: Shady Business and Chance fixes Dad approved but I have not saved (Broker's Fee, The Quiet Floor half-price only, Staff Party caption); Shenanigans slots from #85 on; Union Fees Due; the place cards.

---

## Friday 2026-12-04, 12:39 PM to 12:50 PM: the first five new place cards (Central Park, Beacon Street, Jackson Square, Downing Street, the Embarcadero)

Dad: "the only one id change is the embarcadero from the owner went to the ferry to the market was on the ferry (hence why you were still charged for the ferry ride lol) also the dice rolls feel very samey". Picks: Central Park original and the doubles roll; Beacon Street caption B (the GPS), and "the 2 dice rollers should be you and the owner not a neighbor"; Jackson Square original and the name-a-number roll; Downing Street original, "reverse the dice weights" (read here as: rent on 1-2, saved on 3-6; to flip if he meant otherwise); the Embarcadero original with his change, and the choose-to-board roll. Also asked: "doubles is what? 44% chance or something?" Answer given: with two dice, doubles is 1 in 6 (about 17%); 44% is the figure for doubles among THREE dice, i.e. for a Car owner, so the Central Park roll says "your two regular dice".

Added as place cards (kind place_card, deck unassigned, nothing pushed). The facts about each real place are unchecked.

---

## Friday 2026-12-04, 12:53 PM to 1:15 PM: the second five new place cards, and the toolbox of roll kinds

Dad: "downing street is fine then as its weighted towards the cat not moving lol also i hope this isnt hell to codify lol but yes lets keep going". Answer: every place card uses one of a small set of roll kinds, tagged on each card as roll_type, so Aether builds each kind once: doubles, duel, named_number, range, choice, odd_even_wager, traffic_light, roll_twice_keep_lower.

Picks: Pritzker Pavilion caption A ("You came for the free concert..."). Place du Casino: "it can be more special you place a wager, up to $2000, ($100 minimum) and win you double your money and leave 20% as a tip if you lose you lose the money wagered but the room is comped lol" (applied; Aria's reading is that a win does not waive the rent, only a loss comps the room; to confirm; the caption is A by default, not picked). Potsdam Square caption A, "also id add that you pay half and lose a turn as you are stuck at the light" (applied to the yellow outcome: half rent and lose a turn). Paseo del Prado caption A. Madison Avenue: "we can combine the original and C" (applied). Ten place cards made today; 158 of the 212 places still have none.

---

## Friday 2026-12-04, 1:21 PM to 1:50 PM: the Travel Vouchers, forced against held, and the Energy Drink

Counts found (assets_original/Duplicate Cards Pyramid Scheme.txt, the Pyramid Scheme edition, 60 vouchers plus 6 Rideshares): Free Cab Fare 1/2/3 ahead and back, 3 of each (18); Bus Ticket 13; Bus Ticket that makes the other vouchers expire 3; Transit Token 6; Bridge Crossing 5; Plane Ticket 3; Ferry Ticket 3; Greyhound 3; Private Jet 3; Monorail Pass 3; Rideshare back up to 5 x3, ahead up to 5 x2 (and one that expires the others). The base-game rulebook says 48 Travel Vouchers with no per-kind count found. Open for Dad: which edition we build around (66, or 48); the deck limit is 100 including the place cards.

Dad's rulings in his words: "personally i would remove the expiring vouchers and just make the ride forced, as we already have dice roll items that act as a held taxi and we can have different dice cards to add to the item pile including things like a energy drink which could literally replace the cab with the rideshares being more powerful"; then "we dont need to take the cabs out as they are part of the game.. they just are not held, only the item versions so cabs can be more chaotic vs controlled.. or we can have special cabs that can be held vs just move you, idk its all up for balancing, even the ride share can be a forced roll and some held and used"; and "this helps to decide the funny titles and captions as well whether chosen or forced". Design axis: forced = the world does it to you (chaos); held = you chose it (control); the caption voice follows. He loved all the samples, and changed the Energy Drink to "And for a brief moment, you could hear colors".

Applied (nothing pushed): six forced cabs (3 copies each), three forced Buses (one caption each, replacing the three expiring Bus Tickets), and the Energy Drink item ($100 placeholder, +2 to your next roll). New deck label "Travel Voucher" on the sheets. Still to do: the other vouchers' captions, the Rideshare split, the dice items beyond the Energy Drink, and the count/edition question.

---

## Friday 2026-12-04, 2:01 PM to 2:25 PM: the voucher plan (58 cards) and the held cabs and buses

Dad: "some of the cabs and buses and rideshares were to be held but make them rarer and we can trim some like 4/16 taxis are held the rest forced and the bus make 3/12 held to balance it out and removing one bus card so thats 3 less cards from 66 also we can add another rideshare ahead to balance that expiring one out so we would be at 64 if my math is correct". Then: "there would be 12 buses total, 3 held 9 forced, also the rideshares would still be six. you are turning the expiring one into another ahead one so there is 3 back 3 ahead", "transit tokens should be half and half lol 3 you can hold and 3 that are forced at the next crossing, still your choice which way to go or to go straight but you cant use it when you want", and "we can also remove one private jet and one greyhound as they are rarer".

The arithmetic, checked by Aria against the real counts: cabs 16 + buses 12 + Rideshares 6 + Transit Tokens 6 + Bridge Crossing 5 + Plane 3 + Ferry 3 + Greyhound 2 + Private Jet 2 + Monorail 3 = 58 (Dad's first count of 64 predates the Rideshares staying at six and the forced buses sitting inside the 12). That leaves 42 of the 100 for place cards. Saved as data/travel_voucher_plan_2026-12-04.json.

Held captions, Dad's picks: Ahead 3 held gets "You raised one finger and the cab stopped. You have never felt more powerful." and, moved to it from the Back card, "You told the driver 'go back.' He asked if you were sure. You were not."; Back 3 held gets "You remembered you left the stove on..." and, moved to it, his version "You paid extra for the cab with the good seats, it still arrived with normal seats..". All three held bus captions stand ("all of these are hilarious"). Still to do: captions for the six Transit Tokens (3 held, 3 forced at the next crossing), the Rideshare split, and the other vouchers.

---

## Friday 2026-12-04, 2:22 PM to 2:35 PM: five of the six Transit Tokens

Dad: "should be swapped with Early train as commitment sounds more like a forced gamble vs the train being on time and you were there", "the token in your pocket ... three turns makes it sound like it expires so just fix that first part and keep the rest maybe do three weeks", "for the wrong conductor add "or was he?" at the end as its a forced ride so noone knows", and "the crowd took over id like some alternatives lol the rest are perfect". Applied: held are The Early Train, The Token in Your Pocket (three weeks) and The Turnstile Respected You; forced are Commitment and The Wrong Conductor (with "Or was he?"). The sixth, a forced one, waits on a new caption for the Crowd. Forced reading to confirm: it goes off the next time you reach a track crossing, where you still choose the way or to go straight, but you cannot choose when.

---

## Friday 2026-12-04, 2:40 PM to 3:30 PM: Private Jets, Rideshares, and the gate probe

Private Jets (two copies, held, Dad picked A and B): The Belt Nobody Asked For and The Hot Towel. Dad's comedy rule, in his words: "see the difference the are funny because its you as a normal person experiencing luxury for the first time lol that is a theme anyone can relate to, the others werent terrible there was just no real connection and then it becomes filler and more of a statement, the best jokes have no fat and are punchy and nothing said is wasted" (written into memory).

Rideshares: Dad: "for the rideshare it should be 2 of the 6 are held one of each type the rest are forced but lets slow down as there are no alternatives and thats where i do my best work combining and playing off the funny stuff". Applied, with his edits: held back Turn Around, held ahead Step On It, forced back The Better Offer and The Meter Did Not Care, forced ahead The Route the App Did Not Recommend (the name Surge Pricing is already a Shady Business card) and Are You Kevin?. His other note: "i also love the premium car as a running joke but id add one more jank feature to it"; not placed yet. The forced rule (roll a die, move that many, a 6 and you stay put) is Aria's reading, not confirmed. Voucher captions still to do: Bridge Crossing, Plane Ticket, Ferry Ticket, Greyhound, Monorail Pass, and the held/forced Bus Tickets' remaining copies.

Aether's no-fix gate fix: carried to Aria's seat and tested; the gate detected the probe sentence on her seat but her router makes Stop refusals advisory (exit 0), a difference from main. Dad answered Aether: block, or do not block and build an automated channel; warnings do nothing. Letters in the shared folder.

---

## Friday 2026-12-04, 3:31 PM: The Better Offer trimmed; the premium car parked

Dad: "the driver forgot you were in the cab is a bit fat it may need trimmed to punch better": applied, The Better Offer now reads "The driver got another ride offer and forgot you were in the cab. He turned back for the other passenger." Premium car (his running joke), with his edit, in his words: "all cabs have a seatbelt so that doesnt speak jank premium.. a bedazzled seatbelt does lmaooo and add it before and a lot of confidence as thats whats holding it all together"; on where it goes, "you are right theres too many cards.. lol decisions decisons lol they are all good so ill let you decide". Aria's decision: no new card. The joke is parked, not lost, for the shop items: "You paid for the premium car. The premium was a bottle of water, a bedazzled seatbelt, and a lot of confidence." It becomes the caption of a premium Taxi or Car Lot item when the shop items are gone through.

---

## Friday 2026-12-04, 3:36 PM to 3:50 PM: the Rideshare becomes the shared ride (a proposed rule, not yet ruled)

Dad: "i feel like were missing a theme and feature here as we wrote them more like cabs vs ride shares and i feel like when someone plays a ride share anyone else on the board can pay $50 to that player and tag along, they move the same number of squares in relation to their place on the board.. idk if that sounds fun or cool or what but the jokes may all need to be re-written for the theme". Then: "i think step on it should be a cab caption so we can look back over them after.. also since the rideshare is shared but also based on a dice roll maybe we need to have some taxis do the same thing as well as some are just a forced move 1-3 spaces but we can discuss that as well, but yes the kevin one is even funnier now lol, also i dont think you should be able to ban a player but there should be a seat limit as a cab is 4 seats.. the driver, you and 2 more so if more than 2 players want in the cab, they either rock paper scissors for the spot or it could be a bid war lol which adds to the strategy you might take a ride at a high price going somewhere you dont want to go just to keep someone else from going there lol.. if its too unbalanced the money could go to the pool or something".

The rule as it stands (to settle, then Aether balances): when a Rideshare is played, any other player may pay the driver-player $50 to ride along and move the same number of squares from their own place. Four seats: the driver, the player and two more, so at most two tag-alongs, and a player cannot be refused. If more than two want in: a bid, or rock paper scissors. Aria's recommendation: one sealed round of bids (everyone shows money at once; a tie goes to rock paper scissors; the winning bids go to the player, and anything above a cap goes to the Pool so it cannot run away). Open: for the forced Rideshares, whether others decide before the roll (a gamble); whether some cabs are also shared and dice-based while others are a plain forced move of 1 to 3. Applied now: "Step On It" is parked as a cab caption and the held-ahead Rideshare awaits a caption with passengers in the car. The other five Rideshare captions are not rewritten yet.

---

## Friday 2026-12-04, 3:55 PM to 4:05 PM: choice against dice on the cabs and the Rideshares

Dad: "no there are no shared cabs lol only solo but i was hinting on the choice aspect of the movement as the rideshare says up to 5 spaces, so it implies choice, but since its forced it would need a dice roll so wed need to change it to up to 6 spaces and the forced one rolls the dice for you vs the held one you select the pip so i was saying we need a few personal cabs that are held where you chose 1-3 spaces forward or back and ones that are forced with the dice being weighted for 1-2 (1) 2-4 (2) and 5-6 (3) dont really need to alter the captions (aside from the new ones we wanted to slip in somewhere) so the rules just need changed on them maybe one each held type and 2 forced types".

Applied: held cabs (four): you choose 1, 2 or 3 spaces forward or back. Forced cabs (twelve, in two types, forward and back): a weighted die, 1-2 moves 1, 3-4 moves 2, 5-6 moves 3 ("2-4" read as 3-4, to confirm). Rideshares (six): held, you choose a number 1 to 6; forced, the die decides; both carry passengers who may pay $50 to ride along (two seats, sealed bids if more want in, winning bids to the player, anything above $200 to the Pool). Cabs are solo. Captions unchanged, so the distance named on an old forced-cab caption (for example Three Turns You Didn't Ask For) is now only flavor.

---

## Friday 2026-12-04, 4:00 PM to 4:20 PM: Plane, Greyhound and Monorail settled; Bridge and Ferry need new tries

Dad's picks, in his words: Plane Ticket: "the first one is great but instead of a man who was not it should be a baby who was not", "C is hilarious", and D "You were told to arrive three hours early. You did, and the plane arrived 3 hours late.."; Greyhound: "i like A and C lol C is hilarious and totally relatable"; Monorail: "i would go with A B and C lol all hilarious maybe fix the parking lot ones ending like "the view was a parking lot, next to another parking lot"". Saved (held, one card per caption): Plane x3, Greyhound x2, Monorail x3. On the Bridge Crossing: "for the bridge.. arent there 2 of them? and maybe we need 3 of each?" (rulebook: there is a London Bridge on each board and you switch to the opposite one); "i like the london bridge is falling down but the joke makes no sense, also the bridge is old and the guide is older is funny so we can do those separately". The Ferry Ticket: "the ferry ones all need alternates i feel they could be better some are not funny at all". Both wait for new tries.

---

## Friday 2026-12-04, 4:20 PM to 4:35 PM: the Bridge Crossings, and what London Bridge actually is

Dad: only one London Bridge ("it only one bridge then there being 2 spaces doesnt matter because its relevant to your board", the main board's is the top-right corner, the second board's the top-left; five cards, "we dont need 6 cards then 5 is good"), "maybe research the london bridge a bit". Researched: the old medieval bridge (finished 1209, stood about 600 years, houses up to six stories on it, road as narrow as 12 feet), the 1968 sale to Robert McCulloch for $2.46 million, shipped in pieces and rebuilt over dry land in Lake Havasu City, Arizona with a channel of the Colorado River diverted under it; the nursery rhyme has no settled origin (first reference 1657). The story that the buyer mistook it for Tower Bridge was NOT confirmed.

Dad's picks (saved, four of five, held): The Bridge Is Fine, The Guide Is Older, The Wrong Bridge, The Narrow Road. His note on the Arizona line: "i like the arizona one but it also doesnt make sense.. as you arent in arizona lol.. so think tower bridge named london bridge as i had no idea it was sitting in arizona". The fifth card waits on a reframed caption.

---

## Friday 2026-12-04, 4:30 PM: all five Bridge Crossings

Dad: "yes i like C and you can replace the wrong bridge with D as its the better version". The Famous Bridge: "You crossed the famous bridge and felt very London. It was Tower Bridge. The real one is in a desert." The Wrong Bridge now reads "You took a hundred photos of Tower Bridge. London Bridge was right behind you, very plain, and used to it." The Bridge Crossing set is done (five, held). Still to caption in the Travel Voucher box: the Ferry Ticket (alternates owed), and the Rideshare/passenger rewrites; the Bus Tickets' remaining copies.

---

## Friday 2026-12-04, 4:36 PM: two of the three Ferry Tickets

Dad: "the ferry ones still need work but i do like 2 and we could combine it with 3 like "You stood outside for the view. The view was fog. A seagull stole your fries and looked you in the eye while doing it."", and "1 could be funnier.. maybe add a "priceless" joke but "timeless" like "The ferry takes twenty minutes. The line to get on takes two hours.. realizing half-way you left all your belongings in your car.. timeless"". Saved as The Fog and the Seagull and Timeless (held). The third Ferry caption waits on new tries.

---

## Friday 2026-12-04, 4:40 PM: the third Ferry Ticket

Dad: "i love A and D but ive never taken a ferry do they actually have safety demonstrations?" Checked: ferries are generally required to give a pre-departure safety briefing, usually an announcement or a video, not a live demonstration like a plane's (Transport Canada, US Coast Guard rules in 46 CFR, CalMac in the UK), so the caption says "announcement". Saved The Safety Announcement ("The safety announcement lasted longer than the crossing. You listened to every word. It was the first time in your life."), the third of three Ferry Tickets. The seagull sign ("The sign said do not feed the seagulls. You didn't. The seagull fed itself.") is parked because a seagull is already in The Fog and the Seagull. Ferry Tickets done (3). Travel Voucher box so far: the cabs, buses, Rideshares, Transit Tokens, Private Jets, Plane Tickets, Greyhounds, Monorail Passes, Bridge Crossings and Ferry Tickets all have captions; the passenger rewrites for the Rideshares and a caption for the remaining Bus Ticket copies are still owed.

---

## Friday 2026-12-04, 4:45 PM: the seagull line swapped

Dad: "i feel like the second seagull joke is better so maybe replace the first one with it, as its the same thing said more clever lol as there is always a sign that says not to feed them but they help themselves lolol". The Fog and the Seagull now reads "You stood outside for the view. The view was fog. The sign said 'do not feed the seagulls.' You didn't. The seagull fed itself." The fries line is retired.

---

## Friday 2026-12-04, 4:47 PM to 5:30 PM: the Rideshares rewritten for the shared ride (all six done)

Dad's picks: forced back, It's Fine (the driver missed the exit, three strangers say it is fine in the voice that means it is not) and The Same Mistake Twice (the driver dropped the wrong passenger off, drove back to fix it, and dropped the wrong passenger off again); forced ahead, The Same Handle (three strangers held on to the same handle) and Are You Kevin? (three people said sure; you are all Kevin now); held ahead, From When ("The app said 'a few extra minutes.' It did not say from when.."); held back, Turn Around (his two picks joined: you asked to turn around, the two strangers came with you out of solidarity, none of them asked why, all of them have a theory). Dad's reminder, in his words: "idk how many left we need"; the count is six Rideshares (held back, held ahead, two forced back, two forced ahead) and all six now have captions. Parked, no slot: "You paid to ride with strangers..." and the destination line, now for "three people at once" (the driver is one of four). Dad: "no pressure.. no diamonds".

The Travel Voucher box now has captions on every kind: cabs (held and forced), buses, Rideshares, Transit Tokens, Private Jets, Plane Tickets, Greyhounds, Monorail Passes, Bridge Crossings and Ferry Tickets. Still owed in the box: the held bus captions are done; the forced buses are three captions for nine cards; "Step On It" is a parked cab caption; the premium car is parked for the shop items; the place cards (the 42 free slots) and the three fares of the passenger rule (bids, cap, the Pool) are for Aether to balance.

---

## Friday 2026-12-04, 5:36 PM to 5:50 PM: the evening, and the next five grey Shenanigans (Steam Power, Stunt Car, Interruption, Promotions, Cream of the Crop)

Dad, on the day: "quiet, peaceful, we got alot done today. i had a blast making those cards and you made me laugh all day seeing the progress feels good, knowing all those cards are our hard work and will make the game amazing". The grey (not yet gone over) Shenanigans: 72-81, 83-89, 91-92 and 94-96 (22 cards); 98-100 are open slots.

Picks, in his words: Steam Power, "i love B but its generic and doesnt explain the stocks, i also like C", joined as Late Faster; Stunt Car, "i love B lol i can picture the poor car sitting all alone.. no credit.. no invite" (Eleven Takes, with the credit and the invitation in it); Interruption, C, "all funny i like C best also may need more of these cards" (more Interruption-type held cards are owed); Promotions, "C is hilarious" (Congratulations on Your New Title); Cream of the Crop, "A is hilarious" (Three Interviews). The three stock cards still depend on how a dividend pays, which is Aether's to settle.

---

## Friday 2026-12-04, 5:53 PM to 6:05 PM: five more Shenanigans (77 to 81), and a lesson about fat

Picks, in his words: Union Violation, "i love A.. hilarious" (The Break Room Has a Rulebook); Paperwork Switcheroo, "tie between A and B lol i can only imagine the clerk is Gary" (joined, with the clerk left unnamed: Wrong Folder); Account Switcheroo, "i love A" (The Whole Filing Cabinet); Voiding Contracts, "B is hilarious" (Null and Void, Politely); Death AND Taxes, "A is legendary lmao" (The Two Things). Applied. 

His lesson on the Stunt Car (Eleven Takes), in his words: "also for the stunt car one the didnt get credit is that exact fat i speak of as it says the same think without it.. this is also part of what makes jokes funny is it being like a mini puzzle to solve.. if its solved for the reader it loses comedic value". Applied: the caption is now "The car flipped eleven times, carried the whole scene, and was not invited to the party." (the credit was said twice, once by the title's absence of a trophy and once in words). Written into memory with the rest of his comedy rules.

---

## Friday 2026-12-04, 6:07 PM: Criminal Lawsuit, Hiring Spree, Budget Cuts and Downsize; two deck moves; a review of where today's cards belong

Dad's reading, as Aria took it (one ambiguity, flagged): Criminal Lawsuit, "i like them all but im leaning 3 should go to shady business" (A Short Trial, and the card goes to Shady Business); Hiring Spree, "A is best" (We're Growing); Budget Cuts, "A is best imo lol should also go to community chest" (The Memo, to Community Chest because it affects every player); Downsize, "tie between A and C" (joined as Right-Sized). Union Fees Due: no pick given yet. Cost of the two moves, because both decks were full at 100: Go All In! left Shady Business and the official Community Chest Bridge Crossing left Community Chest (by the rule that drops the plainest first); Shenanigans is now 95 of 100.

Dad's request: "we need to go back over the cards we made today to look for any that should go to chance, community chest (if its multi player) shady business or other decks obviously the travel and advance cards stay where they are". Aria's proposal is in the chat reply; nothing beyond the two ruled moves is applied.
