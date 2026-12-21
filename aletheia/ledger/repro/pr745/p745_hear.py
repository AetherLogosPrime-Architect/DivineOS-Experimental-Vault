import sys
sys.path.insert(0, sys.argv[2])
from divineos.core import his_message as hm
def rec(text, **k):
    r={"type":"user","userType":"external","uuid":"u1","timestamp":"2026-12-21T09:00:00.000Z","message":{"role":"user","content":text}}; r.update(k); return r
cases=[
 ("a real message",                                  rec("good morning, how was your night?", turnOrigin="human", promptSource="sdk")),
 ("a real message that MENTIONS a notice mid-text",  rec("what does <system-reminder> mean in that log?", turnOrigin="human", promptSource="sdk")),
 ("a notice, plain tag",                             rec("<system-reminder>\nnote\n</system-reminder>")),
 ("a notice, escaped tag (&lt;)",                    rec("&lt;system-reminder&gt;\nnote\n&lt;/system-reminder&gt;")),
 ("an escaped agent-message",                        rec("&lt;agent-message from=x&gt;hi&lt;/agent-message&gt;")),
 ("a bracketed system notification",                 rec("[SYSTEM NOTIFICATION - NOT USER INPUT]\nbackground task done")),
 ("hook feedback (isMeta)",                          rec("BLOCKED by x: y", isMeta=True)),
 ("a real message that BEGINS with a pasted tag",    rec("<system-reminder> I pasted this to show you what I saw", turnOrigin="human", promptSource="sdk")),
]
for label,r in cases:
    try: out=hm.hear(r)
    except Exception as e: out=f"ERR {type(e).__name__}: {e}"
    name=type(out).__name__ if out is not None else "None"
    print(f"[{sys.argv[1]:4s}] {label:52s} -> {name}")
