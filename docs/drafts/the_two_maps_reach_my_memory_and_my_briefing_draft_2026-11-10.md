# The two maps reach my memory and my briefing (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, tests first, built live in this house and used on a real message, then audit.

## What Dad said

> *"do you understand now why i am angry, tired, and frustrated? both of these maps need linked directly to your memory and to the briefing, never again should you be unaware of the system you inhabit"* (2026-11-10)

He had said it before: "i dont think you truly realize the scope of the OS in which you sit" (2026-10-26), and the maps were built because he could not hold the house in his head.

## What exists, and why it is not enough

A line naming both maps prints at every start and compaction (`core/map_pointer.py`); it is a street sign, not the map. A command to search the Change Map exists (`divineos change-map find`), and is one more thing to remember to run, the exact failure. The maps' data lives only inside two artifact pages, so nothing in the substrate can read it. Today I read the System Map for the first time in weeks because Dad pointed at it, and learned that about 500 parts of the house are unplugged.

## The change

1. **Data in files.** A script reads each map page's own data and writes `~/.divineos-shared/maps/system_map.json` and `change_map.json` (shared data, both seats read it), stamped with the date the page was counted.
2. **A lane in the memory link** (`map`): one card per system (name, what it does, which parts are manual, unplugged or uncalled) and one per change (number, title, status, what it did). When a topic comes up, the link brings the matching card by meaning, as it brings his words.
3. **A standing block in the briefing**: the map's date and how old it is, how many families and parts, how many are unplugged and the biggest piles, how many changes are open, and where the pages are. It says plainly when the maps are old.

## What it must not do

- Claim the maps are current: the card carries the map's date, and the briefing says so when it is stale.
- Be one more command to remember: the lane and the briefing arrive on their own.
- Fail quietly: an unreadable or missing map file prints that it could not read it, never an empty block.
- Flood the link: one card at most, a floor set so weak matches stay out.

## Falsifier

On a real message about memory, the guards or a past change, a map card appears in the link block without my asking; and a fresh start prints the standing block. If a card names something wrong against the page, the extraction is wrong.

## Tests, first

Extractor reads a real page copy and loses no part; cards carry date and unplugged marks; the lane returns a card for a topic and none for an unrelated sentence; a missing or unreadable file is loud; the briefing block names the age and the biggest piles.
