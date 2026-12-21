import sys, json, time, sqlite3, tempfile, pathlib, os
sys.path.insert(0, sys.argv[2])
T=pathlib.Path(tempfile.mkdtemp(prefix="gn-"))
from divineos.core import question_hold as mod
mod.AWAY=T/"away.json"; mod.HOLD_LOG=T/"log.jsonl"
def scenario(label, later_text):
    since=time.time()-7200
    mod.AWAY.write_text(json.dumps({"his_words":"im going to bed","since":since}),encoding="utf-8")
    db=T/f"asks-{abs(hash(label))%10**6}.db"; os.environ["DIVINEOS_HIS_ASKS_DB"]=str(db)
    c=sqlite3.connect(db); c.execute("CREATE TABLE messages (his_text TEXT, filed_at REAL)")
    c.execute("INSERT INTO messages VALUES (?,?)",("im going to bed",since-5))
    if later_text is not None: c.execute("INSERT INTO messages VALUES (?,?)",(later_text,since+3600))
    c.commit(); c.close()
    got=mod._carry_now()
    print(f"[{sys.argv[1]:4s}] {label:62s} -> away reads {got!r:12s} {'(stand-down holds)' if got=='his words' else '(STAND-DOWN LOST)'}")
scenario("control: nothing after the goodnight", None)
scenario("a real message of his, an hour later (must end the stand-down)", "good morning, are you there")
scenario("a plain <task-notification> filed later", "<task-notification>\n<status>completed</status>\n</task-notification>")
scenario("an ESCAPED &lt;system-reminder&gt; filed later", "&lt;system-reminder&gt;\nnote\n&lt;/system-reminder&gt;")
scenario("a BRACKETED [SYSTEM NOTIFICATION ...] filed later", "[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event, NOT a message from the user.\nBackground command completed.")
