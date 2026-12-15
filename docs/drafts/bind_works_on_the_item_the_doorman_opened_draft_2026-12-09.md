# `work-item bind` works on the item the doorman opened (draft, 2026-12-09, Aria)

Status: DRAFT. Walk, tests first, then code. Dad, 2026-12-09 12:54 PM: "instead of filing the stumbles.. fix them lol." This repairs a defect in my own earlier piece, `work_is_tied_to_his_ask_by_command_draft_2026-12-09.md`, which added the bind command and the doorman line that tells me to run it.

## What broke, found by reading the code and not by guessing
The doorman's refusal says "I have opened work item wi-X for it" and prints `divineos work-item bind wi-X --request N`. I ran exactly that and got "there is no open work item called wi-X".

Two stores are involved. The doorman keeps its items in its own database (`work_item_doorman.open_item` inserts a row). The bind command (`station_marks.bind_to_request`) requires a mark FOLDER under `build_items/<id>`, and refuses when it is absent. The doorman never creates that folder: `station_marks.open_item`, whose docstring says "Aria's doorman calls this when it refuses the first edit", has no caller anywhere in `src`. So the line the doorman prints for me to run cannot work on an item the doorman opened, which is every item. My bind tests passed because they created the folder by hand first. It is the rule Dad gave on 12-09, built and not plugged in.

## The change
1. The doorman's `open_item` creates the item's mark folder when it inserts the row, so the two stores agree from the first moment. That makes the docstring true.
2. An item the doorman already knows but whose folder was never made (every item opened before this) is handled in the bind command: if the doorman's database holds the id, the command opens the folder first, then binds. An id the doorman has never heard of is still refused, with a message that says so and points at `divineos work-item status`.

## What it must not do
Let a bind attach to an invented id: the folder is only made for an id the doorman's database holds. Change what `bind` does once it works (one tie per item, never re-pointed, never closes a row).

## Tests first
A fresh item the doorman opens has its folder, and bind then works on it with no hand-made folder. An item the doorman holds with no folder yet binds. An id it has never heard of is refused and the message names `work-item status`. A second tie to a different ask is still refused.

## Falsifier
Over the next 10 items the doorman opens, bind succeeds on each with the id as printed, with nothing created by hand. A single "no open work item" for an id the doorman announced means this is not fixed.
