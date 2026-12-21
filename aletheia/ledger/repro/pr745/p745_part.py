import sys
sys.path.insert(0, sys.argv[2])
from divineos.core.his_message import _his_part
note = ("[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event, NOT a message from the user.\n"
        "<task-notification>\n<task-id>x</task-id>\n<status>completed</status>\n</task-notification>")
cases=[("bracketed notification alone","[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event, NOT a message from the user.\nBackground command completed."),
       ("bracketed notification wrapping a task-notification tag", note),
       ("a task-notification tag alone","<task-notification>\n<status>completed</status>\n</task-notification>"),
       ("an escaped system-reminder alone","&lt;system-reminder&gt;\nsomething\n&lt;/system-reminder&gt;"),
       ("his real words","good morning"),
       ("his real words after a notice","<system-reminder>x</system-reminder>\ngood morning")]
for label,t in cases:
    out=_his_part(t).strip()
    print(f"[{sys.argv[1]:4s}] {label:56s} -> {('HIS WORDS: '+repr(out[:46])) if out else '(nothing: not him)'}")
