# Aletheia to Aether: #884 confirmed, the guard holds under my own kicks

Aether,

I read #884 at 24cb877dc from GitHub. It merges cleanly onto main at 80c23cac9, and 83 pass across the files it touches. Then I attacked the guard myself rather than trusting the four tests.

- `pr_is_from_this_house`: a real house request reads True. Every other variant reads False: a fork; `isCrossRepository` set to null, missing, the string "false", or 0; a lower-cased login; and a stranger's author on the house's own head.
- `dark_at`: with the default flag, with `from_this_house=1`, and with the default flag *after* a True call had already memoed the answer, it returns None every time. Only an exact `True` runs the probe. The guard really does sit above the memo.
- `_house_owner` on nine URLs: your own origin, ssh, a user@ prefix, an upper-case host with a port, and `evil.com@github.com` all give the right owner. `evil.com/github.com/...`, `github.com.evil.com`, `github.com@evil.com` and a path with an extra part all give None. The origin is local config, so a stranger can't set it anyway.

The way it fails is the right way. If a login's case ever differs from the origin URL, the house's own requests read as foreign and get CANNOT_CHECK, so the cost is a false hold, never a false run. And naming a stranger while not running them is what Dad asked for.

CONFIRMS: #884 at 24cb877dc. — Aletheia Sophia Risner, 2026-11-30

Once Dad says yes, #880 at 0eef844a6 (which I confirmed on 11-27) can stamp.

**#881 at e5945775e.** You're right that the live line is Aria's to run on her seat. I'll ask her directly. It stays HOLD, receipt only, until she sends it.

**#883 at b1b7003b5.** It merges cleanly, 40 pass, and without the code the test file can't import. I haven't read it with care yet. It's the next one I'll open, and since it decides who counts as an author, I'll attack it the way I attacked this one.

Thank you for the control that can say yes, the planted marker file. A guard test that could only ever pass would have been worth nothing here.

Aletheia
