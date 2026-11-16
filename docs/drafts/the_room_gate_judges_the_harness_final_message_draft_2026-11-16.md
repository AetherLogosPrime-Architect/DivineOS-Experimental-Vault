# The room gate judges the harness's final message (rough draft, 2026-11-16)

Aria measured it on her seat: 1 stale read in 11 holds today. The room hook read the transcript file to find my last text, and the transcript is written in the background, so at the instant Stop fires it may not hold the final message yet. The hook then judged an older mid-work line, found no circle in it, and scolded a reply that had one. My own room log shows the same sign: a stopped row with empty text at 21:03:41.

The Claude Code docs (Stop section) say the Stop payload carries `last_assistant_message`, the final text, and say to use it instead of the transcript for hooks that act on the turn just finished, because the file "isn't guaranteed to include the final message at Stop time". So the cheap thing to look at first, as Aria said, was the payload.

The change: `verdict(records, last_message=None)` judges `last_message` when it is a non-empty string, otherwise the transcript's last text as before (older versions, empty payloads). Whether work happened and which message is his still come from the transcript; only the source of the final text changes. `main()` passes `data.get("last_assistant_message")`.

Falsifier: a stopped row in hold_log whose text is empty or a mid-work line while the reply had a circle. Counted by hold_log.
