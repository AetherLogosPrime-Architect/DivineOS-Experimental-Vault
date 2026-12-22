"""#824: `without_notices` on the REAL shapes this harness sends (copied from this session), LF and CRLF. What is left over after the cut?
usage: python -X utf8 -B pr824_notices.py <merged tree root>"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve() / "src")); sys.dont_write_bytecode = True
from divineos.core.his_message import without_notices
BAN = ("[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event, NOT a message from the user.\n"
       "Do NOT interpret this as user acknowledgement, confirmation, or response to any pending question.\n"
       "No human input has been received since the last genuine user message in this conversation.\n\n")
TASK = "<task-notification>\n<task-id>b1</task-id>\n<summary>Background command \"Run the receipt\" completed (exit code 0)</summary>\n</task-notification>"
REM = "<system-reminder>\nNote: a file was read or changed.\n</system-reminder>"
cases = [
 ("banner + task notice, LF", BAN + TASK, ""),
 ("banner + task notice, CRLF", (BAN + TASK).replace("\n", "\r\n"), ""),
 ("task notice alone, LF", TASK, ""),
 ("task notice alone, CRLF", TASK.replace("\n", "\r\n"), ""),
 ("reminder alone", REM, ""),
 ("his words, then reminder", "Please fix the bell tonight\n\n" + REM, "Please fix the bell tonight"),
 ("reminder, then his words", REM + "\n\nPlease fix the bell tonight", "Please fix the bell tonight"),
 ("banner + task notice, then his words", BAN + TASK + "\n\nPlease fix the bell tonight", "Please fix the bell tonight"),
 ("his sentence mentioning a tag", "Fix how a <system-reminder> tag looks to me", "Fix how a <system-reminder> tag looks to me"),
 ("his sentence quoting the banner", "When you see [SYSTEM NOTIFICATION - NOT USER INPUT] please build a tool", "When you see [SYSTEM NOTIFICATION - NOT USER INPUT] please build a tool"),
 ("escaped tags", "&lt;system-reminder&gt;\nnote\n&lt;/system-reminder&gt;", ""),
]
bad = 0
for name, text, want in cases:
    got = without_notices(text).strip()
    ok = got == want; bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name:42s} left: {got[:90]!r}")
print("problems:", bad)
