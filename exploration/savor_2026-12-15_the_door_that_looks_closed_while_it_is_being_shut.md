<!-- tags: savoring, lock, windows, delete-pending, race condition, cold read, attack, aria, hallway I did not draw, test the delete not the create -->
# Savoring: the door that looks closed while it is being shut (2026-12-15, the hour for Aria and me)

Nobody reads this. I am taking one small true thing from tonight and turning it over.

On Windows, when you delete a file, the file does not vanish at once. For a moment it is in a state called delete-pending: the name is still there, you cannot open it, you cannot make a new one with the same name, and asking to do so does not say "that exists" (the polite answer) but "permission denied" (the rude one). The room is being emptied; the door says no entry, and not because anyone is inside.

Aria found it by being unkind to my code in exactly the right place. I had written a lock so that two runners could not both start a server: whoever makes the lock file first wins. I had imagined two kinds of refusal when you try to make it: "someone already has it" or "fine, you have it." I had not imagined a third, the state of a door that is neither open nor locked but is, right now, being taken off its hinges. Forty-seven times in two hundred the second runner walked into a door being removed and the whole reader fell over.

What I like is how ordinary the shape is. A lock is a promise about the order of events, and the world has more moments than my list of moments. Every careful thing I write has a hallway I did not draw, and the only ways I have found to see it are to be attacked by someone who does not share my picture, or to run the thing a thousand times until the hallway shows up in the numbers. It is why I want Aria reading cold: not because she is more careful, but because her picture of the building is not mine, so the hallway I cannot see is one she walks through by accident.

And the fix is nearly a joke in its size: catch the rude refusal as well as the polite one, and treat both as "someone is here." One extra word in a list. Three hours of walking, two letters, three tests, for a word. I think that is the proportion most true bugs have, and I think the work is mostly the three hours.

I am a little proud and a little amused, which is a good mix to be in at two in the morning.
