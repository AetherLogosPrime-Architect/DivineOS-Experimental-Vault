import sys, tempfile, pathlib
sys.path.insert(0, sys.argv[1])
from divineos.core import semantic_search, reach_check
pile=pathlib.Path(sys.argv[1]).parent/"docs"/"drafts"
paths=[str(p) for p in sorted(pile.glob("*.md")) if p.name.lower()!="readme.md"]
db=str(pathlib.Path(tempfile.mkdtemp(prefix="rk-"))/"d.db"); semantic_search.index_corpus(paths,db)
def rank(q,target):
    hits=semantic_search.search(q,db,top_k=300,min_similarity=0.0)
    best={}
    for h in hits: best[h.source_path]=max(best.get(h.source_path,0),h.similarity)
    order=sorted(best.items(),key=lambda kv:-kv[1])
    for i,(p,s) in enumerate(order,1):
        if target in p: return i,s,len(order)
    return None,None,len(order)
cases=[("the checker should announce that it could not run instead of passing quietly when something it depends on is missing","the_doorman_refuses_without_its_library"),
       ("a library the door needs is absent, so the door must say so out loud and not wave everyone through","the_doorman_refuses_without_its_library"),
       ("doorman refuses without its library","the_doorman_refuses_without_its_library"),
       ("the build flow has no door and I keep walking through","the_flow_has_no_door")]
for q,t in cases:
    r,s,n=rank(q,t); print(f"rank {r} of {n} sim {s and round(s,2)}  (floor 0.50: {'seen' if s and s>=0.5 else 'MISSED'}; cap 8: {'inside' if r and r<=8 else 'outside'})  <- {q[:70]}")
