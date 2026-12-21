import sys, time, tempfile, pathlib
sys.path.insert(0, sys.argv[1])
from divineos.core import reach_check
pile=pathlib.Path(sys.argv[1]).parent/"docs"/"drafts"
db=pathlib.Path(tempfile.mkdtemp(prefix="drafts-db-"))/"d.db"
reach_check._drafts_on_main=lambda: {p.name for p in pile.glob("*.md")}   # label only; no git needed
Q=[("HIS query (stop hooks)","fold the stop hooks into the router so hooks stop timing out"),
   ("his query, reworded (no 'fold', no 'router')","every reply launches dozens of separate hook programs and the checks run out of time, put them behind one entry point"),
   ("MINE 1: the doorman idea, no shared words","the checker should announce that it could not run instead of passing quietly when something it depends on is missing"),
   ("MINE 2: a different topic, plain words","a shortcut that lets a person skip the review step quietly"),
   ("MINE 3: nothing in the pile should match","recipe for sourdough bread with a long cold ferment")]
for label,q in Q:
    t=time.time(); items=reach_check.find_in_draft_pile(q,drafts_dir=pile,db_path=db); dt=time.time()-t
    print(f"\n[{label}]  {len(items)} item(s), {dt:.0f}s")
    for art,origin in items[:5]: print(f"   {origin:16s} {art[:118]}")
