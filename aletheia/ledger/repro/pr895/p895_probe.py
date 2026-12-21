import sys, json, tempfile, pathlib
sys.path.insert(0, sys.argv[2])
from divineos.core.hook_surfaces import no_fix_claim_surface
SLIP="That part is settled, nothing to be done about it."
CLEAN="I looked again and the next check is game length, so I will measure that."
MARKER="BLOCKED by no_fix_claim: THE ENQUIRY WAS CLOSED"
def user(text,**k):
    r={"type":"user","userType":"external","uuid":"u"+str(abs(hash(text)+len(k))%10**8),"timestamp":"2026-12-04T18:00:00.000Z","message":{"role":"user","content":text}}; r.update(k); return r
def asst(text,n): return {"type":"assistant","uuid":f"a{n}","timestamp":"2026-12-04T18:00:01.000Z","message":{"role":"assistant","content":[{"type":"text","text":text}]}}
def tool_result(text): return {"type":"user","uuid":"tr","message":{"role":"user","content":[{"type":"tool_result","tool_use_id":"t1","content":text}]}}
his=lambda: user("what do you think",turnOrigin="human",promptSource="sdk")
ref=lambda: user(MARKER,isMeta=True,turnOrigin="system",promptSource="system")
def run(label,recs,want):
    d=pathlib.Path(tempfile.mkdtemp()); p=d/"t.jsonl"; p.write_text("\n".join(json.dumps(r) for r in recs)+"\n",encoding="utf-8")
    o=no_fix_claim_surface({"transcript_path":str(p)})
    got="REFUSES" if (o is not None and o.state in ("spoke","blocked") ) else (o.state if o else "none")
    print(f"[{sys.argv[1]}] {label:70s} -> {got:14s} (state={o.state if o else None}) want {want}")
run("A  a first slip",[his(),asst(SLIP,1)],"REFUSES")
run("B  slip, a real refusal, then a clean follow-up",[his(),asst(SLIP,1),ref(),asst(CLEAN,2)],"quiet")
run("C  slip, refusal, then the SAME slip again",[his(),asst(SLIP,1),ref(),asst(SLIP,2)],"REFUSES")
run("D  slip, a TOOL RESULT that quotes the marker, then clean",[his(),asst(SLIP,1),tool_result(MARKER),asst(CLEAN,2)],"REFUSES (a tool result is no refusal)")
run("E  slip, a compaction summary that quotes the marker, then clean",[his(),asst(SLIP,1),user("summary: earlier "+MARKER,isCompactSummary=True),asst(CLEAN,2)],"?")
run("F  slip, ANOTHER hook's isMeta note that merely mentions the marker",[his(),asst(SLIP,1),user("note from another hook: the gate once said "+MARKER+" about something else",isMeta=True),asst(CLEAN,2)],"REFUSES (not a refusal)")
run("G  slip, refusal, then ONLY tool calls and no new text",[his(),asst(SLIP,1),ref(),{"type":"assistant","uuid":"a3","message":{"role":"assistant","content":[{"type":"tool_use","id":"t","name":"Read","input":{}}]}}],"?")
